from django.contrib import admin
from .models import UserSession, UploadedImage, SkinToneData, Recommendation


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ['session_id', 'created_at']
    readonly_fields = ['session_id', 'created_at']


@admin.register(UploadedImage)
class UploadedImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'original_filename', 'gender', 'occasion', 'weather', 'processed', 'uploaded_at']
    list_filter = ['gender', 'occasion', 'weather', 'processed']
    readonly_fields = ['uploaded_at']


@admin.register(SkinToneData)
class SkinToneDataAdmin(admin.ModelAdmin):
    list_display = ['id', 'uploaded_image', 'undertone', 'depth', 'dominant_color_hex', 'face_detected', 'analysis_confidence']
    list_filter = ['undertone', 'depth', 'face_detected']


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ['id', 'uploaded_image', 'confidence_score', 'created_at']
    readonly_fields = ['created_at']
