import os
import pandas as pd
import joblib
from sqlalchemy import create_engine

# Reads data/students.csv, scores predictions using the saved model,
# and inserts into the DB's StudentRecord table.

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///students.db")
MODEL_PATH = os.getenv("MODEL_PATH", "models/student_model.joblib")
CSV_PATH = os.getenv("CSV_PATH", "data/students.csv")

engine = create_engine(DATABASE_URL)
model = joblib.load(MODEL_PATH)
df = pd.read_csv(CSV_PATH)

# Keep feature columns aligned with training
numeric_features = ["age","previous_marks","attendance_percent","study_hours_per_week","family_income"]
categorical_features = ["gender","parental_education","internet_access","extra_classes"]

X = df[numeric_features + categorical_features]
proba = model.predict_proba(X)[:,1]
pred = (proba >= 0.5).astype(int)

out = pd.DataFrame({
    "student_id": df.get("student_id", pd.Series([None]*len(df))),
    "gender": df["gender"],
    "age": df["age"],
    "previous_marks": df["previous_marks"],
    "attendance_percent": df["attendance_percent"],
    "study_hours_per_week": df["study_hours_per_week"],
    "parental_education": df["parental_education"],
    "family_income": df["family_income"],
    "internet_access": df["internet_access"],
    "extra_classes": df["extra_classes"],
    "predicted": ["Pass" if p==1 else "Fail" for p in pred],
    "probability": proba
})

# Create table if not exists compatible with Flask model
with engine.begin() as conn:
    conn.exec_driver_sql("""
    CREATE TABLE IF NOT EXISTS student_record (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id VARCHAR(64),
        gender VARCHAR(16),
        age INTEGER,
        previous_marks FLOAT,
        attendance_percent FLOAT,
        study_hours_per_week FLOAT,
        parental_education VARCHAR(64),
        family_income FLOAT,
        internet_access VARCHAR(8),
        extra_classes VARCHAR(8),
        predicted VARCHAR(8),
        probability FLOAT
    )
    """)

out.to_sql("student_record", engine, if_exists="append", index=False)
print(f"Inserted {len(out)} rows into student_record")
