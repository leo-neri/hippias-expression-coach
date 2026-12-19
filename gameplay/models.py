from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Challenge(models.Model):
    """Desafio que o usuário pode completar."""
    title = models.CharField(max_length=200)
    description = models.TextField()
    difficulty = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Iniciante'),
            ('intermediate', 'Intermediário'),
            ('advanced', 'Avançado')
        ],
        default='beginner'
    )
    target_smile_score = models.FloatField(default=0.7)
    target_engagement_score = models.FloatField(default=0.7)
    target_speech_clarity = models.FloatField(default=0.7)
    duration_seconds = models.IntegerField(default=60)
    points = models.IntegerField(default=100)
    
    def __str__(self):
        return f"{self.title} ({self.difficulty})"

class Achievement(models.Model):
    """Conquista que o usuário pode desbloquear."""
    name = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=50)  # Nome do ícone (FontAwesome)
    requirement_type = models.CharField(
        max_length=20,
        choices=[
            ('session_count', 'Número de Sessões'),
            ('total_score', 'Pontuação Total'),
            ('streak', 'Sequência de Dias'),
            ('challenge', 'Desafio Específico')
        ]
    )
    requirement_value = models.IntegerField()
    points = models.IntegerField(default=50)
    
    def __str__(self):
        return self.name

class UserProgress(models.Model):
    """Progresso do usuário no sistema de gamificação."""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    total_points = models.IntegerField(default=0)
    current_streak = models.IntegerField(default=0)
    last_session_date = models.DateField(null=True, blank=True)
    level = models.IntegerField(default=1)
    completed_challenges = models.ManyToManyField(
        Challenge,
        through='ChallengeCompletion'
    )
    unlocked_achievements = models.ManyToManyField(
        Achievement,
        through='AchievementUnlock'
    )
    
    def __str__(self):
        return f"{self.user.username}'s Progress (Level {self.level})"
    
    def calculate_level(self):
        """Calcula o nível do usuário com base nos pontos."""
        self.level = (self.total_points // 1000) + 1
        self.save()

class ChallengeCompletion(models.Model):
    """Registro de conclusão de desafios."""
    user_progress = models.ForeignKey(UserProgress, on_delete=models.CASCADE)
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE)
    completed_at = models.DateTimeField(auto_now_add=True)
    score = models.FloatField()
    
    class Meta:
        unique_together = ['user_progress', 'challenge']
    
    def __str__(self):
        return f"{self.user_progress.user.username} completed {self.challenge.title}"

class AchievementUnlock(models.Model):
    """Registro de conquistas desbloqueadas."""
    user_progress = models.ForeignKey(UserProgress, on_delete=models.CASCADE)
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    unlocked_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user_progress', 'achievement']
    
    def __str__(self):
        return f"{self.user_progress.user.username} unlocked {self.achievement.name}"
