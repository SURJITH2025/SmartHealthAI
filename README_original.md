# 🏥 Smart Health AI — Complete Setup Guide

## Overview
A full-stack healthcare AI dashboard with patient monitoring, AI-powered diagnosis, and clinical management tools.

---

## 🚀 Quick Start (Frontend Only — No Setup Required)

Just open `index.html` in any browser. Everything runs client-side!

**Login:** username `doctor` / password `health123`

---

## 🔧 Full Stack Setup (Frontend + Backend)

### Prerequisites
- Python 3.8+
- pip

### 1. Install Python dependencies
```bash
pip install flask flask-cors
```

### 2. Run the backend
```bash
cd smart-health-ai
python app.py
```
Backend starts at: **http://localhost:5000**
Database `smart_health.db` is auto-created with sample data.

### 3. Open the frontend
Open `index.html` in your browser (or serve via any static server).

To serve with Python:
```bash
python -m http.server 8080
# Open http://localhost:8080
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/logout` | Logout |
| GET  | `/api/patients` | List all patients |
| GET  | `/api/patients/:id` | Get patient details |
| POST | `/api/patients` | Add new patient |
| GET  | `/api/vitals/:pid` | Get vitals history |
| POST | `/api/vitals` | Record vitals |
| GET  | `/api/vitals/simulate/:pid` | Simulate real-time vitals |
| POST | `/api/diagnose` | Run AI diagnosis |
| GET  | `/api/diagnoses/:pid` | Get diagnosis history |
| GET  | `/api/doctors` | List all doctors |
| GET  | `/api/analytics/summary` | Dashboard stats |
| GET  | `/api/analytics/trends/:pid` | Vital trends |
| GET  | `/api/analytics/disease-distribution` | Disease stats |

### Example: Run AI Diagnosis
```bash
curl -X POST http://localhost:5000/api/diagnose \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{
    "symptoms": ["fever", "cough", "fatigue", "bodyAches"],
    "vitals": {"hr": 89, "bp": "128/84", "spo2": 97, "temp": 99.1},
    "patient_id": 1
  }'
```

Response:
```json
{
  "primary": {"disease": "Influenza", "confidence": 74},
  "severity": "moderate",
  "alternatives": [
    {"disease": "COVID-19", "confidence": 52},
    {"disease": "Common Cold", "confidence": 31}
  ],
  "medications": [...],
  "care": [...],
  "emergency": false
}
```

---

## 🧠 AI Diagnosis Logic

### How it works:
1. **Symptom Scoring** — Each symptom has a weight per disease (1.0–3.0)
2. **Vitals Scoring** — Abnormal vitals add extra weight to matching diseases
3. **Confidence Calculation** — Score normalized to 0–99% with slight randomization
4. **Severity Detection** — Rule-based on HR, temp, SpO2, and BP thresholds
5. **Top 3 Diseases** — Sorted by score, top alternative diagnoses shown

### Severity Rules:
| Condition | Score Added |
|-----------|------------|
| HR > 120 or < 50 | +3 |
| HR > 100 | +1 |
| Temp > 103°F | +3 |
| Temp > 100.4°F | +2 |
| SpO2 < 90% | +4 |
| SpO2 < 94% | +2 |
| BP > 180 mmHg | +3 |

**Total Score:** 0–1 = Mild, 2–3 = Moderate, 4–5 = Severe, 6+ = Emergency

---

## 🎨 Features

### Dashboard
- Live vitals monitoring (HR, BP, SpO2, Temperature)
- Real-time ECG waveform animation
- 7-day health trend charts
- AI diagnosis panel with confidence scoring
- Medication suggestions (OTC vs Prescription)
- Emergency alert detection

### Patient Management
- Full patient directory with search
- Vitals history tracking
- AI diagnosis records per patient

### Doctor Management
- Staff directory with ratings and specializations
- Appointment booking

### Analytics
- Population health trends
- Disease distribution charts
- Age group breakdown
- Daily AI checkup stats

---

## 📁 File Structure

```
smart-health-ai/
├── index.html       ← Complete frontend (React-style SPA)
├── app.py           ← Flask backend API
├── SCHEMA.md        ← Database schema documentation
├── README.md        ← This file
└── smart_health.db  ← SQLite database (auto-created)
```

---

## ⚠️ Disclaimer

> **This system is for informational and educational purposes only and is NOT a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of a qualified and licensed healthcare provider with any questions you may have regarding a medical condition.**

---

## 🔮 Future Enhancements

- [ ] JWT authentication (replace sessions)
- [ ] WebSocket for true real-time vitals
- [ ] Integration with wearable device APIs
- [ ] ML-based diagnosis (scikit-learn / TensorFlow)
- [ ] PDF report export
- [ ] Telemedicine video consultation
- [ ] MySQL/PostgreSQL migration
- [ ] Mobile app (React Native)
