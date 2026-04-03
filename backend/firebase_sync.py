import os
import re
from models.patient_schema import PatientProfile, to_dict, from_dict

try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    HAS_FIREBASE = True
except ImportError:
    HAS_FIREBASE = False

db = None

def _init_firebase():
    global db
    if not HAS_FIREBASE:
        return False
    if db is not None:
        return True
    try:
        if not firebase_admin._apps:
            cred_path = os.getenv("FIREBASE_CREDENTIALS")
            if cred_path and os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
            else:
                return False
        db = firestore.client()
        return True
    except Exception:
        return False

def push_profile(profile) -> bool:
    try:
        if not _init_firebase():
            return False
            
        name = getattr(profile, "name", "unknown")
        doc_id = re.sub(r'[^a-zA-Z0-9_\-]', '_', name)
        if not doc_id:
            return False
            
        data = to_dict(profile)
        db.collection("patients").document(doc_id).set(data)
        return True
    except Exception:
        return False

def fetch_profile(name: str):
    try:
        if not _init_firebase():
            return None
            
        doc_id = re.sub(r'[^a-zA-Z0-9_\-]', '_', name)
        doc_ref = db.collection("patients").document(doc_id)
        doc = doc_ref.get()
        
        if doc.exists:
            return from_dict(doc.to_dict())
        return None
    except Exception:
        return None
