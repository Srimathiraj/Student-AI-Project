import pandas as pd
import os

DATA_DIR = "data"
INTERVENTIONS_CSV = os.path.join(DATA_DIR, "interventions.csv")
STUDENTS_CSV = os.path.join(DATA_DIR, "students.csv")

os.makedirs(DATA_DIR, exist_ok=True)

# Ensure interventions CSV headers
if not os.path.exists(INTERVENTIONS_CSV) or os.path.getsize(INTERVENTIONS_CSV) == 0:
    pd.DataFrame(columns=["Student", "Type", "Goal", "Start", "End"]).to_csv(INTERVENTIONS_CSV, index=False)
    print(f"Initialized {INTERVENTIONS_CSV}")

# Ensure students CSV has minimal sample if missing
if not os.path.exists(STUDENTS_CSV) or os.path.getsize(STUDENTS_CSV) == 0:
    sample = pd.DataFrame([
        ["Sample Student", 4, 65, 6, 55, 3, 58, 'D']
    ], columns=["name", "study_hours", "attendance", "sleep", "previous_marks", "internet_usage", "predicted_score", "grade"])
    sample.to_csv(STUDENTS_CSV, index=False)
    print(f"Initialized {STUDENTS_CSV} with sample row")

print("Data initialization complete.")