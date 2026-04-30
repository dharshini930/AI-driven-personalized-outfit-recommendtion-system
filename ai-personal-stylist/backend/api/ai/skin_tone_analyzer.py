"""
Skin Tone Analyzer Module
=========================
Uses OpenCV, MediaPipe, and K-Means clustering to:
1. Detect face region
2. Extract skin pixels using HSV masking
3. Find dominant skin color via clustering
4. Classify undertone as Warm / Cool / Neutral
5. Determine skin depth (Light / Medium / Deep)
"""

import cv2
import numpy as np
import logging
from sklearn.cluster import KMeans

logger = logging.getLogger(__name__)


class SkinToneAnalyzer:
    """Full skin tone analysis pipeline."""

    # Skin color range in HSV (multiple ranges to handle different lighting)
    SKIN_RANGES_HSV = [
        (np.array([0, 20, 70], dtype=np.uint8),   np.array([20, 255, 255], dtype=np.uint8)),
        (np.array([0, 10, 60], dtype=np.uint8),   np.array([25, 200, 255], dtype=np.uint8)),
        (np.array([170, 20, 70], dtype=np.uint8), np.array([180, 255, 255], dtype=np.uint8)),
    ]

    def __init__(self):
        try:
            import mediapipe as mp
            self.mp_face_mesh = mp.solutions.face_mesh
            self.mp_face_detection = mp.solutions.face_detection
            self.use_mediapipe = True
            logger.info("MediaPipe loaded successfully")
        except ImportError:
            self.use_mediapipe = False
            logger.warning("MediaPipe not available, using OpenCV fallback")

    # ------------------------------------------------------------------ #
    #  Face Detection                                                      #
    # ------------------------------------------------------------------ #

    def detect_face_mediapipe(self, image):
        """Detect face bounding box using MediaPipe Face Detection."""
        with self.mp_face_detection.FaceDetection(
            model_selection=1, min_detection_confidence=0.5
        ) as detector:
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = detector.process(rgb)
            if not results.detections:
                return None

            det = results.detections[0]
            bboxC = det.location_data.relative_bounding_box
            h, w = image.shape[:2]
            x = max(0, int(bboxC.xmin * w))
            y = max(0, int(bboxC.ymin * h))
            bw = min(w - x, int(bboxC.width * w))
            bh = min(h - y, int(bboxC.height * h))
            return (x, y, x + bw, y + bh)

    def detect_face_opencv(self, image):
        """Fallback face detection using OpenCV Haar Cascades."""
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        cascade = cv2.CascadeClassifier(cascade_path)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(60, 60))
        if len(faces) == 0:
            return None
        x, y, w, h = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)[0]
        return (x, y, x + w, y + h)

    def get_face_region(self, image):
        """Get face region bounding box, with fallback to center crop."""
        bbox = None
        face_detected = False

        if self.use_mediapipe:
            try:
                bbox = self.detect_face_mediapipe(image)
            except Exception as e:
                logger.warning(f"MediaPipe detection failed: {e}")

        if bbox is None:
            try:
                bbox = self.detect_face_opencv(image)
            except Exception as e:
                logger.warning(f"OpenCV detection failed: {e}")

        if bbox is not None:
            face_detected = True
        else:
            # Fallback: use center 50% of the image as face region
            h, w = image.shape[:2]
            margin_x = w // 4
            margin_y = h // 4
            bbox = (margin_x, margin_y, w - margin_x, h - margin_y)
            logger.info("No face detected; using center crop")

        x1, y1, x2, y2 = bbox
        face_region = image[y1:y2, x1:x2]
        return face_region, bbox, face_detected

    # ------------------------------------------------------------------ #
    #  Skin Pixel Extraction                                               #
    # ------------------------------------------------------------------ #

    def extract_skin_pixels(self, face_region):
        """Extract skin-colored pixels using multi-range HSV masking."""
        hsv = cv2.cvtColor(face_region, cv2.COLOR_BGR2HSV)
        combined_mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
        for lo, hi in self.SKIN_RANGES_HSV:
            mask = cv2.inRange(hsv, lo, hi)
            combined_mask = cv2.bitwise_or(combined_mask, mask)

        # Morphological cleanup
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_OPEN, kernel)
        combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_DILATE, kernel)

        skin_pixels = face_region[combined_mask > 0]
        return skin_pixels

    # ------------------------------------------------------------------ #
    #  Dominant Color via K-Means                                          #
    # ------------------------------------------------------------------ #

    def get_dominant_color(self, pixels, n_clusters=5):
        """Use K-Means to find the most prevalent skin color."""
        if len(pixels) < n_clusters * 5:
            return pixels.mean(axis=0).astype(int) if len(pixels) > 0 else np.array([180, 140, 100])

        # Subsample for performance
        if len(pixels) > 2000:
            idx = np.random.choice(len(pixels), 2000, replace=False)
            pixels = pixels[idx]

        pixels_float = pixels.astype(np.float32)
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10, max_iter=300)
        kmeans.fit(pixels_float)

        # Weight clusters by size
        counts = np.bincount(kmeans.labels_)
        dominant_idx = counts.argmax()
        dominant_color = kmeans.cluster_centers_[dominant_idx]
        return dominant_color.astype(int)

    # ------------------------------------------------------------------ #
    #  Skin Tone Classification                                            #
    # ------------------------------------------------------------------ #

    def classify_skin_tone(self, bgr_color):
        """
        Classify skin undertone (Warm/Cool/Neutral) and depth (Light/Medium/Deep)
        using LAB color space analysis.
        """
        bgr_pixel = np.uint8([[bgr_color]])
        lab = cv2.cvtColor(bgr_pixel, cv2.COLOR_BGR2LAB)[0][0]
        L, a, b_val = int(lab[0]), int(lab[1]), int(lab[2])

        # LAB: a-axis: green(-) to red(+); b-axis: blue(-) to yellow(+)
        a_shifted = a - 128  # centered: negative=green, positive=red
        b_shifted = b_val - 128  # centered: negative=blue, positive=yellow

        # Undertone logic
        # Warm: higher b (yellow/peach), lower a-b differential
        # Cool: lower b (blue/pink), higher a (pink/red)
        # Neutral: balanced

        warmth_score = b_shifted * 0.6 + a_shifted * 0.4

        if warmth_score > 8:
            undertone = 'warm'
        elif warmth_score < -4:
            undertone = 'cool'
        else:
            undertone = 'neutral'

        # Depth based on LAB Lightness (L: 0=black, 100=white in OpenCV 0-255)
        lightness = L / 255.0 * 100
        if lightness > 65:
            depth = 'light'
        elif lightness > 42:
            depth = 'medium'
        else:
            depth = 'deep'

        # Confidence: how far from boundaries
        if undertone == 'warm':
            confidence = min(abs(warmth_score) / 20.0, 1.0)
        elif undertone == 'cool':
            confidence = min(abs(warmth_score) / 15.0, 1.0)
        else:
            confidence = max(0.5, 1.0 - abs(warmth_score) / 10.0)

        return undertone, depth, float(confidence)

    # ------------------------------------------------------------------ #
    #  Public API                                                          #
    # ------------------------------------------------------------------ #

    def analyze(self, image_path):
        """
        Full analysis pipeline.
        Returns dict with undertone, depth, colors, bbox, confidence.
        """
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"Could not load image: {image_path}")

        # Resize for consistency
        max_dim = 800
        h, w = image.shape[:2]
        if max(h, w) > max_dim:
            scale = max_dim / max(h, w)
            image = cv2.resize(image, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

        # Enhance contrast for difficult lighting
        lab_img = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l_chan, a_chan, b_chan = cv2.split(lab_img)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l_chan = clahe.apply(l_chan)
        image = cv2.cvtColor(cv2.merge([l_chan, a_chan, b_chan]), cv2.COLOR_LAB2BGR)

        face_region, bbox, face_detected = self.get_face_region(image)

        skin_pixels = self.extract_skin_pixels(face_region)
        if len(skin_pixels) < 20:
            # Fallback: use all face pixels
            skin_pixels = face_region.reshape(-1, 3)

        dominant_bgr = self.get_dominant_color(skin_pixels)
        undertone, depth, analysis_confidence = self.classify_skin_tone(dominant_bgr)

        # Prepare RGB output
        r = int(dominant_bgr[2])
        g = int(dominant_bgr[1])
        b = int(dominant_bgr[0])
        hex_color = f'#{r:02x}{g:02x}{b:02x}'

        return {
            'undertone': undertone,
            'depth': depth,
            'dominant_color_rgb': [r, g, b],
            'dominant_color_hex': hex_color,
            'face_detected': face_detected,
            'bbox': list(bbox),
            'analysis_confidence': round(analysis_confidence * 100, 1),
        }
