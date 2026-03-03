from django.db import models
from apps.viewers.models import Viewer
from games.models import GameSession


class QuizQuestion(models.Model):
    DIFFICULTY_CHOICES = (
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    )

    question_text = models.TextField()
    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    option_d = models.CharField(max_length=255)
    correct_answer = models.CharField(max_length=1)  # 'A', 'B', 'C', or 'D'

    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='easy')
    points = models.IntegerField(default=10)
    order = models.IntegerField(default=0)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'games'
        db_table = 'games_quiz_quizquestion'
        ordering = ['order', 'id']

    def __str__(self):
        return self.question_text[:60]


class QuizSubmission(models.Model):
    session = models.ForeignKey(GameSession, on_delete=models.CASCADE, null=True, blank=True)
    viewer = models.ForeignKey(Viewer, on_delete=models.CASCADE)

    answers = models.JSONField(default=dict)   # {"1": "A", "2": "C", ...}
    score = models.IntegerField(default=0)
    total_questions = models.IntegerField(default=0)
    correct_count = models.IntegerField(default=0)
    bonus_earned = models.BooleanField(default=False)

    time_spent_seconds = models.IntegerField(default=0)

    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'games'
        db_table = 'games_quiz_quizsubmission'
        unique_together = ('session', 'viewer')

    def __str__(self):
        return f"{self.viewer} — Score: {self.score}"