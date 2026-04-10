import pandas as pd
import numpy as np
import pickle
import os
from sklearn.metrics.pairwise import cosine_similarity

# Disease → Recommended Specialist Doctor Mapping
DISEASE_DOCTOR_MAP = {
    "fungal infection": "Dermatologist",
    "allergy": "Allergist / Immunologist",
    "gerd": "Gastroenterologist",
    "chronic cholestasis": "Hepatologist",
    "drug reaction": "Allergist / Clinical Pharmacologist",
    "peptic ulcer diseae": "Gastroenterologist",
    "aids": "Infectious Disease Specialist",
    "diabetes": "Endocrinologist",
    "diabetes ": "Endocrinologist",
    "gastroenteritis": "Gastroenterologist",
    "bronchial asthma": "Pulmonologist",
    "hypertension": "Cardiologist",
    "hypertension ": "Cardiologist",
    "migraine": "Neurologist",
    "cervical spondylosis": "Orthopedic Surgeon / Neurologist",
    "paralysis (brain hemorrhage)": "Neurologist / Neurosurgeon",
    "jaundice": "Hepatologist / Gastroenterologist",
    "malaria": "Infectious Disease Specialist",
    "chicken pox": "General Physician / Dermatologist",
    "dengue": "Infectious Disease Specialist",
    "typhoid": "Infectious Disease Specialist",
    "hepatitis a": "Hepatologist",
    "hepatitis b": "Hepatologist",
    "hepatitis c": "Hepatologist",
    "hepatitis d": "Hepatologist",
    "hepatitis e": "Hepatologist",
    "alcoholic hepatitis": "Hepatologist / Gastroenterologist",
    "tuberculosis": "Pulmonologist / Infectious Disease Specialist",
    "common cold": "General Physician (ENT Specialist if persistent)",
    "pneumonia": "Pulmonologist",
    "dimorphic hemmorhoids(piles)": "Proctologist / General Surgeon",
    "heart attack": "Cardiologist / Emergency Medicine",
    "varicose veins": "Vascular Surgeon",
    "hypothyroidism": "Endocrinologist",
    "hyperthyroidism": "Endocrinologist",
    "hypoglycemia": "Endocrinologist",
    "osteoarthristis": "Rheumatologist / Orthopedic Surgeon",
    "arthritis": "Rheumatologist",
    "(vertigo) paroymsal  positional vertigo": "ENT Specialist / Neurologist",
    "acne": "Dermatologist",
    "urinary tract infection": "Urologist",
    "psoriasis": "Dermatologist",
    "impetigo": "Dermatologist",
}

# Real-life symptom descriptions for user-friendly display
SYMPTOM_DESCRIPTIONS = {
    "itching": "Persistent urge to scratch the skin, causing discomfort",
    "skin_rash": "Visible change in skin color, texture, or appearance",
    "nodal_skin_eruptions": "Raised bumps or lumps appearing on the skin surface",
    "continuous_sneezing": "Repeated involuntary sneezing that won't stop",
    "shivering": "Uncontrollable trembling or shaking of the body",
    "chills": "Feeling cold with shivering despite normal temperature",
    "joint_pain": "Pain, ache, or soreness in one or more joints",
    "stomach_pain": "Cramping or sharp pain in the abdominal area",
    "acidity": "Burning sensation in the chest or upper stomach",
    "ulcers_on_tongue": "Open sores or lesions on the tongue surface",
    "muscle_wasting": "Progressive loss of muscle mass and strength",
    "vomiting": "Forceful expulsion of stomach contents through the mouth",
    "burning_micturition": "Painful burning sensation during urination",
    "fatigue": "Extreme tiredness and lack of energy throughout the day",
    "weight_gain": "Unexplained increase in body weight over time",
    "anxiety": "Persistent feelings of worry, nervousness, or unease",
    "cold_hands_and_feets": "Unusually cold extremities even in warm conditions",
    "mood_swings": "Rapid and extreme changes in emotional state",
    "weight_loss": "Unexplained decrease in body weight without dieting",
    "restlessness": "Inability to stay still or relax, constant agitation",
    "lethargy": "Severe lack of energy and constant drowsiness",
    "patches_in_throat": "Visible white or red patches inside the throat",
    "irregular_sugar_level": "Blood sugar levels fluctuating abnormally",
    "cough": "Repeated expulsion of air from lungs, often with sound",
    "high_fever": "Body temperature significantly above 100.4°F (38°C)",
    "sunken_eyes": "Eyes appearing deep-set with dark circles around them",
    "breathlessness": "Difficulty breathing or feeling short of breath",
    "sweating": "Excessive perspiration beyond what's normal for the activity",
    "dehydration": "Body losing more fluids than it takes in",
    "indigestion": "Discomfort or pain in the stomach after eating",
    "headache": "Pain or pressure in the head, temples, or forehead",
    "yellowish_skin": "Skin taking on a yellow tint, possible jaundice sign",
    "dark_urine": "Urine appearing darker than usual (brown or amber)",
    "nausea": "Feeling of sickness with an urge to vomit",
    "loss_of_appetite": "Reduced desire to eat food over an extended period",
    "pain_behind_the_eyes": "Aching or pressure felt behind the eyeballs",
    "back_pain": "Pain or stiffness in the lower, middle, or upper back",
    "constipation": "Difficulty in passing stools or infrequent bowel movements",
    "abdominal_pain": "General pain felt anywhere in the belly area",
    "diarrhoea": "Frequent loose or watery bowel movements",
    "mild_fever": "Slightly elevated body temperature (99–100.4°F)",
    "yellow_urine": "Urine appearing more yellow than normal",
    "yellowing_of_eyes": "Whites of the eyes turning yellowish",
    "acute_liver_failure": "Sudden loss of liver function, a medical emergency",
    "fluid_overload": "Excess fluid retention causing swelling in body",
    "swelling_of_stomach": "Visible bloating or enlargement of the abdomen",
    "swelled_lymph_nodes": "Enlarged lymph nodes (neck, armpits, groin)",
    "malaise": "General feeling of being unwell without clear cause",
    "blurred_and_distorted_vision": "Difficulty seeing clearly, objects appear fuzzy",
    "phlegm": "Thick mucus produced in the lungs and throat",
    "throat_irritation": "Scratchy or sore feeling in the throat",
    "redness_of_eyes": "Eyes appearing red or bloodshot",
    "sinus_pressure": "Feeling of pressure or fullness around the nose/forehead",
    "runny_nose": "Excess nasal discharge flowing from the nose",
    "congestion": "Blocked or stuffy feeling in the nasal passages",
    "chest_pain": "Pain, pressure, or tightness felt in the chest area",
    "weakness_in_limbs": "Reduced strength in arms or legs",
    "fast_heart_rate": "Heart beating faster than 100 beats per minute at rest",
    "pain_during_bowel_movements": "Discomfort or pain when passing stools",
    "pain_in_anal_region": "Sharp or dull pain around the anus area",
    "bloody_stool": "Blood visible in stool (red or dark/tarry)",
    "irritation_in_anus": "Itching or burning sensation around the anus",
    "neck_pain": "Pain or stiffness in the neck region",
    "dizziness": "Feeling lightheaded, unsteady, or sensation of spinning",
    "cramps": "Sudden, involuntary muscle contractions causing pain",
    "bruising": "Discolored patches on skin from broken blood vessels",
    "obesity": "Excessive body fat that increases health risks",
    "swollen_legs": "Legs appearing puffy or enlarged due to fluid buildup",
    "swollen_blood_vessels": "Visible enlarged veins, especially in legs",
    "puffy_face_and_eyes": "Swelling or puffiness around the face and eyes",
    "enlarged_thyroid": "Visible swelling at the front of the neck (goiter)",
    "brittle_nails": "Nails that crack, split, or break easily",
    "swollen_extremeties": "Swelling in hands or feet",
    "excessive_hunger": "Abnormally increased appetite and food cravings",
    "extra_marital_contacts": "Intimate contact outside of a committed relationship",
    "drying_and_tingling_lips": "Lips becoming dry with a tingling sensation",
    "slurred_speech": "Difficulty speaking clearly, words sound mumbled",
    "knee_pain": "Pain, swelling, or stiffness in the knee joint",
    "hip_joint_pain": "Aching or sharp pain in the hip area",
    "muscle_weakness": "Reduced force or power in one or more muscles",
    "stiff_neck": "Difficulty moving the neck, often with pain",
    "swelling_joints": "Joints appearing larger or puffy with inflammation",
    "movement_stiffness": "Difficulty or pain when trying to move",
    "spinning_movements": "Sensation that you or surroundings are rotating",
    "loss_of_balance": "Difficulty maintaining physical stability while standing/walking",
    "unsteadiness": "Feeling wobbly or unable to walk in a straight line",
    "weakness_of_one_body_side": "Reduced strength on one side of the body",
    "loss_of_smell": "Inability to detect odors through the nose",
    "bladder_discomfort": "Pain or pressure in the bladder area",
    "foul_smell_of_urine": "Urine having an unusually strong or bad odor",
    "continuous_feel_of_urine": "Constant urge to urinate even after voiding",
    "passage_of_gases": "Frequent release of gas from the digestive tract",
    "internal_itching": "Itching sensation felt inside the body",
    "toxic_look_(typhos)": "Looking severely ill with high fever and exhaustion",
    "depression": "Persistent sadness and loss of interest in activities",
    "irritability": "Being easily annoyed or agitated",
    "muscle_pain": "Aching or soreness in muscles",
    "altered_sensorium": "Changed level of consciousness or awareness",
    "red_spots_over_body": "Small red dots appearing across the skin",
    "belly_pain": "General discomfort or pain in the stomach area",
    "abnormal_menstruation": "Irregular, heavy, or painful menstrual periods",
    "dischromic_patches": "Discolored patches on skin (lighter or darker)",
    "watering_from_eyes": "Excessive tearing or watery eyes",
    "increased_appetite": "Abnormally strong desire to eat more food",
    "polyuria": "Producing abnormally large volumes of urine",
    "family_history": "Known genetic conditions running in the family",
    "mucoid_sputum": "Thick, sticky mucus coughed up from airways",
    "rusty_sputum": "Rust-colored phlegm (sign of possible pneumonia)",
    "lack_of_concentration": "Difficulty focusing or paying attention",
    "visual_disturbances": "Any abnormal changes in vision",
    "receiving_blood_transfusion": "Having received blood from a donor",
    "receiving_unsterile_injections": "Exposure to non-sterile needles",
    "coma": "State of prolonged unconsciousness",
    "stomach_bleeding": "Internal bleeding in the stomach lining",
    "distention_of_abdomen": "Abdomen becoming visibly swollen outward",
    "history_of_alcohol_consumption": "Regular or heavy alcohol use pattern",
    "blood_in_sputum": "Coughing up blood-tinged mucus",
    "prominent_veins_on_calf": "Clearly visible veins on the calf muscles",
    "palpitations": "Awareness of heartbeat; may feel racing or pounding",
    "painful_walking": "Pain experienced while walking",
    "pus_filled_pimples": "Pimples containing pus on the skin surface",
    "blackheads": "Small dark spots on skin from clogged pores",
    "scurring": "Scarring or marks left on the skin",
    "skin_peeling": "Skin flaking or peeling off in patches",
    "silver_like_dusting": "Fine silvery scales on skin surface (psoriasis sign)",
    "small_dents_in_nails": "Tiny pits or depressions on fingernail surface",
    "inflammatory_nails": "Nails that are red, swollen, or tender",
    "blister": "Fluid-filled bubble on the skin surface",
    "red_sore_around_nose": "Painful red area around the nostrils",
    "yellow_crust_ooze": "Yellow crusty discharge from skin lesion",
}


class MLService:
    def __init__(self):
        # Load ML models
        with open('ml_models/saved_models/svc.pkl', 'rb') as f:
            self.svc = pickle.load(f)
        with open('ml_models/saved_models/label_encoder.pkl', 'rb') as f:
            self.le = pickle.load(f)
            
        with open('ml_models/saved_models/vectorizer.pkl', 'rb') as f:
            self.vectorizer = pickle.load(f)
            
        with open('ml_models/saved_models/item_vectors.pkl', 'rb') as f:
            self.item_vectors = pickle.load(f)
            
        self.medicine_df = pd.read_pickle('ml_models/saved_models/medicine_df.pkl')
        
        # Load the raw dataset to build symptom map
        self.dataset = pd.read_csv('data/Training.csv')
        self.symptoms = list(self.dataset.columns[:-1])
        self.symptoms_dict = {symptom: idx for idx, symptom in enumerate(self.symptoms)}
        
        self.desc_df = pd.read_csv("data/description.csv") if os.path.exists("data/description.csv") else None
        self.precaution_df = pd.read_csv("data/precautions_df.csv") if os.path.exists("data/precautions_df.csv") else None
        self.diet_df = pd.read_csv("data/diets.csv") if os.path.exists("data/diets.csv") else None
        self.workout_df = pd.read_csv("data/workout_df.csv") if os.path.exists("data/workout_df.csv") else None
        self.medications_df = pd.read_csv("data/medications.csv") if os.path.exists("data/medications.csv") else None
        
        # Load symptom severity data
        self.severity_df = pd.read_csv("data/Symptom-severity.csv") if os.path.exists("data/Symptom-severity.csv") else None
        self.severity_dict = {}
        if self.severity_df is not None:
            for _, row in self.severity_df.iterrows():
                sym = str(row['Symptom']).strip()
                self.severity_dict[sym.lower()] = int(row['weight'])

    def _get_disease_info(self, disease_name: str) -> dict:
        """Retrieve all supplemental info for a disease name."""
        dis_lower = disease_name.lower().strip()
        desc = ""
        if self.desc_df is not None:
            disease_col = self.desc_df['Disease'].astype(str)
            mask = disease_col.str.lower().str.strip() == dis_lower
            res_desc = self.desc_df[mask]['Description']
            if not res_desc.empty:
                desc = str(res_desc.iloc[0])

        precautions = []
        if self.precaution_df is not None:
            disease_col = self.precaution_df['Disease'].astype(str)
            mask = disease_col.str.lower().str.strip() == dis_lower
            res_pre = self.precaution_df[mask]
            if not res_pre.empty:
                precautions = res_pre[['Precaution_1', 'Precaution_2', 'Precaution_3', 'Precaution_4']].iloc[0].tolist()

        diets = []
        if self.diet_df is not None:
            disease_col = self.diet_df['Disease'].astype(str)
            mask = disease_col.str.lower().str.strip() == dis_lower
            res_diet = self.diet_df[mask]['Diet']
            if not res_diet.empty:
                d_val = res_diet.iloc[0]
                if isinstance(d_val, str) and d_val.startswith('['):
                    import ast
                    try: diets = ast.literal_eval(d_val)
                    except: diets = [d_val]
                else:
                    diets = [d_val]

        workouts = []
        if self.workout_df is not None:
            disease_col = self.workout_df['disease'].astype(str)
            mask = disease_col.str.lower().str.strip() == dis_lower
            res_work = self.workout_df[mask]['workout']
            if not res_work.empty:
                workouts = res_work.tolist()

        # Get doctor recommendation
        doctor = DISEASE_DOCTOR_MAP.get(dis_lower, "General Physician")

        return {
            "disease": disease_name,
            "description": desc,
            "precautions": [str(p).strip() for p in precautions if str(p) != 'nan' and str(p).strip() != ''],
            "diets": diets,
            "workouts": workouts,
            "doctor": doctor,
        }

    def _get_symptom_severity(self, patient_symptoms: list) -> dict:
        """Return severity data for the given symptoms."""
        severity_data = {}
        for sym in patient_symptoms:
            sym_clean = sym.strip().lower()
            weight = self.severity_dict.get(sym_clean, 3)  # default midweight
            severity_data[sym] = weight
        return severity_data

    def _get_symptom_descriptions(self, patient_symptoms: list) -> dict:
        """Return real-life descriptions for each symptom."""
        descriptions = {}
        for sym in patient_symptoms:
            sym_clean = sym.strip().lower()
            descriptions[sym] = SYMPTOM_DESCRIPTIONS.get(sym_clean, "A clinical symptom that may indicate various conditions")
        return descriptions

    def predict_disease(self, patient_symptoms: list):
        """Predict the single top disease (legacy, kept for compatibility)."""
        input_vector = np.zeros(len(self.symptoms_dict))
        for item in patient_symptoms:
            if item in self.symptoms_dict:
                input_vector[self.symptoms_dict[item]] = 1

        prediction_encoded = self.svc.predict([input_vector])[0]
        disease_name = self.le.inverse_transform([prediction_encoded])[0]
        return self._get_disease_info(disease_name)

    def predict_top_diseases(self, patient_symptoms: list, top_k: int = 3):
        """Predict the top K most likely diseases using decision function scores."""
        input_vector = np.zeros(len(self.symptoms_dict))
        for item in patient_symptoms:
            if item in self.symptoms_dict:
                input_vector[self.symptoms_dict[item]] = 1

        # Use decision_function to get confidence scores per class
        confidence_map = {}
        try:
            scores = self.svc.decision_function([input_vector])[0]
            # Normalize to 0-100% range
            min_s = float(scores.min())
            max_s = float(scores.max())
            range_s = max_s - min_s if max_s != min_s else 1
            normalized = [(s - min_s) / range_s * 100 for s in scores]
            
            top_indices = scores.argsort()[-top_k:][::-1]
            top_diseases = self.le.inverse_transform(top_indices)
            
            for i, idx in enumerate(top_indices):
                confidence_map[self.le.inverse_transform([idx])[0]] = round(normalized[idx], 1)
        except Exception:
            # fallback: just return the single best
            prediction_encoded = self.svc.predict([input_vector])[0]
            disease_name = self.le.inverse_transform([prediction_encoded])[0]
            top_diseases = [disease_name]
            confidence_map[disease_name] = 95.0

        # Get symptom severity and descriptions
        severity_data = self._get_symptom_severity(patient_symptoms)
        symptom_descriptions = self._get_symptom_descriptions(patient_symptoms)

        results = []
        for disease_name in top_diseases:
            info = self._get_disease_info(disease_name)
            query = f"{disease_name} {' '.join(patient_symptoms)}"
            medicines = self.recommend_medicine(query, disease_name)
            info["medicines"] = medicines
            info["confidence"] = confidence_map.get(disease_name, 50.0)
            info["symptom_severity"] = severity_data
            info["symptom_descriptions"] = symptom_descriptions
            results.append(info)
        return results

    def recommend_medicine(self, query: str, disease_name: str = "", top_k: int = 5):
        """Recommend medicines using TF-IDF similarity with intelligent fallbacks."""
        query_vec = self.vectorizer.transform([query])
        sim_scores = cosine_similarity(query_vec, self.item_vectors).flatten()
        
        top_indices = sim_scores.argsort()[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            if sim_scores[idx] > 0:
                results.append(str(self.medicine_df.iloc[idx]['Drug_Name']))
        
        # Fallback 1: Try medications.csv (curated per-disease data)
        if len(results) == 0 and self.medications_df is not None and disease_name:
            dis_lower = disease_name.lower().strip()
            disease_col = self.medications_df['Disease'].astype(str)
            mask = disease_col.str.lower().str.strip() == dis_lower
            res_med = self.medications_df[mask]['Medication']
            if not res_med.empty:
                med_val = res_med.iloc[0]
                if isinstance(med_val, str) and med_val.startswith('['):
                    import ast
                    try:
                        results = ast.literal_eval(med_val)
                    except:
                        results = [med_val]
                else:
                    results = [str(med_val)]
                    
        # Fallback 2: String-matching in medicine tags
        if len(results) == 0:
            words = query.lower().split()
            for w in words:
                if len(w) > 3:
                    match_df = self.medicine_df[self.medicine_df['tags'].str.contains(w, case=False, na=False)]
                    if not match_df.empty:
                        results = match_df['Drug_Name'].head(top_k).tolist()
                        break

        # Final fallback: Honest message when no medicine exists
        if len(results) == 0:
            results = ["__NOT_INVENTED__"]
                
        return results

    def get_all_symptoms(self):
        return self.symptoms

try:
    ml_service = MLService()
except Exception as e:
    print(f"Warning: Could not initialize MLService: {e}")
    ml_service = None
