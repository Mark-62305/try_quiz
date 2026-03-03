# games/admin.py
from django.contrib import admin
from games.models import GameConfig, GameLevel, GameContent, GameSession, GameAttempt
from games.quiz.quiz_models import QuizQuestion, QuizSubmission   # correct path

from .models import GameConfig, GameLevel, GameContent, GameSession, GameAttempt
from .quiz.quiz_models import QuizQuestion, QuizSubmission


admin.site.register(GameConfig)
admin.site.register(GameLevel)
admin.site.register(GameContent)
admin.site.register(GameSession)
admin.site.register(GameAttempt)

admin.site.register(QuizQuestion)
admin.site.register(QuizSubmission)