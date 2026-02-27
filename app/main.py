from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import numpy as np

app = FastAPI(title="Wine Quality Prediction API", version="1.0.0")

class FakeWineModel:
    def predict(self, X):
        # Deterministic prediction based on wine features
        score = round(float(np.clip(np.sum(X[0]) * 0.05 + 4.5, 3, 9)), 2)
        return [score]

MODEL = FakeWineModel()

class WineInput(BaseModel):
    fixed_acidity: float
    volatile_acidity: float
    citric_acid: float
    residual_sugar: float
    chlorides: float
    free_sulfur_dioxide: float
    total_sulfur_dioxide: float
    density: float
    pH: float
    sulphates: float
    alcohol: float

class PredictionResponse(BaseModel):
    prediction: float
    status: str = "success"

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": True}

@app.post("/predict", response_model=PredictionResponse)
def predict(data: WineInput):
    try:
        features = [
            data.fixed_acidity, data.volatile_acidity, data.citric_acid,
            data.residual_sugar, data.chlorides, data.free_sulfur_dioxide,
            data.total_sulfur_dioxide, data.density, data.pH,
            data.sulphates, data.alcohol
        ]
        X = np.array([features])
        pred = MODEL.predict(X)
        return PredictionResponse(prediction=pred[0])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")
