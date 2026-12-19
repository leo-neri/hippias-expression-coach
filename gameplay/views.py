from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import UserProgress
from .services import GameplayManager

# Create your views here.

@login_required
def challenges_view(request):
    """Exibe os desafios disponíveis e o progresso do usuário."""
    # Obter ou criar progresso do usuário
    user_progress, created = UserProgress.objects.get_or_create(user=request.user)
    
    # Inicializar gerenciador de gamificação
    gameplay_manager = GameplayManager(user_progress)
    
    # Obter dados para a view
    context = {
        'available_challenges': gameplay_manager.get_available_challenges(),
        'user_stats': gameplay_manager.get_user_stats(),
        'leaderboard': gameplay_manager.get_leaderboard()
    }
    
    return render(request, 'gameplay/challenges.html', context)

@login_required
def achievements_view(request):
    """Exibe as conquistas do usuário."""
    user_progress = UserProgress.objects.get(user=request.user)
    
    context = {
        'unlocked_achievements': user_progress.unlocked_achievements.all(),
        'locked_achievements': user_progress.unlocked_achievements.exclude(
            id__in=user_progress.unlocked_achievements.all()
        )
    }
    
    return render(request, 'gameplay/achievements.html', context)

@login_required
def check_challenge_completion(request, challenge_id):
    """
    Endpoint para verificar a conclusão de um desafio.
    Espera receber as métricas via POST.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        # Obter dados do request
        metrics = request.POST.dict()
        
        # Inicializar gerenciador
        user_progress = UserProgress.objects.get(user=request.user)
        gameplay_manager = GameplayManager(user_progress)
        
        # Verificar conclusão do desafio
        challenge = Challenge.objects.get(id=challenge_id)
        completed = gameplay_manager.check_challenge_completion(challenge, metrics)
        
        if completed:
            # Verificar novas conquistas
            new_achievements = gameplay_manager.check_achievements()
            
            return JsonResponse({
                'success': True,
                'points_earned': challenge.points,
                'new_level': user_progress.level,
                'new_achievements': [
                    {
                        'name': achievement.name,
                        'description': achievement.description,
                        'points': achievement.points
                    }
                    for achievement in new_achievements
                ]
            })
        
        return JsonResponse({
            'success': False,
            'message': 'Challenge requirements not met'
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
