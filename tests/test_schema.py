import pytest
from models.patient_schema import PatientProfile, validate, to_dict, from_dict

def test_valid_profile_passes_validation():
    profile = PatientProfile(
        name="John Doe",
        age=30,
        blood_type="O+",
        allergies=["Peanuts"],
        conditions=[],
        medications=[]
    )
    assert validate(profile) is True

def test_empty_name_raises_value_error():
    profile = PatientProfile(name="", age=30, blood_type="O+")
    with pytest.raises(ValueError, match="Name must not be empty"):
        validate(profile)

def test_invalid_age_raises_value_error():
    profile = PatientProfile(name="John Doe", age=-1, blood_type="O+")
    with pytest.raises(ValueError, match="Age must be"):
        validate(profile)
        
    profile.age = 150
    with pytest.raises(ValueError, match="Age must be"):
        validate(profile)

def test_invalid_blood_type_raises_value_error():
    profile = PatientProfile(name="John Doe", age=30, blood_type="X")
    with pytest.raises(ValueError, match="Blood type must be one of"):
        validate(profile)

def test_to_dict_and_from_dict_roundtrip():
    original = PatientProfile(
        name="Alice",
        age=25,
        blood_type="A+",
        allergies=["Dust"],
        conditions=["Asthma"],
        medications=["Inhaler"],
        last_visit="2023-10-01",
        doctor_notes="Doing well"
    )
    data = to_dict(original)
    restored = from_dict(data)
    
    assert restored.name == original.name
    assert restored.age == original.age
    assert restored.blood_type == original.blood_type
    assert restored.allergies == original.allergies
    assert restored.conditions == original.conditions
    assert restored.medications == original.medications
    assert restored.last_visit == original.last_visit
    assert restored.doctor_notes == original.doctor_notes
