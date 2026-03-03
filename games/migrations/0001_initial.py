# games/migrations/0001_initial.py
# This migration matches the tables already created directly in db.sqlite3.
# Place this file at:  games/migrations/0001_initial.py
# Then run:            python manage.py migrate --fake-initial

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('events', '0001_initial'),
        ('viewers', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='GameConfig',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('game_type', models.CharField(choices=[('memory','Memory Game'),('word_shuffle','Word Shuffle'),('quiz','Quiz'),('reaction','Reaction Game')], max_length=50)),
                ('title', models.CharField(max_length=255)),
                ('default_time_limit', models.IntegerField(default=60)),
                ('is_active', models.BooleanField(default=True)),
                ('event', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='events.event')),
            ],
        ),
        migrations.CreateModel(
            name='GameLevel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('name', models.CharField(max_length=100)),
                ('time_limit_seconds', models.IntegerField()),
                ('max_score', models.IntegerField()),
                ('difficulty_order', models.IntegerField(default=1)),
                ('game_config', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='games.gameconfig')),
            ],
        ),
        migrations.CreateModel(
            name='GameContent',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('content_type', models.CharField(choices=[('word','Word'),('question','Question'),('memory_pair','Memory Pair'),('custom_data','Custom Data')], max_length=30)),
                ('data', models.JSONField()),
                ('points', models.IntegerField(default=10)),
                ('is_active', models.BooleanField(default=True)),
                ('game_config', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='games.gameconfig')),
                ('level', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='games.gamelevel')),
            ],
        ),
        migrations.CreateModel(
            name='GameSession',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('started_at', models.DateTimeField(auto_now_add=True)),
                ('ended_at', models.DateTimeField(blank=True, null=True)),
                ('is_active', models.BooleanField(default=True)),
                ('event', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='events.event')),
                ('game_config', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='games.gameconfig')),
                ('level', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='games.gamelevel')),
                ('started_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='GameAttempt',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('score', models.IntegerField()),
                ('time_spent_seconds', models.IntegerField()),
                ('raw_answers', models.JSONField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('session', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='games.gamesession')),
                ('viewer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='viewers.viewer')),
            ],
            options={'unique_together': {('session', 'viewer')}},
        ),
        migrations.CreateModel(
            name='QuizQuestion',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('question_text', models.TextField()),
                ('option_a', models.CharField(max_length=255)),
                ('option_b', models.CharField(max_length=255)),
                ('option_c', models.CharField(max_length=255)),
                ('option_d', models.CharField(max_length=255)),
                ('correct_answer', models.CharField(max_length=1)),
                ('difficulty', models.CharField(choices=[('easy','Easy'),('medium','Medium'),('hard','Hard')], default='easy', max_length=10)),
                ('points', models.IntegerField(default=10)),
                ('order', models.IntegerField(default=0)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'db_table': 'games_quiz_quizquestion', 'ordering': ['order', 'id']},
        ),
        migrations.CreateModel(
            name='QuizSubmission',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('answers', models.JSONField(default=dict)),
                ('score', models.IntegerField(default=0)),
                ('total_questions', models.IntegerField(default=0)),
                ('correct_count', models.IntegerField(default=0)),
                ('bonus_earned', models.BooleanField(default=False)),
                ('time_spent_seconds', models.IntegerField(default=0)),
                ('submitted_at', models.DateTimeField(auto_now_add=True)),
                ('session', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to='games.gamesession')),
                ('viewer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='viewers.viewer')),
            ],
            options={'db_table': 'games_quiz_quizsubmission', 'unique_together': {('session', 'viewer')}},
        ),
    ]
