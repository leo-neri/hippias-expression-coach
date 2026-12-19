from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class ExpressionSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    score = models.FloatField(default=0.0)

    def __str__(self):
        return f"Session for {self.user.username} at {self.started_at}"

class ExpressionMetric(models.Model):
    session = models.ForeignKey(ExpressionSession, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    # Facial metrics
    smile_score = models.FloatField(default=0.0)
    eye_contact_score = models.FloatField(default=0.0)
    engagement_score = models.FloatField(default=0.0)
    
    # Body language metrics
    posture_score = models.FloatField(default=0.0)
    gesture_score = models.FloatField(default=0.0)
    
    # Overall metrics
    confidence_score = models.FloatField(default=0.0)
    
    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Metrics for {self.session.user.username} at {self.timestamp}"
