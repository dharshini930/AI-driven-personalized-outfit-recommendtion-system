"""
Face Shape Detector Module
===========================
Uses MediaPipe Face Mesh landmarks to measure facial proportions
and classify face shape as Oval, Round, Square, Heart, Diamond, or Oblong.

Algorithm:
- Extract key landmark coordinates (forehead, cheekbones, jaw, chin)
- Calculate width-to-height ratios and jawline angles
- Apply rule-based classification
"""

import cv2
import numpy as np
import logging

logger = logging.getLogger(__name__)

# MediaPipe FaceMesh landmark indices for key measurements
# Ref: https://github.com/google/mediapipe/blob/master/mediapipe/modules/face_geometry/data/canonical_face_model_uv_visualization.png

FOREHEAD_TOP   = [10]
FOREHEAD_LEFT  = [103, 67, 109]
FOREHEAD_RIGHT = [332, 297, 338]

CHEEK_LEFT     = [234, 93]
CHEEK_RIGHT    = [454, 323]

JAW_LEFT       = [172, 136, 150]
JAW_RIGHT      = [397, 365, 379]

CHIN           = [152]
NOSE_TIP       = [1]


class FaceShapeDetector:
    """Detect face shape from facial landmarks."""

    def __init__(self):
        try:
            import mediapipe as mp
            self.mp_face_mesh = mp.solutions.face_mesh
            self.available = True
        except ImportError:
            self.available = False
            logger.warning("MediaPipe unavailable; face shape detection disabled")

    def _landmark_to_point(self, landmark, w, h):
        return np.array([landmark.x * w, landmark.y * h])

    def _mean_point(self, landmarks, indices, w, h):
        pts = [self._landmark_to_point(landmarks[i], w, h) for i in indices]
        return np.mean(pts, axis=0)

    def detect(self, image_path):
        """
        Detect face shape from image.
        Returns shape string and confidence float.
        """
        if not self.available:
            return 'unknown', 0.0

        image = cv2.imread(str(image_path))
        if image is None:
            return 'unknown', 0.0

        max_dim = 640
        h, w = image.shape[:2]
        if max(h, w) > max_dim:
            scale = max_dim / max(h, w)
            image = cv2.resize(image, (int(w * scale), int(h * scale)))
            h, w = image.shape[:2]

        import mediapipe as mp
        with self.mp_face_mesh.FaceMesh(
            static_image_mode=True,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5
        ) as mesh:
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = mesh.process(rgb)

            if not results.multi_face_landmarks:
                return 'unknown', 0.0

            lm = results.multi_face_landmarks[0].landmark

            # Calculate key measurements
            forehead_top   = self._mean_point(lm, FOREHEAD_TOP, w, h)
            forehead_left  = self._mean_point(lm, FOREHEAD_LEFT, w, h)
            forehead_right = self._mean_point(lm, FOREHEAD_RIGHT, w, h)
            cheek_left     = self._mean_point(lm, CHEEK_LEFT, w, h)
            cheek_right    = self._mean_point(lm, CHEEK_RIGHT, w, h)
            jaw_left       = self._mean_point(lm, JAW_LEFT, w, h)
            jaw_right      = self._mean_point(lm, JAW_RIGHT, w, h)
            chin           = self._mean_point(lm, CHIN, w, h)
            nose           = self._mean_point(lm, NOSE_TIP, w, h)

            face_height    = np.linalg.norm(chin - forehead_top)
            face_width     = np.linalg.norm(cheek_right - cheek_left)
            forehead_width = np.linalg.norm(forehead_right - forehead_left)
            jaw_width      = np.linalg.norm(jaw_right - jaw_left)

            if face_width == 0:
                return 'unknown', 0.0

            # Normalized ratios
            height_width_ratio  = face_height / face_width
            forehead_jaw_ratio  = forehead_width / jaw_width if jaw_width > 0 else 1.0
            cheek_forehead_ratio = face_width / forehead_width if forehead_width > 0 else 1.0

            shape, confidence = self._classify(
                height_width_ratio, forehead_jaw_ratio, cheek_forehead_ratio
            )
            return shape, confidence

    def _classify(self, hw_ratio, fw_jw_ratio, ck_fh_ratio):
        """Rule-based face shape classification."""
        # hw_ratio: tall face > 1.5, round face ~1.0-1.2
        # fw_jw_ratio: wider forehead than jaw → heart / diamond
        # ck_fh_ratio: wide cheeks vs forehead

        if hw_ratio >= 1.55:
            return 'oblong', 0.78

        if hw_ratio <= 1.05 and abs(fw_jw_ratio - 1.0) < 0.15:
            return 'round', 0.82

        if abs(fw_jw_ratio - 1.0) < 0.1 and 1.1 < hw_ratio <= 1.45:
            return 'square', 0.80

        if fw_jw_ratio > 1.25:
            if hw_ratio > 1.3:
                return 'heart', 0.77
            return 'diamond', 0.74

        if 1.15 < hw_ratio <= 1.55 and 0.9 <= fw_jw_ratio <= 1.15:
            return 'oval', 0.85

        return 'oval', 0.60  # default most common shape
