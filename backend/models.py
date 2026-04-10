from pydantic import BaseModel
from typing import List, Optional

class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class SymptomsInput(BaseModel):
    symptoms: List[str]

class PredictionResponse(BaseModel):
    disease: str
    description: str
    precautions: List[str]
    diets: List[str]
    workouts: List[str]
    medicines: List[str]

class BulkDeleteRequest(BaseModel):
    ids: List[str]
