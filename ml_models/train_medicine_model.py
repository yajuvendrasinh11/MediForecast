import pandas as pd
import numpy as np
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os

def train():
    print("Loading medicine data...")
    df = pd.read_csv('../data/medicine.csv')
    df.dropna(inplace=True)

    # Simple preprocessing matching notebook
    df['Reason'] = df['Reason'].apply(lambda x: str(x).split())
    df['Description'] = df['Description'].apply(lambda x: str(x).split())
    df['Description'] = df['Description'].apply(lambda x:[i.replace(" ","") for i in x])
    
    df['tags'] = df['Description'] + df['Reason']
    df['tags'] = df['tags'].apply(lambda x: " ".join(x))
    
    print("Training vectorizer...")
    vectorizer = TfidfVectorizer(max_features=5000, stop_words='english')
    item_vectors = vectorizer.fit_transform(df['tags'])
    
    # DO NOT precalculate cosine_similarity here to avoid OOM for 150k rows
    # It requires 169GB of RAM. We will compute it on the fly for the query vector.

    os.makedirs('saved_models', exist_ok=True)
    
    with open('saved_models/vectorizer.pkl', 'wb') as f:
        pickle.dump(vectorizer, f)
    
    # Save processed dataframe and its vectors for fast inference
    with open('saved_models/item_vectors.pkl', 'wb') as f:
        pickle.dump(item_vectors, f)
        
    df[['index', 'Drug_Name', 'tags']].to_pickle('saved_models/medicine_df.pkl')

    print("Medicine recommendation model saved.")

if __name__ == "__main__":
    train()
