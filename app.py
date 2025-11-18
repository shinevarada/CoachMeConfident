from fastapi import FastAPI
from pydantic import BaseModel
from google.cloud import storage
import joblib
import pandas as pd
import os

MODEL_GCS_PATH = os.environ.get("MODEL_GCS_PATH", "gs://your-bucket/models/confidence_model.joblib")
LOCAL_MODEL_PATH = "/tmp/model.joblib"

def download_model():
    client = storage.Client()
    bucket_name, blob_path = MODEL_GCS_PATH[5:].split("/", 1)
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(blob_path)
    blob.download_to_filename(LOCAL_MODEL_PATH)

app = FastAPI()

@app.on_event("startup")
def load_model():
    download_model()
    global model
    model = joblib.load(LOCAL_MODEL_PATH)

class FeatureInput(BaseModel):
    features: list[float]

@app.post("/predict")
def predict(inp: FeatureInput):
    df = pd.DataFrame([inp.features])
    pred = model.predict(df)[0]
    prob = model.predict_proba(df).max()
    return {"prediction": pred, "confidence": float(prob)}