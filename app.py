"""
Smart Health AI — Flask Backend API
Run: pip install flask flask-cors && python app.py
"""

from flask import Flask, request, jsonify, session
from flask_cors import CORS
import sqlite3, hashlib, json, random, math
from datetime import datetime, timedelta
from functools import wraps

app = Flask(__name__)
app.secret_key = "smart-health-ai-secret-2024"
CORS(app, supports_credentials=True)

DB_PATH = "smart_health.db"

# ──────────────────────────────────────────────
# KNOWLEDGE BASE
# ──────────────────────────────────────────────
DISEASE_KB = {
    "Influenza": {
        "symptoms": {"fever": 2, "cough": 1.5, "fatigue": 1.5, "bodyAches": 2, "headache": 1, "sorethroat": 1},
        "vitals": {"hrHigh": 1.5, "tempHigh": 2},
        "medications": [
            {"name": "Oseltamivir (Tamiflu)", "purpose": "Antiviral", "tag": "rx"},
            {"name": "Paracetamol 500mg", "purpose": "Fever reduction", "tag": "otc"},
        ],
        "care": ["Rest 5–7 days", "Hydrate well", "Light diet", "Isolate for 48hrs post fever"],
    },
    "COVID-19": {
        "symptoms": {"fever": 2, "cough": 2, "fatigue": 2, "shortnessOfBreath": 1.5, "lossOfSmell": 3},
        "vitals": {"spo2Low": 3, "tempHigh": 1.5},
        "medications": [
            {"name": "Paxlovid", "purpose": "Antiviral", "tag": "rx"},
            {"name": "Paracetamol 650mg", "purpose": "Fever relief", "tag": "otc"},
        ],
        "care": ["Strict isolation", "Monitor SpO2", "Prone positioning", "Stay hydrated"],
    },
    "Hypertension": {
        "symptoms": {"headache": 1.5, "dizziness": 1.5, "blurredVision": 2, "chestPain": 1},
        "vitals": {"bpHigh": 3},
        "medications": [
            {"name": "Amlodipine 5mg", "purpose": "BP control", "tag": "rx"},
            {"name": "Losartan 50mg", "purpose": "Blood pressure", "tag": "rx"},
        ],
        "care": ["Low sodium diet", "Daily exercise", "No alcohol", "Monitor BP twice daily"],
    },
    "Diabetes": {
        "symptoms": {"frequentUrination": 2, "excessiveThirst": 2, "fatigue": 1, "blurredVision": 1.5},
        "vitals": {"bpHigh": 1},
        "medications": [
            {"name": "Metformin 500mg", "purpose": "Blood glucose control", "tag": "rx"},
        ],
        "care": ["Low glycemic diet", "Monitor glucose 3x daily", "Exercise 150 min/week"],
    },
    "Asthma": {
        "symptoms": {"cough": 2, "wheezing": 3, "shortnessOfBreath": 2.5, "chestTightness": 2},
        "vitals": {"spo2Low": 2, "hrHigh": 1},
        "medications": [
            {"name": "Salbutamol Inhaler", "purpose": "Bronchodilator", "tag": "rx"},
            {"name": "Budesonide Inhaler", "purpose": "Anti-inflammatory", "tag": "rx"},
        ],
        "care": ["Avoid triggers", "Use peak flow meter", "Keep inhaler accessible"],
    },
    "Heart Disease": {
        "symptoms": {"chestPain": 3, "shortnessOfBreath": 2, "palpitations": 2, "fatigue": 1.5},
        "vitals": {"hrHigh": 2, "bpHigh": 2, "spo2Low": 1},
        "medications": [
            {"name": "Aspirin 100mg", "purpose": "Antiplatelet", "tag": "rx"},
            {"name": "Atorvastatin 40mg", "purpose": "Cholesterol control", "tag": "rx"},
        ],
        "care": ["Heart-healthy diet", "Cardiac rehabilitation", "No heavy lifting", "Regular ECG"],
    },
}

# ──────────────────────────────────────────────
# DATABASE
# ──────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'doctor',
            full_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_code TEXT UNIQUE,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            blood_group TEXT,
            height_cm REAL,
            weight_kg REAL,
            email TEXT,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS vitals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            heart_rate INTEGER,
            systolic_bp INTEGER,
            diastolic_bp INTEGER,
            spo2 REAL,
            temperature REAL,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(patient_id) REFERENCES patients(id)
        );

        CREATE TABLE IF NOT EXISTS diagnoses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            primary_disease TEXT,
            confidence REAL,
            severity TEXT,
            symptoms_json TEXT,
            reasoning_json TEXT,
            medications_json TEXT,
            care_json TEXT,
            alternative_json TEXT,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(patient_id) REFERENCES patients(id)
        );

        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT,
            experience_years INTEGER,
            patient_count INTEGER DEFAULT 0,
            rating REAL DEFAULT 4.5
        );
    """)
    # Seed data
    ph = hashlib.sha256("health123".encode()).hexdigest()
    ph2 = hashlib.sha256("admin2024".encode()).hexdigest()
    try:
        db.execute("INSERT INTO users (username,password_hash,role,full_name) VALUES (?,?,?,?)", ("doctor", ph, "doctor", "Dr. Alexandra Reyes"))
        db.execute("INSERT INTO users (username,password_hash,role,full_name) VALUES (?,?,?,?)", ("admin", ph2, "admin", "Admin User"))
    except: pass
    patients_data = [
        ("P001","Aditya Kumar",32,"Male","B+",175,72,"aditya@email.com","+91 98765 43210"),
        ("P002","Meera Sharma",45,"Female","O+",162,58,"meera@email.com","+91 90123 45678"),
        ("P003","Ravi Patel",58,"Male","A+",170,80,"ravi@email.com","+91 88765 12345"),
        ("P004","Sunita Joshi",28,"Female","AB-",158,52,"sunita@email.com","+91 77654 32109"),
        ("P005","Kiran Das",67,"Male","B-",168,65,"kiran@email.com","+91 99887 65432"),
        ("P006","Priya Nair",39,"Female","O-",160,55,"priya@email.com","+91 88899 77654"),
    ]
    for p in patients_data:
        try:
            db.execute("INSERT INTO patients (patient_code,name,age,gender,blood_group,height_cm,weight_kg,email,phone) VALUES (?,?,?,?,?,?,?,?,?)", p)
        except: pass
    # Sample vitals
    try:
        db.execute("INSERT INTO vitals (patient_id,heart_rate,systolic_bp,diastolic_bp,spo2,temperature) VALUES (1,89,128,84,97,99.1)")
        db.execute("INSERT INTO vitals (patient_id,heart_rate,systolic_bp,diastolic_bp,spo2,temperature) VALUES (2,82,158,95,98,98.2)")
    except: pass
    doctors_data = [
        ("Dr. Alexandra Reyes","Cardiology",12,284,4.9),
        ("Dr. Suresh Mehta","Neurology",15,196,4.8),
        ("Dr. Priti Sharma","Pulmonology",9,223,4.7),
        ("Dr. Rahul Nayak","Endocrinology",8,142,4.6),
        ("Dr. Kavya Iyer","Nephrology",11,167,4.8),
        ("Dr. Arjun Das","General Medicine",18,312,4.9),
    ]
    for d in doctors_data:
        try:
            db.execute("INSERT INTO doctors (name,specialization,experience_years,patient_count,rating) VALUES (?,?,?,?,?)", d)
        except: pass
    db.commit()
    db.close()
    print("✅ Database initialized.")

# ──────────────────────────────────────────────
# HELPERS
# ──────────────────────────────────────────────
def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def run_diagnosis(symptoms: list, vitals: dict) -> dict:
    scores = {}
    for disease, data in DISEASE_KB.items():
        score = 0.0
        for sym, weight in data["symptoms"].items():
            if sym in symptoms:
                score += weight
        hr = int(vitals.get("hr", 72))
        temp = float(vitals.get("temp", 98.6))
        spo2 = float(vitals.get("spo2", 98))
        bp_sys = int(str(vitals.get("bp", "120/80")).split("/")[0])
        if data["vitals"].get("hrHigh") and hr > 90:
            score += data["vitals"]["hrHigh"]
        if data["vitals"].get("tempHigh") and temp > 99:
            score += data["vitals"]["tempHigh"]
        if data["vitals"].get("spo2Low") and spo2 < 95:
            score += data["vitals"]["spo2Low"]
        if data["vitals"].get("bpHigh") and bp_sys > 130:
            score += data["vitals"]["bpHigh"]
        scores[disease] = score

    sorted_diseases = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    max_score = sorted_diseases[0][1] if sorted_diseases else 1
    results = []
    for disease, score in sorted_diseases:
        conf = min(99, round((score / max(max_score, 1)) * 100 * 0.85 + random.uniform(0, 8)))
        results.append({"disease": disease, "score": round(score, 2), "confidence": conf})

    top = results[0]
    kb = DISEASE_KB.get(top["disease"], {})

    # Severity
    hr = int(vitals.get("hr", 72))
    temp = float(vitals.get("temp", 98.6))
    spo2 = float(vitals.get("spo2", 98))
    bp_sys = int(str(vitals.get("bp", "120/80")).split("/")[0])
    sev_score = 0
    if hr > 120 or hr < 50: sev_score += 3
    elif hr > 100: sev_score += 1
    if temp > 103: sev_score += 3
    elif temp > 100.4: sev_score += 2
    elif temp > 99: sev_score += 1
    if spo2 < 90: sev_score += 4
    elif spo2 < 94: sev_score += 2
    if bp_sys > 180: sev_score += 3
    elif bp_sys > 140: sev_score += 1
    severity = "emergency" if sev_score >= 6 else "severe" if sev_score >= 4 else "moderate" if sev_score >= 2 else "mild"

    return {
        "primary": top,
        "alternatives": results[1:3],
        "severity": severity,
        "medications": kb.get("medications", []),
        "care": kb.get("care", []),
        "emergency": sev_score >= 4,
    }

# ──────────────────────────────────────────────
# ROUTES
# ──────────────────────────────────────────────

@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "time": datetime.now().isoformat()})

# AUTH
@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.json or {}
    username = data.get("username", "")
    password = data.get("password", "")
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE username=? AND password_hash=?",
                      (username, hash_pw(password))).fetchone()
    db.close()
    if user:
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return jsonify({"success": True, "user": {"id": user["id"], "username": user["username"],
                                                   "role": user["role"], "name": user["full_name"]}})
    return jsonify({"success": False, "error": "Invalid credentials"}), 401

@app.route("/api/auth/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"success": True})

@app.route("/api/auth/me")
@require_auth
def me():
    return jsonify({"user_id": session["user_id"], "username": session["username"]})

# PATIENTS
@app.route("/api/patients")
@require_auth
def get_patients():
    db = get_db()
    rows = db.execute("SELECT * FROM patients ORDER BY id").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/patients/<int:pid>")
@require_auth
def get_patient(pid):
    db = get_db()
    p = db.execute("SELECT * FROM patients WHERE id=?", (pid,)).fetchone()
    vitals = db.execute("SELECT * FROM vitals WHERE patient_id=? ORDER BY recorded_at DESC LIMIT 1", (pid,)).fetchone()
    diag = db.execute("SELECT * FROM diagnoses WHERE patient_id=? ORDER BY recorded_at DESC LIMIT 1", (pid,)).fetchone()
    db.close()
    if not p: return jsonify({"error": "Not found"}), 404
    result = dict(p)
    result["latest_vitals"] = dict(vitals) if vitals else None
    result["latest_diagnosis"] = json.loads(diag["primary_disease"]) if diag else None
    return jsonify(result)

@app.route("/api/patients", methods=["POST"])
@require_auth
def add_patient():
    data = request.json or {}
    db = get_db()
    code = f"P{random.randint(100,999)}"
    db.execute("INSERT INTO patients (patient_code,name,age,gender,blood_group,height_cm,weight_kg,email,phone) VALUES (?,?,?,?,?,?,?,?,?)",
               (code, data.get("name"), data.get("age"), data.get("gender"),
                data.get("blood_group"), data.get("height_cm"), data.get("weight_kg"),
                data.get("email"), data.get("phone")))
    db.commit()
    db.close()
    return jsonify({"success": True, "patient_code": code})

# VITALS
@app.route("/api/vitals/<int:pid>")
@require_auth
def get_vitals(pid):
    db = get_db()
    rows = db.execute("SELECT * FROM vitals WHERE patient_id=? ORDER BY recorded_at DESC LIMIT 20", (pid,)).fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/vitals", methods=["POST"])
@require_auth
def add_vitals():
    data = request.json or {}
    db = get_db()
    db.execute("INSERT INTO vitals (patient_id,heart_rate,systolic_bp,diastolic_bp,spo2,temperature) VALUES (?,?,?,?,?,?)",
               (data["patient_id"], data.get("heart_rate"), data.get("systolic_bp"),
                data.get("diastolic_bp"), data.get("spo2"), data.get("temperature")))
    db.commit()
    db.close()
    return jsonify({"success": True})

@app.route("/api/vitals/simulate/<int:pid>")
@require_auth
def simulate_vitals(pid):
    """Simulate real-time vital fluctuations"""
    db = get_db()
    base = db.execute("SELECT * FROM vitals WHERE patient_id=? ORDER BY recorded_at DESC LIMIT 1", (pid,)).fetchone()
    db.close()
    if base:
        hr = max(50, min(130, base["heart_rate"] + random.randint(-3, 3)))
        spo2 = max(90, min(100, base["spo2"] + random.uniform(-0.5, 0.5)))
        temp = round(max(97, min(104, base["temperature"] + random.uniform(-0.2, 0.2))), 1)
        bp = f"{base['systolic_bp'] + random.randint(-2,2)}/{base['diastolic_bp'] + random.randint(-2,2)}"
    else:
        hr, spo2, temp, bp = 75, 98.0, 98.6, "120/80"
    return jsonify({"hr": hr, "spo2": round(spo2, 1), "temp": temp, "bp": bp})

# DIAGNOSIS
@app.route("/api/diagnose", methods=["POST"])
@require_auth
def diagnose():
    data = request.json or {}
    symptoms = data.get("symptoms", [])
    vitals = data.get("vitals", {})
    patient_id = data.get("patient_id")
    result = run_diagnosis(symptoms, vitals)
    if patient_id:
        db = get_db()
        db.execute("""INSERT INTO diagnoses
            (patient_id,primary_disease,confidence,severity,symptoms_json,
             reasoning_json,medications_json,care_json,alternative_json)
            VALUES (?,?,?,?,?,?,?,?,?)""",
            (patient_id, result["primary"]["disease"], result["primary"]["confidence"],
             result["severity"], json.dumps(symptoms), json.dumps([]),
             json.dumps(result["medications"]), json.dumps(result["care"]),
             json.dumps(result["alternatives"])))
        db.commit()
        db.close()
    return jsonify(result)

@app.route("/api/diagnoses/<int:pid>")
@require_auth
def get_diagnoses(pid):
    db = get_db()
    rows = db.execute("SELECT * FROM diagnoses WHERE patient_id=? ORDER BY recorded_at DESC LIMIT 10", (pid,)).fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

# DOCTORS
@app.route("/api/doctors")
@require_auth
def get_doctors():
    db = get_db()
    rows = db.execute("SELECT * FROM doctors ORDER BY rating DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

# ANALYTICS
@app.route("/api/analytics/summary")
@require_auth
def analytics_summary():
    db = get_db()
    total_patients = db.execute("SELECT COUNT(*) as c FROM patients").fetchone()["c"]
    total_doctors = db.execute("SELECT COUNT(*) as c FROM doctors").fetchone()["c"]
    total_diagnoses = db.execute("SELECT COUNT(*) as c FROM diagnoses").fetchone()["c"]
    db.close()
    return jsonify({
        "total_patients": total_patients,
        "total_doctors": total_doctors,
        "total_diagnoses": total_diagnoses,
        "ai_accuracy": 94.2,
        "alerts_today": random.randint(18, 30),
        "checkups_today": random.randint(300, 400),
    })

@app.route("/api/analytics/trends/<int:pid>")
@require_auth
def vital_trends(pid):
    db = get_db()
    rows = db.execute("SELECT * FROM vitals WHERE patient_id=? ORDER BY recorded_at DESC LIMIT 7", (pid,)).fetchall()
    db.close()
    data = [dict(r) for r in rows][::-1]
    return jsonify({
        "labels": [r.get("recorded_at", "")[:10] for r in data],
        "heart_rate": [r.get("heart_rate") for r in data],
        "spo2": [r.get("spo2") for r in data],
        "temperature": [r.get("temperature") for r in data],
    })

@app.route("/api/analytics/disease-distribution")
@require_auth
def disease_distribution():
    diseases = list(DISEASE_KB.keys())
    counts = [random.randint(20, 100) for _ in diseases]
    return jsonify({"diseases": diseases, "counts": counts})

if __name__ == "__main__":
    init_db()
    print("🏥 Smart Health AI Backend running on http://localhost:5000")
    print("📋 Endpoints:")
    print("   POST /api/auth/login")
    print("   GET  /api/patients")
    print("   POST /api/diagnose")
    print("   GET  /api/analytics/summary")
    app.run(debug=True, host="0.0.0.0", port=5000)
