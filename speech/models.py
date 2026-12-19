from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

# Create your models here.

class SpeechSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    score = models.FloatField(default=0.0)
    
    def __str__(self):
        return f"Speech Session for {self.user.username} at {self.started_at}"

class SpeechMetric(models.Model):
    session = models.ForeignKey(SpeechSession, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    # Voice metrics
    volume_score = models.FloatField(default=0.0)
    pace_score = models.FloatField(default=0.0)
    clarity_score = models.FloatField(default=0.0)
    pitch_variation_score = models.FloatField(default=0.0)
    
    # Speech content
    fluency_score = models.FloatField(default=0.0)
    pronunciation_score = models.FloatField(default=0.0)
    
    # Transcribed text (if needed)
    transcription = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Speech Metrics for {self.session.user.username} at {self.timestamp}"
