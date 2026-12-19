from datetime import date
from typing import List, Dict, Any
from django.db.models import F
from .models import (
    Challenge,
    Achievement,
    UserProgress,
    ChallengeCompletion,
    AchievementUnlock
)

class GameplayManager:
    """Gerenciador do sistema de gamificação."""
    
    def __init__(self, user_progress: UserProgress):
        self.user_progress = user_progress
    
    def update_streak(self) -> None:
        """Atualiza a sequência de dias do usuário."""
        today = date.today()
        
        if not self.user_progress.last_session_date:
            self.user_progress.current_streak = 1
        elif (today - self.user_progress.last_session_date).days == 1:
            self.user_progress.current_streak += 1
        elif (today - self.user_progress.last_session_date).days > 1:
            self.user_progress.current_streak = 1
        
        self.user_progress.last_session_date = today
        self.user_progress.save()
    
    def add_points(self, points: int) -> None:
        """Adiciona pontos ao usuário e recalcula seu nível."""
        self.user_progress.total_points += points
        self.user_progress.calculate_level()
    
    def check_challenge_completion(
        self,
        challenge: Challenge,
        metrics: Dict[str, float]
    ) -> bool:
        """
        Verifica se o usuário completou um desafio com base nas métricas.
        Retorna True se o desafio foi completado.
        """
        # Verificar se as métricas atingem os alvos do desafio
        if (
            metrics.get('smile_score', 0) >= challenge.target_smile_score and
            metrics.get('engagement_score', 0) >= challenge.target_engagement_score and
            metrics.get('clarity_score', 0) >= challenge.target_speech_clarity
        ):
            # Calcular pontuação média
            score = (
                metrics.get('smile_score', 0) +
                metrics.get('engagement_score', 0) +
                metrics.get('clarity_score', 0)
            ) / 3
            
            # Registrar conclusão do desafio
            ChallengeCompletion.objects.create(
                user_progress=self.user_progress,
                challenge=challenge,
                score=score
            )
            
            # Adicionar pontos
            self.add_points(challenge.points)
            
            return True
        
        return False
    
    def check_achievements(self) -> List[Achievement]:
        """
        Verifica e desbloqueia conquistas disponíveis.
        Retorna lista de novas conquistas desbloqueadas.
        """
        new_achievements = []
        
        # Buscar conquistas não desbloqueadas
        locked_achievements = Achievement.objects.exclude(
            id__in=self.user_progress.unlocked_achievements.all()
        )
        
        for achievement in locked_achievements:
            if self._check_achievement_requirements(achievement):
                # Desbloquear conquista
                AchievementUnlock.objects.create(
                    user_progress=self.user_progress,
                    achievement=achievement
                )
                
                # Adicionar pontos
                self.add_points(achievement.points)
                
                new_achievements.append(achievement)
        
        return new_achievements
    
    def _check_achievement_requirements(self, achievement: Achievement) -> bool:
        """Verifica se os requisitos de uma conquista foram atingidos."""
        if achievement.requirement_type == 'session_count':
            # Contar total de sessões (desafios completados)
            session_count = ChallengeCompletion.objects.filter(
                user_progress=self.user_progress
            ).count()
            return session_count >= achievement.requirement_value
        
        elif achievement.requirement_type == 'total_score':
            return self.user_progress.total_points >= achievement.requirement_value
        
        elif achievement.requirement_type == 'streak':
            return self.user_progress.current_streak >= achievement.requirement_value
        
        elif achievement.requirement_type == 'challenge':
            # Verificar se um desafio específico foi completado
            return ChallengeCompletion.objects.filter(
                user_progress=self.user_progress,
                challenge_id=achievement.requirement_value
            ).exists()
        
        return False
    
    def get_available_challenges(self) -> List[Challenge]:
        """Retorna lista de desafios disponíveis para o usuário."""
        # Excluir desafios já completados
        return Challenge.objects.exclude(
            id__in=self.user_progress.completed_challenges.all()
        ).order_by('difficulty', 'points')
    
    def get_user_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do usuário."""
        return {
            'total_points': self.user_progress.total_points,
            'level': self.user_progress.level,
            'current_streak': self.user_progress.current_streak,
            'completed_challenges': self.user_progress.completed_challenges.count(),
            'unlocked_achievements': self.user_progress.unlocked_achievements.count()
        }
    
    def get_leaderboard(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Retorna o ranking dos usuários com mais pontos."""
        return UserProgress.objects.all().order_by(
            '-total_points'
        )[:limit].values(
            'user__username',
            'total_points',
            'level'
        )
