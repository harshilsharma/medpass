import os
import json
import tempfile
from models.patient_schema import PatientProfile, validate, to_dict, from_dict

DATA_FILE = "data/profile.json"

def load_profile():
    if not os.path.exists(DATA_FILE):
        return PatientProfile(
            name="",
            age=0,
            blood_type="",
            allergies=[],
            conditions=[],
            medications=[],
            last_visit="",
            doctor_notes=""
        )
    
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return from_dict(data)
    except Exception as e:
        print(f"Warning: Invalid JSON or read error: {e}")
        return PatientProfile(
            name="",
            age=0,
            blood_type="",
            allergies=[],
            conditions=[],
            medications=[],
            last_visit="",
            doctor_notes=""
        )

def save_profile(profile):
    if not validate(profile):
        raise ValueError("Invalid patient profile")
        
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    data = to_dict(profile)
    
    fd, temp_path = tempfile.mkstemp(dir=os.path.dirname(DATA_FILE))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        os.replace(temp_path, DATA_FILE)
    except Exception as e:
        os.unlink(temp_path)
        raise e
