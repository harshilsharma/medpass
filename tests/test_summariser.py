import pytest
from backend import ai_summariser
from models.patient_schema import PatientProfile

@pytest.fixture(autouse=True)
def disable_gemini(monkeypatch):
    monkeypatch.setattr(ai_summariser, "HAS_GENAI", False)

def test_local_fallback_summary_contains_name():
    profile = PatientProfile(name="Charlie", age=50, blood_type="AB+")
    summary = ai_summariser.generate_summary(profile)
    
    assert "Charlie" in summary
    assert "Local summary · Gemini unavailable" in summary

def test_local_fallback_summary_contains_allergies():
    profile = PatientProfile(
        name="Charlie", 
        age=50, 
        blood_type="AB+", 
        allergies=["Penicillin", "Sulfa"]
    )
    summary = ai_summariser.generate_summary(profile)
    
    assert "Penicillin" in summary
    assert "Sulfa" in summary

def test_local_fallback_contains_critical_section():
    profile = PatientProfile(
        name="Charlie", 
        age=50, 
        blood_type="AB+", 
        allergies=["Latex"]
    )
    summary = ai_summariser.generate_summary(profile)
    
    assert "CRITICAL Allergies:" in summary
    assert "Latex" in summary
