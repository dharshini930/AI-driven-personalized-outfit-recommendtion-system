from rest_framework import serializers
from .models import UserSession, UploadedImage, SkinToneData, Recommendation


class SkinToneDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkinToneData
        fields = [
            'undertone', 'depth', 'dominant_color_hex',
            'dominant_color_r', 'dominant_color_g', 'dominant_color_b',
            'face_detected', 'face_shape', 'analysis_confidence', 'analyzed_at',
        ]


class RecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recommendation
        fields = [
            'recommended_colors', 'avoid_colors',
            'top_wear', 'bottom_wear', 'accessories',
            'full_outfits', 'indian_outfits',
            'seasonal_tips', 'styling_tips',
            'makeup_suggestions',
            'confidence_score', 'summary', 'created_at',
        ]


class UploadedImageSerializer(serializers.ModelSerializer):
    skin_tone = SkinToneDataSerializer(read_only=True)
    recommendation = RecommendationSerializer(read_only=True)
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = UploadedImage
        fields = [
            'id', 'image_url', 'original_filename',
            'gender', 'occasion', 'weather',
            'uploaded_at', 'processed',
            'skin_tone', 'recommendation',
        ]

    def get_image_url(self, obj):
        request = self.context.get('request')
        if request and obj.image:
            return request.build_absolute_uri(obj.image.url)
        return None


class ImageUploadSerializer(serializers.ModelSerializer):
    """Used for the upload endpoint."""
    class Meta:
        model = UploadedImage
        fields = ['image', 'gender', 'occasion', 'weather']


class HistoryItemSerializer(serializers.ModelSerializer):
    """Compact serializer for history list."""
    skin_tone = SkinToneDataSerializer(read_only=True)
    confidence_score = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = UploadedImage
        fields = [
            'id', 'image_url', 'original_filename',
            'gender', 'occasion', 'weather',
            'uploaded_at', 'processed', 'skin_tone',
            'confidence_score',
        ]

    def get_confidence_score(self, obj):
        try:
            return obj.recommendation.confidence_score
        except Exception:
            return None

    def get_image_url(self, obj):
        request = self.context.get('request')
        if request and obj.image:
            return request.build_absolute_uri(obj.image.url)
        return None
