"""
API Views
=========
Endpoints:
  POST /api/upload-image/      → Upload image + metadata
  POST /api/analyze-face/      → Run AI analysis on uploaded image
  GET  /api/get-recommendations/<image_id>/  → Retrieve recommendations
  GET  /api/history/           → Get analysis history for session
"""

import logging
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from .models import UserSession, UploadedImage, SkinToneData, Recommendation
from .serializers import (
    ImageUploadSerializer, UploadedImageSerializer, HistoryItemSerializer
)
from .ai.skin_tone_analyzer import SkinToneAnalyzer
from .ai.face_shape_detector import FaceShapeDetector
from .ai.recommendation_engine import RecommendationEngine

logger = logging.getLogger(__name__)

skin_analyzer = SkinToneAnalyzer()
face_shape_detector = FaceShapeDetector()
recommendation_engine = RecommendationEngine()


def get_or_create_session(request):
    """Get session from cookie or create a new one."""
    session_id = request.COOKIES.get('stylist_session')
    if session_id:
        try:
            session = UserSession.objects.get(session_id=session_id)
            return session, False
        except UserSession.DoesNotExist:
            pass
    session = UserSession.objects.create(
        user_agent=request.META.get('HTTP_USER_AGENT', '')[:500]
    )
    return session, True


class UploadImageView(APIView):
    """
    POST /api/upload-image/
    Accepts: multipart/form-data with 'image', 'gender', 'occasion', 'weather'
    Returns: image_id + uploaded image metadata
    """
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        session, is_new = get_or_create_session(request)

        image_file = request.FILES.get('image')
        if not image_file:
            return Response(
                {'error': 'No image file provided. Please upload a JPEG or PNG image.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate file type
        allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']
        if image_file.content_type not in allowed_types:
            return Response(
                {'error': f'Unsupported file type "{image_file.content_type}". Please upload JPEG or PNG.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate file size (max 10MB)
        if image_file.size > 10 * 1024 * 1024:
            return Response(
                {'error': 'File too large. Maximum size is 10MB.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        uploaded_image = UploadedImage.objects.create(
            session=session,
            image=image_file,
            original_filename=image_file.name,
            gender=request.data.get('gender', 'unspecified'),
            occasion=request.data.get('occasion', 'casual'),
            weather=request.data.get('weather', 'moderate'),
        )

        serializer = UploadedImageSerializer(uploaded_image, context={'request': request})
        response_data = {
            'success': True,
            'message': 'Image uploaded successfully. Ready for analysis.',
            'image_id': uploaded_image.id,
            'data': serializer.data,
        }

        response = Response(response_data, status=status.HTTP_201_CREATED)
        if is_new:
            response.set_cookie('stylist_session', str(session.session_id),
                                max_age=60 * 60 * 24 * 30, httponly=True, samesite='Lax')
        return response


class AnalyzeFaceView(APIView):
    """
    POST /api/analyze-face/
    Body: { "image_id": <int> }
    Runs full AI pipeline: skin tone + face shape + recommendations
    """
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def post(self, request):
        image_id = request.data.get('image_id')
        if not image_id:
            return Response(
                {'error': 'image_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            uploaded_image = UploadedImage.objects.get(id=image_id)
        except UploadedImage.DoesNotExist:
            return Response(
                {'error': f'Image with id={image_id} not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Delete old analysis if re-running
        SkinToneData.objects.filter(uploaded_image=uploaded_image).delete()
        Recommendation.objects.filter(uploaded_image=uploaded_image).delete()

        image_path = uploaded_image.image.path

        # ── Step 1: Skin Tone Analysis ──────────────────────────────────
        try:
            skin_result = skin_analyzer.analyze(image_path)
        except Exception as e:
            logger.error(f"Skin tone analysis failed: {e}", exc_info=True)
            skin_result = {
                'undertone': 'neutral',
                'depth': 'medium',
                'dominant_color_rgb': [200, 168, 130],
                'dominant_color_hex': '#c8a882',
                'face_detected': False,
                'bbox': [0, 0, 100, 100],
                'analysis_confidence': 60.0,
            }

        skin_tone = SkinToneData.objects.create(
            uploaded_image=uploaded_image,
            undertone=skin_result['undertone'],
            depth=skin_result['depth'],
            dominant_color_hex=skin_result['dominant_color_hex'],
            dominant_color_r=skin_result['dominant_color_rgb'][0],
            dominant_color_g=skin_result['dominant_color_rgb'][1],
            dominant_color_b=skin_result['dominant_color_rgb'][2],
            face_detected=skin_result['face_detected'],
            analysis_confidence=skin_result['analysis_confidence'],
        )

        # ── Step 2: Face Shape Detection ────────────────────────────────
        try:
            face_shape, shape_confidence = face_shape_detector.detect(image_path)
        except Exception as e:
            logger.warning(f"Face shape detection failed: {e}")
            face_shape, shape_confidence = 'unknown', 0.0

        skin_tone.face_shape = face_shape
        skin_tone.save()

        # ── Step 3: Recommendation Engine ───────────────────────────────
        try:
            rec_data = recommendation_engine.generate(
                undertone=skin_result['undertone'],
                depth=skin_result['depth'],
                gender=uploaded_image.gender,
                occasion=uploaded_image.occasion,
                weather=uploaded_image.weather,
                face_shape=face_shape,
                skin_confidence=skin_result['analysis_confidence'],
            )
        except Exception as e:
            logger.error(f"Recommendation engine failed: {e}", exc_info=True)
            return Response(
                {'error': 'Recommendation generation failed. Please try again.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        recommendation = Recommendation.objects.create(
            uploaded_image=uploaded_image,
            skin_tone=skin_tone,
            recommended_colors=rec_data['recommended_colors'],
            avoid_colors=rec_data['avoid_colors'],
            top_wear=rec_data['top_wear'],
            bottom_wear=rec_data['bottom_wear'],
            accessories=rec_data['accessories'],
            full_outfits=rec_data['full_outfits'],
            indian_outfits=rec_data['indian_outfits'],
            seasonal_tips=rec_data['seasonal_tips'],
            styling_tips=rec_data['styling_tips'],
            makeup_suggestions=rec_data.get('makeup_suggestions', {}),
            confidence_score=rec_data['confidence_score'],
            summary=rec_data['summary'],
        )

        uploaded_image.processed = True
        uploaded_image.save()

        serializer = UploadedImageSerializer(uploaded_image, context={'request': request})
        return Response({
            'success': True,
            'message': f"Analysis complete with {rec_data['confidence_score']}% confidence.",
            'image_id': uploaded_image.id,
            'data': serializer.data,
        }, status=status.HTTP_200_OK)


class GetRecommendationsView(APIView):
    """
    GET /api/get-recommendations/<image_id>/
    Returns full analysis result for a given image.
    """

    def get(self, request, image_id):
        try:
            uploaded_image = UploadedImage.objects.get(id=image_id)
        except UploadedImage.DoesNotExist:
            return Response(
                {'error': f'Image {image_id} not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if not uploaded_image.processed:
            return Response(
                {'error': 'Image has not been analyzed yet. Call /api/analyze-face/ first.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = UploadedImageSerializer(uploaded_image, context={'request': request})
        return Response({
            'success': True,
            'image_id': image_id,
            'data': serializer.data,
        })


class HistoryView(APIView):
    """
    GET /api/history/
    Returns the analysis history for the current session.
    """

    def get(self, request):
        session_id = request.COOKIES.get('stylist_session')
        if not session_id:
            return Response({'success': True, 'history': [], 'count': 0})

        try:
            session = UserSession.objects.get(session_id=session_id)
        except UserSession.DoesNotExist:
            return Response({'success': True, 'history': [], 'count': 0})

        images = UploadedImage.objects.filter(
            session=session, processed=True
        ).select_related('skin_tone', 'recommendation').order_by('-uploaded_at')[:20]

        serializer = HistoryItemSerializer(images, many=True, context={'request': request})
        return Response({
            'success': True,
            'count': images.count(),
            'history': serializer.data,
        })


class HealthCheckView(APIView):
    """GET /api/health/ — Health check endpoint."""

    def get(self, request):
        return Response({
            'status': 'healthy',
            'service': 'AI Personal Stylist API',
            'version': '1.0.0',
        })
