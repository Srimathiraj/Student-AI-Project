import joblib
import os

model_path = os.path.join(os.path.dirname(__file__), "../models/student_model.pkl")
model = joblib.load(model_path)

def predict_performance(input_data):
    prediction = model.predict([input_data])[0]
    return round(prediction, 2)
