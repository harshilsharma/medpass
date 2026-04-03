from dataclasses import dataclass, field, asdict
from typing import List

@dataclass
class PatientProfile:
    name: str = ""
    age: int = 0
    blood_type: str = ""
    allergies: List[str] = field(default_factory=list)
    conditions: List[str] = field(default_factory=list)
    medications: List[str] = field(default_factory=list)
    last_visit: str = ""
    doctor_notes: str = ""

def validate(profile: PatientProfile) -> bool:
    if not profile.name or not profile.name.strip():
        raise ValueError("Name must not be empty")
        
    if not isinstance(profile.age, int) or not (0 <= profile.age <= 120):
        # UI string conversion fallback check
        try:
            profile.age = int(profile.age)
            if not (0 <= profile.age <= 120):
                raise ValueError()
        except ValueError:
            raise ValueError("Age must be an integer between 0 and 120")
            
    valid_blood_types = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}
    if profile.blood_type not in valid_blood_types:
        raise ValueError(f"Blood type must be one of: {', '.join(sorted(valid_blood_types))}")
        
    if not isinstance(profile.allergies, list):
        raise ValueError("Allergies must be a list")
        
    if not isinstance(profile.conditions, list):
        raise ValueError("Conditions must be a list")
        
    if not isinstance(profile.medications, list):
        raise ValueError("Medications must be a list")
        
    return True

def to_dict(profile: PatientProfile) -> dict:
    return asdict(profile)

def from_dict(data: dict) -> PatientProfile:
    if not data:
        return PatientProfile()
        
    age_val = data.get("age", 0)
    try:
        age_val = int(age_val)
    except ValueError:
        age_val = 0

    return PatientProfile(
        name=str(data.get("name", "")),
        age=age_val,
        blood_type=str(data.get("blood_type", "")),
        allergies=list(data.get("allergies", [])),
        conditions=list(data.get("conditions", [])),
        medications=list(data.get("medications", [])),
        last_visit=str(data.get("last_visit", "")),
        doctor_notes=str(data.get("doctor_notes", ""))
    )
