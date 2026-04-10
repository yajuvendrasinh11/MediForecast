@echo off
echo Starting AI Health and Wellness Recommender Backend...
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8080 --reload
pause
