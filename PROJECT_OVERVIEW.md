# Project Definition: Medicare AI - Personalized Healthcare System

## 1. Project Overview
**Medicare AI** is an advanced, AI-powered healthcare recommendation platform designed to bridge medical informatics with clinical guidance. It serves as a digital health consultant that analyzes user-reported symptoms to predict potential medical conditions and provide comprehensive, actionable treatment plans.

## 2. Core Features
*   **AI-Driven Diagnostics**: Uses a Support Vector Machine (SVC) machine learning model to analyze symptoms and predict the top most likely diseases.
*   **Symptom-Specific Reporting**: Generates unique, individual diagnostic cards for each concern (e.g., "Fever Report", "Skin Rash Report") to ensure focused medical insights.
*   **Comprehensive Treatment Plans**:
    *   **Pharmacotherapy**: Personalized medicine recommendations using TF-IDF similarity matching against a dataset of 150,000+ medicines.
    *   **Clinical Overviews**: Detailed descriptions of predicted conditions.
    *   **Preventative Measures**: Step-by-step precautions to manage the condition.
    *   **Lifestyle Guidance**: Tailored dietary guidelines and physical therapy (workouts) suggestions.
*   **Secure Patient Portal**: Built-in authentication system with JWT tokens for secure user sessions and history tracking.
*   **Admin Dashboard**: Analytical overview of system usage, user management, and health search trends.
*   **PDF Export**: Capability to download professional, print-ready diagnostic reports for clinical consultation.

## 3. Technology Stack
### Frontend
*   **Language**: Modern JavaScript (Vanilla ES6+).
*   **UI/UX**: Custom CSS with a premium "Glassmorphism" aesthetic, featuring dynamic animations (Outfit typography, HSL color palettes).
*   **Responsiveness**: Fully adaptive grid layout for desktop and mobile viewing.

### Backend
*   **Framework**: FastAPI (High-performance Python 3.11+ framework).
*   **Database**: SQLite with SQLAlchemy ORM for managing users and search history.
*   **Security**: Boron-standard password hashing (bcrypt) and OAuth2 with JWT tokens.

### Machine Learning & Data
*   **Disease Prediction**: Scikit-learn SVC model trained on standard clinical symptom datasets.
*   **Medicine Recommendation**: TF-IDF Vectorization and Cosine Similarity matching for intelligent drug suggestions based on symptoms and conditions.
*   **Data Processing**: Pandas and NumPy for high-speed data manipulation and retrieval.

## 4. System Architecture
1.  **Input Layer**: User selects symptoms via an A-Z filtered interface.
2.  **Processing Layer**: The backend `ml_service` vectorizes the tokens and runs parallel cross-referencing against diagnostic models and medicine datasets.
3.  **Data Layer**: Robust matching logic ensures clinical data (diets, precautions, descriptions) is accurately retrieved even with case discrepancies or data imperfections.
4.  **Output Layer**: Resulting predictions are deduplicated and rendered into dynamic, interactive UI cards for the user.

---
**Disclaimer**: *This system is intended for informational/educational purposes and does not replace professional medical advice.*
