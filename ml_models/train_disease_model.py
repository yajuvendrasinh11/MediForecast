import pandas as pd
import numpy as np
import pickle
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import os

def train():
    print("Loading data...")
    dataset = pd.read_csv('../data/Training.csv')
    
    X = dataset.drop('prognosis', axis=1)
    y = dataset['prognosis']

    print("Encoding labels...")
    le = LabelEncoder()
    le.fit(y)
    Y = le.transform(y)

    print("Training SVC model...")
    X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size=0.3, random_state=20)
    
    svc = SVC(kernel='linear', probability=True)
    svc.fit(X_train, y_train)

    accuracy = svc.score(X_test, y_test)
    print(f"Model trained with accuracy: {accuracy:.4f}")

    os.makedirs('saved_models', exist_ok=True)
    with open('saved_models/svc.pkl', 'wb') as f:
        pickle.dump(svc, f)
    with open('saved_models/label_encoder.pkl', 'wb') as f:
        pickle.dump(le, f)
        
    print("Model saved to saved_models/svc.pkl")

if __name__ == "__main__":
    train()
