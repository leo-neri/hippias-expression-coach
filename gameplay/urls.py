from django.urls import path
from . import views

app_name = 'gameplay'

urlpatterns = [
    path('challenges/', views.challenges_view, name='challenges'),
    path('achievements/', views.achievements_view, name='achievements'),
    path('challenges/<int:challenge_id>/check/', views.check_challenge_completion, name='check_challenge'),
]
