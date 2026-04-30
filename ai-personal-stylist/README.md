# ✦ AI Personal Stylist — Face & Skin Tone Based Outfit Recommender

> An AI-powered full-stack web application that analyzes your skin tone from a photo and 
> generates personalized color palettes, outfit recommendations, and styling tips.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- npm or yarn

---

## Backend Setup (Django)

```bash
cd backend

# 1. Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run migrations
python manage.py makemigrations
python manage.py migrate

# 4. (Optional) Create admin user
python manage.py createsuperuser

# 5. Start the server
python manage.py runserver
```

Backend runs at: **http://localhost:8000**  
Admin panel: **http://localhost:8000/admin**

---

## Frontend Setup (React)

```bash
cd frontend

# 1. Install dependencies
npm install

# 2. Start development server
npm start
```

Frontend runs at: **http://localhost:3000**

---

## 🏗 Project Structure

```
ai-personal-stylist/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── db.sqlite3                  (auto-created)
│   ├── media/                      (uploaded images)
│   ├── stylist_project/
│   │   ├── settings.py
│   │   └── urls.py
│   └── api/
│       ├── models.py               (DB models)
│       ├── views.py                (API endpoints)
│       ├── serializers.py
│       ├── urls.py
│       └── ai/
│           ├── skin_tone_analyzer.py     ← K-Means + MediaPipe
│           ├── face_shape_detector.py    ← Landmark-based detection
│           └── recommendation_engine.py  ← Color theory engine
└── frontend/
    ├── package.json
    └── src/
        ├── App.js
        ├── services/api.js
        └── components/
            ├── HomePage.jsx
            ├── ResultsPage.jsx
            ├── HistoryPage.jsx
            └── Navbar.jsx
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload-image/` | Upload photo + preferences |
| POST | `/api/analyze-face/` | Run AI analysis |
| GET | `/api/get-recommendations/<id>/` | Fetch results |
| GET | `/api/history/` | View past analyses |
| GET | `/api/health/` | Health check |

### Example — Upload & Analyze

```bash
# 1. Upload image
curl -X POST http://localhost:8000/api/upload-image/ \
  -F "image=@photo.jpg" \
  -F "gender=female" \
  -F "occasion=formal" \
  -F "weather=moderate"
# → { "image_id": 1, ... }

# 2. Analyze
curl -X POST http://localhost:8000/api/analyze-face/ \
  -H "Content-Type: application/json" \
  -d '{"image_id": 1}'
```

---

## 🧠 AI Algorithm Details

### 1. Face Detection
- **Primary**: MediaPipe Face Detection (model_selection=1, confidence≥0.5)
- **Fallback 1**: OpenCV Haar Cascade (`haarcascade_frontalface_default.xml`)
- **Fallback 2**: Center-crop (25–75% of image dimensions)
- **Preprocessing**: CLAHE contrast enhancement for varied lighting

### 2. Skin Pixel Extraction
- Convert to HSV color space
- Multi-range HSV masking to capture diverse skin tones:
  - Range 1: H[0–20], S[20–255], V[70–255]
  - Range 2: H[0–25], S[10–200], V[60–255]  
  - Range 3: H[170–180], S[20–255], V[70–255]
- Morphological cleanup (OPEN + DILATE)

### 3. Dominant Color (K-Means Clustering)
- n_clusters = 5
- Subsample to 2000 pixels for performance
- Select cluster with highest population count

### 4. Undertone Classification
- Convert dominant BGR → CIE LAB color space
- Shift a* and b* axes to center (subtract 128)
- Warmth score = 0.6 × b_shifted + 0.4 × a_shifted
  - warmth_score > 8  → **Warm** (yellow/peach bias)
  - warmth_score < -4 → **Cool** (blue/pink bias)
  - Otherwise         → **Neutral**

### 5. Skin Depth
- Based on LAB Lightness (L channel):
  - L > 65% → Light
  - L 42–65% → Medium
  - L < 42% → Deep

### 6. Face Shape Detection
- MediaPipe FaceMesh (468 landmarks)
- Key measurements:
  - face_height / face_width ratio
  - forehead_width / jaw_width ratio
  - cheek_width / forehead_width ratio
- Rule-based classification: Oval, Round, Square, Heart, Diamond, Oblong

### 7. Recommendation Engine
- Color palette database (8 colors × undertone × depth)
- Outfit database (top/bottom/accessories × undertone × gender × occasion)
- Weather modifiers (fabric + layering advice)
- Confidence score = skin_confidence × 0.5 + undertone_bonus + depth_bonus + occasion_bonus

---

## 🗄 Database Schema

```sql
UserSession     (session_id UUID, created_at, user_agent)
UploadedImage   (session FK, image, gender, occasion, weather, processed)
SkinToneData    (uploaded_image OneToOne, undertone, depth, hex, rgb, face_detected, face_shape, confidence)
Recommendation  (uploaded_image OneToOne, recommended_colors JSON, avoid_colors JSON,
                 top_wear JSON, bottom_wear JSON, accessories JSON, full_outfits JSON,
                 indian_outfits JSON, seasonal_tips, styling_tips JSON, confidence_score, summary)
```

---

## ⚠ Limitations

1. **Lighting sensitivity**: Extreme over/under-exposure can shift color analysis
2. **Single face**: Only the first detected face is analyzed
3. **No GPU required**: CPU-only, may be 5–15s per analysis
4. **Skin tone range**: HSV masking optimized for a broad range but may miss very unusual lighting
5. **Face shape accuracy**: Rule-based heuristics; deep-learning models would improve precision
6. **No user auth**: Session-cookie based; clearing cookies loses history

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.9, Django 4.2, Django REST Framework |
| AI/ML | OpenCV 4.8, MediaPipe 0.10, Scikit-learn 1.3 |
| Frontend | React 18, React Router v6, Axios, Framer Motion |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Styling | Pure CSS with CSS variables |

---

## 📦 Production Deployment

```bash
# Backend
DEBUG=False SECRET_KEY=<your-key> python manage.py collectstatic
gunicorn stylist_project.wsgi:application --bind 0.0.0.0:8000

# Frontend
REACT_APP_API_URL=https://your-api.com/api npm run build
# Serve build/ with nginx or any static host
```

---

## 🎨 Features Summary

- ✅ Face detection (MediaPipe + OpenCV fallback)
- ✅ Skin tone analysis (K-Means + LAB color space)
- ✅ Undertone classification (Warm / Cool / Neutral)
- ✅ Skin depth detection (Light / Medium / Deep)
- ✅ Face shape detection (6 shapes)
- ✅ Personalized color palette (8 best + 4 avoid)
- ✅ Outfit combinations (top + bottom + accessory)
- ✅ Occasion & weather aware recommendations
- ✅ Indian outfit suggestions (Saree, Kurta, Sherwani)
- ✅ AI confidence score (72–97%)
- ✅ Seasonal styling tips
- ✅ Face shape styling advice
- ✅ Session-based history
- ✅ REST API with DRF
- ✅ Drag-and-drop image upload
- ✅ Dark luxury UI with animations
