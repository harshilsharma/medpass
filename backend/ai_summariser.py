import os
from models.patient_schema import to_dict

try:
    import google.generativeai as genai
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

def generate_summary(profile) -> str:
    prompt = _build_prompt(profile)
    fallback = _generate_local(profile)

    api_key = os.getenv("GEMINI_API_KEY")
    if not HAS_GENAI or not api_key:
        return fallback

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        if response and getattr(response, "text", None):
            return response.text
        return fallback
    except Exception:
        return fallback

def _build_prompt(profile) -> str:
    data = to_dict(profile)
    return (
        "You are a medical AI assistant. Summarize this patient profile objectively.\n"
        "Highlight life-threatening parameters and prefix severe allergies or critical conditions with 'CRITICAL:'.\n\n"
        f"Patient Data:\n{data}"
    )

def _generate_local(profile) -> str:
    try:
        lines = ["Local summary · Gemini unavailable", ""]
        lines.append(f"Patient: {getattr(profile, 'name', 'Unknown')}, Age: {getattr(profile, 'age', 'N/A')}, Blood: {getattr(profile, 'blood_type', 'N/A')}")
        
        allergies = getattr(profile, 'allergies', [])
        if allergies:
            lines.append("CRITICAL Allergies: " + ", ".join(allergies))
            
        conditions = getattr(profile, 'conditions', [])
        if conditions:
            lines.append("Conditions: " + ", ".join(conditions))
            
        medications = getattr(profile, 'medications', [])
        if medications:
            lines.append("Medications: " + ", ".join(medications))
            
        return "\n".join(lines)
    except Exception:
        return "Local summary · Gemini unavailable\n\nError formatting local summary."
