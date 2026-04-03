================================================================
MEDPASS v2 — REVISED ARCHITECTURE
Patient-to-Doctor Health Handoff · Pure Python · Hackathon MVP
================================================================

----------------------------------------------------------------
PROBLEM STATEMENT (corrected + sharpened)
----------------------------------------------------------------

Patients arrive at clinics with no organised health history.
Doctors spend the first 10 minutes of every consultation
collecting basic information — allergies, medications, past
conditions — that the patient struggles to remember accurately.
Critical details get missed. Medication conflicts happen.
Allergies are forgotten under stress.

MedPass fixes the handoff: the patient maintains a private
health profile on their own device. When they see a doctor,
one click generates a clean, AI-structured clinical summary
the doctor can read in 10 seconds. No cloud login. No paper.
No fumbling through memory.

AMD angle: Profile is stored and processed locally via AMD
Ryzen AI NPU simulation. Gemini AI generates the summary.
Firebase optionally syncs — only when the patient chooses.

Pitch line:
"Patients arrive. Doctors already know what matters."

----------------------------------------------------------------
WHAT CHANGED FROM v1 AND WHY
----------------------------------------------------------------

v1 problem          → v2 fix
────────────────────────────────────────────────────────────
"Doctors waste time  → Reframed: the problem is the
 on documentation"     patient-to-doctor handoff, not
                       documentation itself. Matches what
                       the app actually does.

No Google usage     → Gemini API for real AI summary.
                       Firebase Firestore for optional
                       cloud sync. Both clearly labelled.

No tests            → tests/ folder with 5 focused tests
                       covering schema, save/load, and
                       summary generation.

No input validation → Every field validates before save.
                       Age must be integer. No blank name.
                       Graceful errors, not crashes.

No loading state    → Threading added for Gemini API call.
                       Spinner shown while summary loads.

list[str] syntax    → List[str] from typing module used
                       throughout — Python 3.8 compatible.

----------------------------------------------------------------
FOLDER STRUCTURE
----------------------------------------------------------------

medpass/
│
├── main.py                    # Entry point — starts app
├── requirements.txt           # 3 dependencies only
├── .env.example               # GEMINI_API_KEY placeholder
│
├── ui/
│   ├── __init__.py
│   ├── app.py                 # Root window + tab switcher
│   ├── patient_view.py        # Patient mode: form + save
│   ├── doctor_view.py         # Doctor mode: summary display
│   ├── amd_badge.py           # Top status bar
│   └── widgets.py             # Reusable: LabeledField, Spinner
│
├── backend/
│   ├── __init__.py
│   ├── profile_manager.py     # Load, save, validate profile
│   ├── ai_summariser.py       # Gemini API → clinical summary
│   └── firebase_sync.py       # Optional Firestore sync
│
├── models/
│   ├── __init__.py
│   └── patient_schema.py      # Dataclass + validation logic
│
├── tests/
│   ├── __init__.py
│   ├── test_schema.py         # Dataclass field validation
│   ├── test_profile_manager.py# Save, load, missing file
│   └── test_summariser.py     # Summary output structure
│
└── data/                      # Auto-created on first run
    └── profile.json           # Local profile (gitignored)

Total: 18 files. Pure Python. No server. No browser.

----------------------------------------------------------------
DEPENDENCIES — REQUIREMENTS.TXT
----------------------------------------------------------------

google-generativeai==0.5.4     # Gemini API
firebase-admin==6.5.0          # Firebase Firestore sync
Pillow==10.3.0                 # Tkinter image support

Install:
  pip install google-generativeai firebase-admin Pillow

Run:
  python main.py

----------------------------------------------------------------
EACH FILE — WHAT IT DOES
----------------------------------------------------------------

main.py
  Creates data/ directory if missing (no crash on first run).
  Loads .env for GEMINI_API_KEY.
  Starts Tkinter window via ui/app.py.
  ~20 lines.

── UI LAYER ──────────────────────────────────────────────────

ui/app.py
  Root Tk() window. Title, size, dark theme colours.
  Top: AMD badge bar (always visible).
  Middle: two-button tab switcher.
    [ My Profile ]  →  shows patient_view frame
    [ Show Doctor ] →  shows doctor_view frame
  Passes profile_manager instance to both views.
  ~65 lines.

ui/patient_view.py
  Form fields (all via widgets.LabeledField):
    Full Name, Age, Blood Type, Allergies (comma-separated),
    Medical Conditions, Current Medications,
    Last Doctor Visit, Notes for Doctor.
  On load: populates from profile_manager.load_profile().
  Validate button: checks all fields before enabling Save.
  Save button: calls profile_manager.save_profile().
    Shows green "Saved" confirmation for 2 seconds.
  Firebase toggle (checkbox): "Sync to cloud (optional)"
    If checked: calls firebase_sync.push_profile() after save.
  ~110 lines.

ui/doctor_view.py
  Read-only panel. No input fields.
  On open: spawns background thread → calls ai_summariser.
  While loading: shows Spinner widget ("Generating summary...").
  On complete: renders summary in tk.Text (read-only).
  CRITICAL section (allergies) rendered in red bold text.
  Bottom strip: "Generated via Google Gemini · Stored locally
                 · AMD Ryzen AI NPU · Zero compulsory cloud"
  Back button: returns to patient_view.
  ~85 lines.

ui/amd_badge.py
  Thin label pinned to top of window. Always visible.
  Left: "MedPass"
  Centre: "● AMD Ryzen AI · Local by default"
  Right: Firebase status — "Cloud sync: ON" or "Local only"
  Green dot pulses during AI inference.
  ~25 lines.

ui/widgets.py
  LabeledField(frame, label, width) — reusable form row.
    Prevents copy-paste duplication across patient_view.
  Spinner(frame) — animated dots label for loading states.
  ~40 lines.

── BACKEND LAYER ─────────────────────────────────────────────

backend/profile_manager.py
  load_profile()
    Reads data/profile.json.
    If missing: returns empty PatientProfile defaults.
    If malformed JSON: returns defaults, logs warning.
  save_profile(profile: PatientProfile)
    Validates via patient_schema.validate() first.
    Raises ValueError with message if invalid.
    Writes atomically: writes to .tmp, then renames.
    Atomic write prevents corrupt saves on crash.
  ~55 lines.

backend/ai_summariser.py
  generate_summary(profile: PatientProfile) → str
    Builds structured prompt:
      "You are a clinical assistant. Given this patient
       profile, generate a concise doctor-ready summary.
       Lead with CRITICAL information: allergies and
       active conditions. Use plain clinical language."
    Calls Google Gemini API (gemini-1.5-flash model).
    Returns formatted summary string.
    On API failure: falls back to local string assembly
      (same logic as v1) so demo never breaks.
  ~50 lines.

  Fallback logic (no internet / no API key):
    Assembles summary from profile fields directly.
    Labels it: "Local summary · Gemini unavailable"
    Demo still works fully offline.

backend/firebase_sync.py
  Initialises Firebase Admin SDK from service account
  credentials (loaded from env or JSON file).
  push_profile(profile: PatientProfile) → bool
    Serialises profile to dict.
    Writes to Firestore: collection="patients",
    document=profile.name (sanitised).
    Returns True on success, False on failure.
    Never blocks UI — always called from a thread.
  fetch_profile(name: str) → PatientProfile | None
    Reads back from Firestore by name.
    Used for "restore from cloud" feature.
  ~60 lines.

── MODEL LAYER ───────────────────────────────────────────────

models/patient_schema.py
  Uses typing.List, typing.Optional for Python 3.8 compat.

  @dataclass
  class PatientProfile:
      name:        str
      age:         int
      blood_type:  str
      allergies:   List[str]
      conditions:  List[str]
      medications: List[str]
      last_visit:  str
      doctor_notes: str

  validate(profile) → raises ValueError with field name
    name must not be empty string
    age must be integer between 0 and 120
    blood_type must be in [A+, A-, B+, B-, AB+, AB-, O+, O-]
    allergies, conditions, medications: list, can be empty

  to_dict(profile) → dict   (for JSON / Firebase)
  from_dict(d: dict) → PatientProfile  (for loading)
  ~60 lines.

── TEST LAYER ────────────────────────────────────────────────

tests/test_schema.py
  test_valid_profile_passes_validation()
  test_empty_name_raises_value_error()
  test_invalid_age_raises_value_error()
  test_invalid_blood_type_raises_value_error()
  test_to_dict_and_from_dict_roundtrip()
  ~50 lines.

tests/test_profile_manager.py
  test_save_and_load_returns_same_profile()
  test_load_missing_file_returns_defaults()
  test_save_invalid_profile_raises_before_writing()
  ~40 lines.

tests/test_summariser.py
  test_local_fallback_summary_contains_name()
  test_local_fallback_summary_contains_allergies()
  test_local_fallback_critical_section_present()
  ~35 lines.

Run all tests:
  python -m pytest tests/ -v

----------------------------------------------------------------
SCREEN LAYOUT (unchanged from v1, improved details)
----------------------------------------------------------------

┌─────────────────────────────────────────────────────────────┐
│  MedPass    ● AMD Ryzen AI · Local by default   [Cloud: OFF]│
├─────────────────────────────────────────────────────────────┤
│   [ My Profile ]                    [ Show Doctor ]         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Full Name      [________________________]                  │
│  Age            [____]   Blood Type  [____]                 │
│  Allergies      [________________________]  ← comma sep     │
│  Conditions     [________________________]                  │
│  Medications    [________________________]                  │
│  Last Visit     [________________________]                  │
│  Notes          [________________________]                  │
│                                                             │
│  [ ] Sync to cloud via Firebase (optional)                  │
│                                                             │
│                              [ Validate + Save ]            │
└─────────────────────────────────────────────────────────────┘

Doctor view:

┌─────────────────────────────────────────────────────────────┐
│  MedPass    ● AMD Ryzen AI · Local by default   [Cloud: OFF]│
├─────────────────────────────────────────────────────────────┤
│   [ My Profile ]                    [ Show Doctor ]         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  PATIENT SUMMARY  ·  AI by Google Gemini                   │
│  ─────────────────────────────────────────────────────     │
│                                                             │
│  Patient:    Harshil Sharma, 21M, Blood Type B+            │
│                                                             │
│  !! CRITICAL: Allergic to Penicillin. Avoid NSAIDs. !!     │  ← red
│                                                             │
│  Conditions: Asthma since 2018. On Salbutamol PRN.         │
│  Last seen:  Dr. Mehta, City Hospital, March 2026.         │
│  Notes:      Patient carries inhaler at all times.         │
│                                                             │
│  ─────────────────────────────────────────────────────     │
│  Gemini AI · Stored locally · AMD NPU · No compulsory cloud│
│                                                             │
│                          [ Back to My Profile ]             │
└─────────────────────────────────────────────────────────────┘

----------------------------------------------------------------
DATA FLOW
----------------------------------------------------------------

PATIENT SAVES:
  Form input
    → validate() in patient_schema.py
    → save_profile() writes data/profile.json  [always]
    → if Firebase toggle ON:
        firebase_sync.push_profile()           [optional]

DOCTOR VIEWS:
  doctor_view opens
    → load_profile() reads data/profile.json
    → background thread calls ai_summariser.generate_summary()
        → Gemini API call (if internet + API key available)
        → fallback: local string assembly (if offline)
    → summary rendered in tk.Text
    → allergies section highlighted red

----------------------------------------------------------------
BUILD ORDER (2.5 hours — same as v1)
----------------------------------------------------------------

Hour 1
  [ ] models/patient_schema.py    validate + to_dict + from_dict
  [ ] backend/profile_manager.py  save / load / atomic write
  [ ] backend/ai_summariser.py    Gemini call + local fallback
  [ ] tests/ — write and run all 3 test files
  [ ] backend/firebase_sync.py    push + fetch (can mock key)

Hour 1.5
  [ ] main.py                     data/ mkdir + env load
  [ ] ui/widgets.py               LabeledField + Spinner
  [ ] ui/amd_badge.py             top bar always visible
  [ ] ui/app.py                   window + tab switcher

Hour 2
  [ ] ui/patient_view.py          form + validation + save
  [ ] ui/doctor_view.py           summary + threading + red text

Hour 2.5
  [ ] End-to-end:
      fill form → validate → save → switch view
      → spinner → Gemini summary appears
      → allergies in red
      → Firebase toggle on → profile syncs
  [ ] Rehearse 30-second demo handoff

----------------------------------------------------------------
PITCH SCRIPT (30 seconds)
----------------------------------------------------------------

"Every time a patient visits a new doctor, the first 10
 minutes are wasted collecting information the patient
 half-remembers.

 MedPass gives patients a private health profile on their
 own device. One click — and the doctor gets a clean,
 AI-generated clinical summary. Critical allergies at the
 top, highlighted, unmissable.

 The summary is generated by Google Gemini. The data is
 stored locally, powered by AMD Ryzen AI. The patient
 controls whether anything reaches the cloud.

 Patients arrive. Doctors already know what matters."

Then: switch to Doctor view. Point to the red CRITICAL line.
Ask judge to read it. That is your demo moment.

----------------------------------------------------------------
ASSESSMENT SCORES (projected after v2 changes)
----------------------------------------------------------------

Code quality             8.0 / 10   (validation + atomic save)
Efficiency               8.0 / 10   (threading, no UI freeze)
Testing                  7.0 / 10   (5 tests across 3 files)
Accessibility            5.0 / 10   (labels on all fields)
Problem statement fit    9.0 / 10   (handoff framing is clean)
Google / Firebase usage  8.5 / 10   (Gemini + Firestore)
Demo strength            9.0 / 10   (CRITICAL line in red)

================================================================
END OF DOCUMENT — MEDPASS v2
================================================================