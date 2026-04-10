from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
import os
import uuid
from .models import UserCreate, UserLogin, Token, SymptomsInput, BulkDeleteRequest
from .ml_service import ml_service, DISEASE_DOCTOR_MAP
from . import auth
from .database import get_db, User, SearchHistory, engine, Base

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Medicare AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Seed admin on startup
@app.on_event("startup")
def startup_event():
    db = next(get_db())
    auth.seed_admin(db)

# Mount static files
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.get("/")
def serve_frontend():
    index_path = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Frontend not found"}

@app.get("/admin")
def serve_admin():
    admin_path = os.path.join(frontend_dir, "admin.html")
    if os.path.exists(admin_path):
        return FileResponse(admin_path)
    return {"message": "Admin frontend not found"}

@app.post("/register", response_model=Token)
def register(user: UserCreate, db: Session = Depends(get_db)):
    if user.username.lower() == "admin":
        raise HTTPException(status_code=400, detail="Cannot register as admin. Use login.")
    
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
        
    hashed_password = auth.get_password_hash(user.password)
    new_user = User(username=user.username, hashed_password=hashed_password, is_admin=False)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    access_token = auth.create_access_token(data={"sub": user.username, "is_admin": False})
    return {"access_token": access_token, "token_type": "bearer", "is_admin": False, "username": user.username}

@app.post("/login", response_model=dict)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = auth.create_access_token(
        data={"sub": user.username, "is_admin": user.is_admin}
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "is_admin": user.is_admin,
        "username": user.username
    }

@app.get("/symptoms")
def get_symptoms():
    if not ml_service:
        raise HTTPException(status_code=500, detail="ML Service not initialized")
    return {"symptoms": ml_service.get_all_symptoms()}

@app.post("/predict")
def predict(input: SymptomsInput, current_user: User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    if not ml_service:
        raise HTTPException(status_code=500, detail="ML Service not initialized")

    if not input.symptoms:
        raise HTTPException(status_code=400, detail="No symptoms provided")

    results = ml_service.predict_top_diseases(input.symptoms, top_k=3)

    # Log this search to history
    record = SearchHistory(
        id=str(uuid.uuid4()),
        username=current_user.username,
        symptoms=",".join(input.symptoms),
        predicted_disease=results[0]["disease"] if results else "Unknown"
    )
    db.add(record)
    db.commit()

    return {"predictions": results}

# ─────────────────────────────────────
#  ADMIN ENDPOINTS
# ─────────────────────────────────────

@app.get("/admin/users", dependencies=[Depends(auth.get_current_admin)])
def admin_list_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    user_list = [
        {
            "username": u.username,
            "is_admin": u.is_admin,
            "registered_at": u.registered_at
        } for u in users
    ]
    return {"users": user_list, "total": len(user_list)}

@app.delete("/admin/users/{username}", dependencies=[Depends(auth.get_current_admin)])
def admin_delete_user(username: str, db: Session = Depends(get_db)):
    if username == "admin":
        raise HTTPException(status_code=400, detail="Cannot delete the admin account")
        
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.is_admin:
        raise HTTPException(status_code=400, detail="Cannot delete admin accounts")
        
    db.delete(user)
    db.commit()
    return {"message": f"User '{username}' deleted successfully"}

@app.get("/admin/search-history", dependencies=[Depends(auth.get_current_admin)])
def admin_search_history(db: Session = Depends(get_db)):
    # Order by timestamp desc
    history_records = db.query(SearchHistory).order_by(SearchHistory.timestamp.desc()).all()
    history_list = [
        {
            "id": h.id,
            "username": h.username,
            "symptoms": h.symptoms.split(","),
            "predicted_disease": h.predicted_disease,
            "timestamp": h.timestamp
        } for h in history_records
    ]
    return {"history": history_list, "total": len(history_list)}

@app.post("/admin/search-history/bulk-delete", dependencies=[Depends(auth.get_current_admin)])
@app.post("/admin/search-history/bulk", dependencies=[Depends(auth.get_current_admin)])
def admin_bulk_delete_search_history(request: BulkDeleteRequest, db: Session = Depends(get_db)):
    if not request.ids:
        raise HTTPException(status_code=400, detail="No IDs provided")
        
    records = db.query(SearchHistory).filter(SearchHistory.id.in_(request.ids)).all()
    deleted_count = len(records)
    
    for record in records:
        db.delete(record)
        
    db.commit()
    return {"message": "Records deleted successfully", "deleted_count": deleted_count}

@app.delete("/admin/search-history/all", dependencies=[Depends(auth.get_current_admin)])
def admin_clear_all_search_history(db: Session = Depends(get_db)):
    deleted_count = db.query(SearchHistory).delete()
    db.commit()
    return {"message": "All search history cleared", "deleted_count": deleted_count}

@app.delete("/admin/search-history/{record_id}", dependencies=[Depends(auth.get_current_admin)])
def admin_delete_search_history(record_id: str, db: Session = Depends(get_db)):
    record = db.query(SearchHistory).filter(SearchHistory.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
        
    db.delete(record)
    db.commit()
    return {"message": "Record deleted successfully"}

@app.get("/admin/stats", dependencies=[Depends(auth.get_current_admin)])
def admin_stats(db: Session = Depends(get_db)):
    # Platform Statistics
    total_users = db.query(User).filter(User.is_admin == False).count()
    total_searches = db.query(SearchHistory).count()
    unique_searchers = db.query(SearchHistory.username).distinct().count()
    
    # System-wide Knowledge Base Stats
    total_model_diseases = len(DISEASE_DOCTOR_MAP)
    total_model_symptoms = 0
    total_medicines = 0
    
    if ml_service:
        total_model_symptoms = len(ml_service.get_all_symptoms())
        if hasattr(ml_service, 'medicine_df'):
            total_medicines = len(ml_service.medicine_df)

    # Analysis: Statistics from History (Python fallback for robustness)
    top_diseases = []
    top_symptoms = []
    
    try:
        # Fetch all history to ensure we catch everything regardless of SQL group-by behavior
        all_history = db.query(SearchHistory.predicted_disease, SearchHistory.symptoms).all()
        
        disease_counts = {}
        symptom_counts = {}
        
        for disease, symptoms_str in all_history:
            # Count Disease
            if disease:
                d_key = str(disease).strip()
                disease_counts[d_key] = disease_counts.get(d_key, 0) + 1
            
            # Count Symptoms
            if symptoms_str:
                s_list = symptoms_str.split(",")
                for s in s_list:
                    s_clean = s.strip()
                    if s_clean:
                        symptom_counts[s_clean] = symptom_counts.get(s_clean, 0) + 1
        
        # Format Top Diseases
        top_diseases = sorted(
            [{"disease": k, "count": v} for k, v in disease_counts.items()],
            key=lambda x: x["count"], reverse=True
        )
        
        # Format Top Symptoms
        top_symptoms = sorted(
            [{"symptom": k, "count": v} for k, v in symptom_counts.items()],
            key=lambda x: x["count"], reverse=True
        )
        
    except Exception as e:
        print(f"Error calculating stats: {e}")

    # Analysis: Search Trends (Last 14 days)
    trends = []
    try:
        trends_raw = db.query(func.substr(SearchHistory.timestamp, 1, 10), func.count())\
            .group_by(func.substr(SearchHistory.timestamp, 1, 10))\
            .order_by(func.substr(SearchHistory.timestamp, 1, 10).desc())\
            .limit(14).all()
        trends = [{"date": str(d), "count": int(c)} for d, c in reversed(trends_raw) if d]
    except:
        pass

    # Debug log
    response_data = {
        "total_users": total_users,
        "total_searches": total_searches,
        "unique_searchers": unique_searchers,
        "system": {
            "diseases": total_model_diseases,
            "symptoms": total_model_symptoms,
            "medicines": total_medicines
        },
        "top_diseases": top_diseases,
        "top_symptoms": top_symptoms,
        "trends": trends
    }
    print(f"DEBUG ADMIN STATS: {response_data}")
    return response_data
