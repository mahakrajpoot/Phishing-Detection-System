
import os
import json
import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl

from feature_extractor import extract_url_features


# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(BASE_DIR, "models", "url_model.joblib")
FEATURE_PATH = os.path.join(BASE_DIR, "models", "url_feature_names.json")


# Load trained model
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError("Trained model not found. Train the model first.")

model = joblib.load(MODEL_PATH)

with open(FEATURE_PATH, "r") as file:
    feature_names = json.load(file)


# Create API
app = FastAPI(
    title="Advanced Phishing Detection API",
    description="ML-powered URL phishing detection system",
    version="1.0"
)


# Allow frontend connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class URLRequest(BaseModel):
    url: str


@app.get("/")
def home():
    return {
        "message": "Phishing Detection API is running",
        "status": "active"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model_loaded": True
    }


@app.post("/scan")
def scan_url(request: URLRequest):

    url = request.url.strip()

    if not url:
        raise HTTPException(
            status_code=400,
            detail="Please enter a URL."
        )

    try:
        # Extract the same features used during training
        features = extract_url_features(url)

        # Arrange features in the exact training order
        input_data = pd.DataFrame(
            [[features[name] for name in feature_names]],
            columns=feature_names
        )

        # Predict
        prediction = int(model.predict(input_data)[0])
        probabilities = model.predict_proba(input_data)[0]

        phishing_index = list(model.classes_).index(0)
        phishing_probability = float(probabilities[phishing_index])

        risk_score = round(phishing_probability * 100, 2)

        if risk_score >= 70:
            risk_level = "High"
        elif risk_score >= 40:
            risk_level = "Medium"
        else:
            risk_level = "Low"

        if prediction == 0:
            result = "Phishing"
        else:
            result = "Legitimate"

        return {
            "url": url,
            "prediction": result,
            "is_phishing": prediction == 0,
            "phishing_probability": round(phishing_probability * 100, 2),
            "risk_score": risk_score,
            "risk_level": risk_level,
            "message": (
                "Potential phishing URL detected."
                if prediction == 0
                else "URL classified as legitimate by the ML model."
            ),
            "disclaimer": (
                "This is an ML prediction, not a guarantee of website safety."
            )
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"URL scanning failed: {str(error)}"
        )
