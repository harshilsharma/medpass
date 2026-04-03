import os
import pytest
from backend import profile_manager
from models.patient_schema import PatientProfile

@pytest.fixture
def temp_data_file(tmp_path):
    original_path = profile_manager.DATA_FILE
    temp_file = tmp_path / "profile.json"
    profile_manager.DATA_FILE = str(temp_file)
    yield str(temp_file)
    profile_manager.DATA_FILE = original_path

def test_save_and_load_returns_same_profile(temp_data_file):
    profile = PatientProfile(name="Bob", age=45, blood_type="B-")
    
    profile_manager.save_profile(profile)
    loaded = profile_manager.load_profile()
    
    assert loaded.name == profile.name
    assert loaded.age == profile.age
    assert loaded.blood_type == profile.blood_type

def test_load_missing_file_returns_defaults(temp_data_file):
    if os.path.exists(temp_data_file):
        os.remove(temp_data_file)
        
    loaded = profile_manager.load_profile()
    
    assert loaded.name == ""
    assert loaded.age == 0
    assert loaded.blood_type == ""

def test_save_invalid_profile_raises(temp_data_file):
    invalid_profile = PatientProfile(name="")
    
    with pytest.raises(ValueError):
        profile_manager.save_profile(invalid_profile)
