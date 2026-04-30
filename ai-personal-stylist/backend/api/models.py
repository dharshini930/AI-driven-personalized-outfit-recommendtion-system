from django.db import models
import uuid


class UserSession(models.Model):
    """Represents a user session (no auth required)."""
    session_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    user_agent = models.TextField(blank=True, default='')

    def __str__(self):
        return f"Session {self.session_id}"

    class Meta:
        ordering = ['-created_at']


class UploadedImage(models.Model):
    """Stores uploaded user images."""
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('unspecified', 'Prefer not to say'),
    ]
    OCCASION_CHOICES = [
        ('casual', 'Casual'),
        ('formal', 'Formal'),
        ('wedding', 'Wedding'),
        ('party', 'Party'),
        ('business', 'Business'),
        ('date', 'Date Night'),
    ]
    WEATHER_CHOICES = [
        ('hot', 'Hot'),
        ('cold', 'Cold'),
        ('rainy', 'Rainy'),
        ('moderate', 'Moderate'),
    ]

    session = models.ForeignKey(UserSession, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='uploads/%Y/%m/%d/')
    original_filename = models.CharField(max_length=255)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, default='unspecified')
    occasion = models.CharField(max_length=20, choices=OCCASION_CHOICES, default='casual')
    weather = models.CharField(max_length=20, choices=WEATHER_CHOICES, default='moderate')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False)

    def __str__(self):
        return f"Image {self.id} - {self.original_filename}"

    class Meta:
        ordering = ['-uploaded_at']


class SkinToneData(models.Model):
    """Stores skin tone analysis results."""
    UNDERTONE_CHOICES = [
        ('warm', 'Warm'),
        ('cool', 'Cool'),
        ('neutral', 'Neutral'),
        ('unknown', 'Unknown'),
    ]
    DEPTH_CHOICES = [
        ('light', 'Light'),
        ('medium', 'Medium'),
        ('deep', 'Deep'),
        ('unknown', 'Unknown'),
    ]
    FACE_SHAPE_CHOICES = [
        ('oval', 'Oval'),
        ('round', 'Round'),
        ('square', 'Square'),
        ('heart', 'Heart'),
        ('diamond', 'Diamond'),
        ('oblong', 'Oblong'),
        ('unknown', 'Unknown'),
    ]

    uploaded_image = models.OneToOneField(
        UploadedImage, on_delete=models.CASCADE, related_name='skin_tone'
    )
    undertone = models.CharField(max_length=20, choices=UNDERTONE_CHOICES, default='unknown')
    depth = models.CharField(max_length=20, choices=DEPTH_CHOICES, default='unknown')
    dominant_color_hex = models.CharField(max_length=7, default='#c8a882')
    dominant_color_r = models.IntegerField(default=200)
    dominant_color_g = models.IntegerField(default=168)
    dominant_color_b = models.IntegerField(default=130)
    face_detected = models.BooleanField(default=False)
    face_shape = models.CharField(max_length=20, choices=FACE_SHAPE_CHOICES, default='unknown')
    analysis_confidence = models.FloatField(default=0.0)
    analyzed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"SkinTone({self.undertone}, {self.depth}) for Image {self.uploaded_image.id}"


class Recommendation(models.Model):
    """Stores outfit and color recommendations."""
    uploaded_image = models.OneToOneField(
        UploadedImage, on_delete=models.CASCADE, related_name='recommendation'
    )
    skin_tone = models.ForeignKey(
        SkinToneData, on_delete=models.CASCADE, related_name='recommendations'
    )

    # Color recommendations stored as JSON-like text
    recommended_colors = models.JSONField(default=list)
    avoid_colors = models.JSONField(default=list)

    # Outfit recommendations
    top_wear = models.JSONField(default=list)
    bottom_wear = models.JSONField(default=list)
    accessories = models.JSONField(default=list)
    full_outfits = models.JSONField(default=list)

    # Indian outfit recommendations
    indian_outfits = models.JSONField(default=list)

    # Seasonal recommendations
    seasonal_tips = models.TextField(default='')

    # Styling tips based on face shape
    styling_tips = models.JSONField(default=list)

    # Makeup suggestions (for female users)
    makeup_suggestions = models.JSONField(default=dict)

    # Confidence score
    confidence_score = models.FloatField(default=0.0)

    # Summary
    summary = models.TextField(default='')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Recommendation for Image {self.uploaded_image.id} ({self.confidence_score:.0f}% confidence)"
