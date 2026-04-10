# 🏥 Medicare AI - Personalized Healthcare System

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-%23F7931E.svg?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

**Medicare AI** is a state-of-the-art, AI-powered healthcare recommendation platform designed to bridge medical informatics with clinical guidance. It leverages advanced Machine Learning to analyze user-reported symptoms, predict potential medical conditions, and provide comprehensive, actionable treatment plans.

![Medicare AI Preview](static/readme_preview.png)

## ✨ Key Features

-   **🧠 AI-Driven Diagnostics**: Utilizes a Support Vector Machine (SVC) model to evaluate symptoms and predict likely diseases with high accuracy.
-   **💊 Smart Medicine Recommender**: Personalized pharmacotherapy suggestions using TF-IDF similarity matching against a clinical dataset of 150,000+ medicines.
-   **📋 Comprehensive Health Reports**: Generates detailed diagnostic cards including condition descriptions, precautions, dietary guidelines, and lifestyle workouts.
-   **🎨 Premium Glassmorphism UI**: A modern, responsive dashboard built with a "Glassmorphism" aesthetic, featuring fluid animations and a sleek user experience.
-   **🔐 Secure Patient Portal**: Built-in authentication system using JWT tokens and bcrypt hashing for secure session management and health history tracking.
-   **📊 Analytical Dashboard**: Admin overview for tracking system usage, health trends, and user management.
-   **📄 PDF Export**: Download professional, clinical-grade diagnostic reports ready for doctor consultation.

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | Vanilla ES6+ JavaScript, CSS3 (Glassmorphism), Chart.js, Outfit Typography |
| **Backend** | FastAPI (Python), SQLAlchemy ORM, SQLite |
| **Machine Learning** | Scikit-learn (SVC), TF-IDF Vectorization, Pandas, NumPy |
| **Security** | OAuth2 with JWT, Bcrypt Password Hashing |

## 🚀 Getting Started

### Prerequisites

- Python 3.11 or higher
- Pip (Python Package Manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/medicare-ai.git
   cd medicare-ai
   ```

2. **Set up a virtual environment** (Recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the platform**
   ```bash
   # Run the start script
   start.bat
   # OR run via uvicorn directly
   uvicorn backend.main:app --reload
   ```

5. **Access the Application**
   Open your browser and navigate to `http://localhost:8000`

## 📑 System Architecture

The system follows a modern decoupled architecture:
1.  **Input Layer**: Intelligent symptom selection with A-Z filtering and real-time search.
2.  **Processing Layer**: FastAPI backend handles logic, ML prediction, and similarity matching.
3.  **Data Layer**: SQLite handles user data, while trained Scikit-learn models (`.pkl`) drive the AI engine.
4.  **Output Layer**: Dynamic rendering of diagnostic cards and interactive health charts.

## 🛡️ Case Disclaimer

*This system is intended for informational and educational purposes only. It is not a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition.*

---
Developed with ❤️ for a healthier future.
