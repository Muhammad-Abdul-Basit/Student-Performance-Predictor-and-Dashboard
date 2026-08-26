from django.conf import settings
import os
import joblib
import numpy as np
import logging

logger=logging.getLogger(__name__)

#Getting path for each model of ML
MODEL_PATH =os.path.join(settings.BASE_DIR, "students/ml/best_model.pkl")
SCALER_PATH=os.path.join(settings.BASE_DIR, "students/ml/scaler.pkl")

#Loading model file of ML
try:
    model=joblib.load(MODEL_PATH)
    logger.info(f"Model file is loading from {MODEL_PATH}")
except Exception as e:
    logger.warning(f"Model file is not loading {e}")
    model=None

#Loading scaler file of ML
try:
    scaler=joblib.load(SCALER_PATH)
    logger.info(f"Scaler file is loading from {SCALER_PATH}")
except Exception as e:
    scaler=None
    logger.warning(f"Scaler file is not loading {e}")

#This code portion is to resolve the encoding problem
grade_map = {
    "A": 1,
    "A-": 2,
    "B+": 3,
    "B": 4,
    "B-": 5,
    "C": 6,
    "D": 7,
    "F": 8
}

# Reverse map for displaying grade
grade_reverse_map = {v: k for k, v in grade_map.items()}


# Safe float converter
def _to_float_safe(v, default=0.0):
    try:
        return float(v)
    except Exception:
        return float(default)
    
#Defining prediction function
def predict_student(student, return_str=False):
    if model is None:
        raise RuntimeError("Model not loaded")
    try:
        features=np.array([[
            _to_float_safe(student.attendance_percentage),
            _to_float_safe(student.midterm_score),
            _to_float_safe(student.assignments_avg),
            _to_float_safe(student.quizzes_avg),
            _to_float_safe(student.participation_score)
        ]], dtype=float)

        if scaler is not None:
            features = scaler.transform(features)
            # Predict
        pred = model.predict(features)
        pred_value = int(np.asarray(pred).ravel()[0])  # numeric grade
        
        if return_str:
            return grade_reverse_map.get(pred_value, "Unknown")
        return pred_value


    except Exception as e:
        logger.warning(
            f"Prediction failed for {getattr(student,'Student_ID','?')}: {e}"
        )
        return "Unknown" if return_str else None