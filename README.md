# 🏥 Smart Health AI — v2.1

A complete healthcare AI assistant with patient monitoring dashboard, live vitals tracking, and an **interactive AI Diagnosis Engine** where users enter their own vitals & symptoms.

---

## 🆕 What's New in v2.1

### ✅ AI Diagnosis Engine (User Input)
A dedicated **"AI Diagnose"** page in the sidebar where users can:
- Enter their own **Heart Rate, Blood Pressure, SpO₂, Temperature, Age**
- Select symptoms from a **35+ symptom chip grid** (tap to select)
- Enter a **free-text chief complaint**
- Click **"Run AI Diagnosis"** and get:
  - **Primary disease** with confidence % (animated arc meter)
  - **Severity level** — Mild / Moderate / Severe / Emergency
  - **Clinical reasoning chain** — explains *why* each factor matters
  - **Top 3 differential diagnoses** with scores
  - **Doctor's prescription** with medications (Rx/OTC tagged)
  - **Recommended specialist**
  - **Personalized care plan**
  - **Follow-up schedule**
  - **Emergency alert** if vitals are critical

---

## 🚀 How to Run

### Option A — Frontend Only (No Backend Required)
Just open `index.html` in any modern browser. Everything runs client-side.

```
open index.html
# or double-click it in your file manager
```

**Login credentials:**
- Username: `doctor` | Password: `health123`
- Username: `admin`  | Password: `admin2024`

---

### Option B — With Flask Backend
For persistent database storage, patient history, and API features:

```bash
# 1. Install Python dependencies
pip install flask flask-cors

# 2. Run the backend
python app.py

# 3. Open index.html in your browser
# The frontend auto-detects and connects to http://localhost:5000
```

---

## 🧠 AI Algorithm Details

The diagnosis engine uses a **weighted symptom-vital correlation algorithm**:

### Symptom Scoring
Each symptom has a weight per disease (1.0–3.5). Matching symptoms add to the disease score.

### Vital Sign Scoring
- Heart Rate > 100 bpm → adds to fever/cardiac/respiratory diseases
- Temperature > 99°F → boosts flu, COVID-19 scores
- SpO₂ < 95% → boosts COVID-19, Asthma scores
- Systolic BP > 140 → boosts Hypertension, Heart Disease

### Age & Duration Adjustment
- Older patients get higher risk weights for Hypertension, Diabetes, Heart Disease, Kidney Disease
- Chronic duration boosts scores for Diabetes, Asthma, Kidney Disease
- Acute onset boosts Influenza, COVID-19

### Severity Classification
Based on vital sign danger thresholds:
- **Mild**: No critical vitals
- **Moderate**: 1–2 abnormal vitals (score 2–3)
- **Severe**: Multiple abnormal vitals (score 4–6)
- **Emergency**: Critical vitals — HR > 130, SpO₂ < 88, Temp > 103.5°F, BP > 180 (score ≥ 7)

### Confidence Score
`confidence = min(97, round((disease_score / max_score) × 88 + base_boost))`

---

## 🎯 Supported Diseases (8 profiles)

| Disease | Key Symptoms | Key Vitals |
|---------|-------------|------------|
| Influenza | Fever, body aches, cough, chills | HR high, Temp high |
| COVID-19 | Loss of smell/taste, SOB, fatigue | SpO₂ low, Temp high |
| Hypertension | Headache, blurred vision, nosebleed | BP very high |
| Diabetes | Frequent urination, thirst, slow healing | BP moderately high |
| Asthma | Wheezing, chest tightness, SOB | SpO₂ low |
| Heart Disease | Chest pain, palpitations, arm pain | HR high, BP high, SpO₂ low |
| Anemia | Fatigue, paleness, cold hands, weakness | HR high |
| Kidney Disease | Swelling, back pain, blood in urine | BP high |

---

## 📁 File Structure

```
SmartHealthAI/
├── index.html       ← Full frontend (self-contained, runs without backend)
├── app.py           ← Flask backend with SQLite database
├── README.md        ← This file
```

---

## ⚠️ Disclaimer

> This system is for **informational and educational purposes only** and is **not a substitute** for professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare provider with any questions regarding a medical condition.
