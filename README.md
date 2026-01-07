# FastAPI ML Learning Project

This is a **learning project** where I built a simple FastAPI application and integrated a Machine Learning model to predict insurance premium category based on user details.

The main goal of this project was to:
- Learn FastAPI
- Understand Pydantic models
- Integrate ML models with APIs
- Handle real-world issues like dependency and version mismatches
- Understand how ML models behave in production-like environments

---

## What this project does

- Takes user details like age, height, weight, income, city, occupation, etc.
- Calculates derived values like:
  - BMI
  - Age group
  - Lifestyle risk
  - City tier
- Uses a trained ML model to predict the insurance premium category
- Returns the prediction as a JSON response

---

## Tech Used

- Python
- FastAPI
- Pydantic
- scikit-learn
- pandas
- Uvicorn

---

## Project Structure

fast_api_begin/
│
├── ML.py # Main FastAPI application
├── model.pkl # Trained ML model
├── README.md # Project documentation
├── fastapi/ # Virtual environment folder
└── other files...

API Endpoint
POST /predict

This endpoint predicts the insurance premium category.

Sample Request
{
  "age": 25,
  "weight": 70,
  "height": 1.75,
  "income_lpa": 6,
  "smoker": false,
  "city": "Pune",
  "occupation": "private_job"
}

Sample Response
{
  "predicted_category": "medium"
}
