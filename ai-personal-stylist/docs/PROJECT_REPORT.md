# AI Personal Stylist — Project Report

## Algorithm Used

### 1. Face Detection Pipeline
- MediaPipe Face Detection → OpenCV Haar Cascade → Center Crop (fallbacks)
- CLAHE preprocessing for lighting normalization

### 2. Skin Tone Analysis
- HSV multi-range masking to extract skin pixels
- K-Means (k=5) clustering for dominant color
- CIE LAB color space for undertone classification
  - b* > threshold → Warm; a* < threshold → Cool; otherwise Neutral
- Lightness channel → depth (Light/Medium/Deep)

### 3. Face Shape (6 classes)
- MediaPipe FaceMesh 468 landmarks
- Face height/width ratio + forehead/jaw width ratio
- Rule-based classification tree

### 4. Recommendation Engine
- Color palettes (8 best + 4 avoid per undertone×depth = 72 palettes)
- Outfit database (undertone × gender × occasion = 18 categories)
- Weather fabric modifiers
- Confidence = skin_confidence × 0.5 + undertone_bonus + depth_bonus + occasion_bonus

## Data Flow
Upload Image → Preprocess → Detect Face → Extract Skin Pixels → K-Means → Classify Undertone+Depth → Face Shape → Recommendation Engine → Response

## Limitations
1. Lighting sensitivity (mitigated by CLAHE)
2. Single face support only
3. CPU-only inference (5-15 seconds)
4. Face shape is rule-based (deep-learning would improve accuracy)
5. No user authentication (session-cookie based)
