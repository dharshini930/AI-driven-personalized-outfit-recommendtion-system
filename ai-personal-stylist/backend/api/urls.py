from django.urls import path
from .views import (
    UploadImageView,
    AnalyzeFaceView,
    GetRecommendationsView,
    HistoryView,
    HealthCheckView,
)

urlpatterns = [
    path('upload-image/', UploadImageView.as_view(), name='upload-image'),
    path('analyze-face/', AnalyzeFaceView.as_view(), name='analyze-face'),
    path('get-recommendations/<int:image_id>/', GetRecommendationsView.as_view(), name='get-recommendations'),
    path('history/', HistoryView.as_view(), name='history'),
    path('health/', HealthCheckView.as_view(), name='health'),
]
