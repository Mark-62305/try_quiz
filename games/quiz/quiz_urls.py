from django.urls import path
from games.quiz import quiz_views

app_name = 'quiz'

urlpatterns = [
    path('', quiz_views.quiz_home, name='home'),
    path('submit/', quiz_views.quiz_submit, name='submit'),
    path('leaderboard/', quiz_views.quiz_leaderboard, name='leaderboard'),
]