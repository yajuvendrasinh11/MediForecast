import pandas as pd
import numpy as np

def process_medicines():
    print("Loading A-Z Medicines dataset...")
    # Read the dataset
    df = pd.read_csv('../data/A_Z_medicines_dataset_of_India.csv')
    
    print(f"Original dataset size: {len(df)} rows")
    
    # We only need medicine name and composition
    df = df[['name', 'short_composition1', 'short_composition2']].copy()
    
    # Fill NaN values with empty strings
    df['short_composition1'] = df['short_composition1'].fillna('')
    df['short_composition2'] = df['short_composition2'].fillna('')
    
    # Combine compositions for easier searching
    df['composition'] = df['short_composition1'].astype(str).str.lower() + " " + df['short_composition2'].astype(str).str.lower()
    
    # Define mapping from ingredients to Disease/Reason
    ingredient_mapping = {
        'paracetamol': 'Fever, Pain, Headache, Body ache',
        'amoxycillin': 'Bacterial Infection, Throat Infection, Ear Infection',
        'azithromycin': 'Bacterial Infection, Cough, Cold',
        'cetirizine': 'Allergy, Cold, Sneezing, Runny Nose',
        'levocetirizine': 'Allergy, Cold, Sneezing, Runny Nose',
        'diclofenac': 'Pain, Inflammation, Joint Pain, Back Pain',
        'aceclofenac': 'Pain, Joint Pain, Arthritis, Backache',
        'pantoprazole': 'Acidity, Gas, Stomach Ulcer, GERD',
        'rabeprazole': 'Acidity, Gas, Heartburn',
        'omeprazole': 'Acidity, Gas, Heartburn',
        'domperidone': 'Vomiting, Nausea, Digestion',
        'ondansetron': 'Vomiting, Nausea',
        'metformin': 'Diabetes, High Blood Sugar',
        'glimepiride': 'Diabetes, High Blood Sugar',
        'amlodipine': 'Hypertension, High Blood Pressure',
        'telmisartan': 'Hypertension, High Blood Pressure',
        'losartan': 'Hypertension, High Blood Pressure',
        'atorvastatin': 'High Cholesterol, Heart Disease',
        'rosuvastatin': 'High Cholesterol',
        'ibuprofen': 'Pain, Fever, Inflammation',
        'nimesulide': 'Pain, Fever',
        'fluconazole': 'Fungal Infection, Itching',
        'itraconazole': 'Fungal Infection, Ringworm',
        'ketoconazole': 'Fungal Infection, Dandruff',
        'clotrimazole': 'Fungal Infection, Itching',
        'cefixime': 'Bacterial Infection, UTI, Typhoid',
        'ofloxacin': 'Bacterial Infection, Diarrhea, UTI',
        'ciprofloxacin': 'Bacterial Infection, UTI',
        'levofloxacin': 'Bacterial Infection, Pneumonia',
        'metronidazole': 'Stomach Infection, Diarrhea',
        'albendazole': 'Worm Infection, Parasite',
        'ivermectin': 'Worm Infection, Parasite',
        'montelukast': 'Asthma, Breathing Problem, Allergy',
        'salbutamol': 'Asthma, Cough, Breathing Problem',
        'ambroxol': 'Cough, Mucus, Chest Congestion',
        'dextromethorphan': 'Dry Cough',
        'chlorpheniramine': 'Allergy, Cold, Cough',
        'phenylephrine': 'Cold, Nasal Congestion, Blocked Nose',
        'vitamin': 'Vitamin Deficiency, Weakness, Immunity',
        'calcium': 'Calcium Deficiency, Bone Health',
        'iron': 'Anemia, Iron Deficiency, Weakness',
        'folic acid': 'Anemia, Pregnancy Support',
        'mecobalamin': 'Nerve Pain, Vitamin B12 Deficiency',
        'methylcobalamin': 'Nerve Pain, Vitamin B12 Deficiency',
        'pregabalin': 'Nerve Pain, Neuropathy',
        'gabapentin': 'Nerve Pain',
        'clopidogrel': 'Blood Clots, Heart Attack Prevention',
        'aspirin': 'Blood Clots, Heart Attack Prevention, Pain',
        'alprazolam': 'Anxiety, Stress, Sleep Disorder',
        'clonazepam': 'Anxiety, Seizures',
        'escitalopram': 'Depression, Anxiety',
        'thyroxine': 'Hypothyroidism, Thyroid',
        'levothyroxine': 'Hypothyroidism, Thyroid',
        'sildenafil': 'Erectile Dysfunction',
        'tadalafil': 'Erectile Dysfunction',
        'finasteride': 'Hair Loss, Prostate Enlargement',
        'minoxidil': 'Hair Loss, Baldness',
        'latanoprost': 'Glaucoma, Eye Pressure',
        'timolol': 'Glaucoma, Eye Pressure',
        'mometasone': 'Skin Allergy, Eczema, Rash',
        'clobetasol': 'Skin Allergy, Psoriasis, Eczema',
        'betamethasone': 'Skin Allergy, Inflammation',
        'hydrocortisone': 'Skin Allergy, Rash',
        'fusidic acid': 'Skin Infection, Bacterial Infection',
        'mupirocin': 'Skin Infection, Wound',
        'povidone iodine': 'Wound, Cut, Antiseptic',
        'chlorhexidine': 'Mouth Wash, Antiseptic',
        'lignocaine': 'Local Anesthesia, Pain Relief',
        'lidocaine': 'Local Anesthesia, Pain Relief',
        'tramadol': 'Severe Pain',
        'buprenorphine': 'Severe Pain',
        'lactulose': 'Constipation',
        'bisacodyl': 'Constipation',
        'ispaghula': 'Constipation',
        'loperamide': 'Diarrhea, Loose Motions',
        'racecadotril': 'Diarrhea',
        'ursodeoxycholic acid': 'Liver Disease, Gallstones',
        'silymarin': 'Liver Protection',
        'tamsulosin': 'Prostate Enlargement, Kidney Stones',
        'alfuzosin': 'Prostate Enlargement',
        'sertraline': 'Depression, Anxiety',
        'duloxetine': 'Depression, Nerve Pain',
        'venlafaxine': 'Depression, Anxiety',
        'mirtazapine': 'Depression, Sleep Trouble',
        'olanzapine': 'Schizophrenia, Bipolar Disorder',
        'risperidone': 'Schizophrenia, Bipolar Disorder',
        'quetiapine': 'Schizophrenia, Bipolar Disorder',
        'aripiprazole': 'Schizophrenia, Bipolar Disorder',
        'lithium': 'Bipolar Disorder',
        'sodium valproate': 'Epilepsy, Seizures',
        'levetiracetam': 'Epilepsy, Seizures',
        'carbamazepine': 'Epilepsy, Seizures',
        'phenytoin': 'Epilepsy, Seizures',
        'oxybutynin': 'Frequent Urination',
        'tolterodine': 'Frequent Urination',
        'nitrofurantoin': 'UTI, Urine Infection',
        'fosfomycin': 'UTI, Urine Infection',
        'azathioprine': 'Autoimmune Disease',
        'methotrexate': 'Autoimmune Disease, Arthritis',
        'hydroxychloroquine': 'Autoimmune Disease, Malaria',
        'sulfasalazine': 'Autoimmune Disease, Arthritis',
        'mesalamine': 'Ulcerative Colitis, Crohn\'s Disease',
        'budesonide': 'Asthma, Crohn\'s Disease',
        'formoterol': 'Asthma, COPD',
        'salmeterol': 'Asthma, COPD',
        'tiotropium': 'COPD',
        'ipratropium': 'COPD, Asthma',
        'glycopyrrolate': 'COPD',
        'doxofylline': 'Asthma, COPD',
        'theophylline': 'Asthma, COPD',
        'pirfenidone': 'Idiopathic Pulmonary Fibrosis',
        'nintedanib': 'Idiopathic Pulmonary Fibrosis',
        'sildenafil': 'Pulmonary Arterial Hypertension',
        'bosentan': 'Pulmonary Arterial Hypertension',
        'ambrisentan': 'Pulmonary Arterial Hypertension',
        'macitentan': 'Pulmonary Arterial Hypertension',
        'selexipag': 'Pulmonary Arterial Hypertension',
        'riociguat': 'Pulmonary Arterial Hypertension',
        'iloprost': 'Pulmonary Arterial Hypertension',
        'epoprostenol': 'Pulmonary Arterial Hypertension',
        'treprostinil': 'Pulmonary Arterial Hypertension',
    }
    
    # List to store mapped rows
    mapped_data = []
    
    print("Mapping ingredients to diseases...")
    for idx, row in df.iterrows():
        medicine_name = row['name']
        composition = row['composition']
        
        found_reasons = set()
        for ingredient, reason in ingredient_mapping.items():
            if ingredient in composition:
                found_reasons.add(reason)
                
        if found_reasons:
            # Combine all found reasons into one string
            combined_reason = ", ".join(list(found_reasons))
            # Description is essentially the same for our ML vectorizer, but we format it nicely
            description = f"Used for treating {combined_reason.lower()}"
            
            mapped_data.append({
                'Drug_Name': medicine_name,
                'Reason': combined_reason,
                'Description': description
            })
            
    # Create final dataframe
    final_df = pd.DataFrame(mapped_data)
    
    # Add index starting from 1
    final_df.insert(0, 'index', range(1, len(final_df) + 1))
    
    print(f"Mapped {len(final_df)} medicines successfully.")
    
    # Save to the required format
    output_path = '../data/medicine.csv'
    final_df.to_csv(output_path, index=False)
    print(f"Saved mapped data to {output_path}")

if __name__ == "__main__":
    process_medicines()
