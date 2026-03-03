"""
quiz_views.py  —  Function-based views only. Pull-before-push pattern.
"""
import json
import logging

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from games.quiz.quiz_models import QuizQuestion, QuizSubmission
from games.quiz.quiz_game import load_questions, grade_submission, get_active_session

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# PULL helper — read viewer from request session
# ─────────────────────────────────────────────

def _get_viewer(request):
    from apps.viewers.models import Viewer
    viewer_id = request.session.get('viewer_id')
    if not viewer_id:
        return None
    try:
        return Viewer.objects.get(id=viewer_id)
    except Viewer.DoesNotExist:
        return None


# ─────────────────────────────────────────────
# QUIZ HOME
# ─────────────────────────────────────────────

@require_http_methods(['GET'])
def quiz_home(request):
    viewer  = _get_viewer(request)
    session = get_active_session()

    # Pull questions — always falls back to global pool if session is None
    try:
        questions = load_questions(session=session, limit=10, shuffle=True)
    except Exception as e:
        logger.error("load_questions failed: %s", e)
        questions = []

    # Build safe list — never expose correct_answer
    questions_data = [
        {
            'id':      q.id,
            'question': q.question_text,
            'options':  {
                'A': q.option_a,
                'B': q.option_b,
                'C': q.option_c,
                'D': q.option_d,
            },
            'points': q.points,
        }
        for q in questions
    ]

    logger.debug("quiz_home: %d questions loaded", len(questions_data))

    # Persist question order in Django session for grading
    request.session['quiz_question_ids'] = [q.id for q in questions]
    request.session['quiz_session_id']   = session.id if session else None

    # Determine time limit
    try:
        time_limit = session.level.time_limit_seconds if (session and session.level) else 300
    except Exception:
        time_limit = 300

    context = {
        # json.dumps produces a safe JS-embeddable string; the template uses |safe
        'questions_json': json.dumps(questions_data, ensure_ascii=False),
        'total':          len(questions_data),
        'time_limit':     time_limit,
        'viewer':         viewer,
    }
    return render(request, 'games/quiz/quiz.html', context)


# ─────────────────────────────────────────────
# SUBMIT
# ─────────────────────────────────────────────

@require_http_methods(['POST'])
def quiz_submit(request):
    viewer = _get_viewer(request)
    if not viewer:
        return JsonResponse({'error': 'Not authenticated'}, status=403)

    try:
        body        = json.loads(request.body)
        raw_answers = body.get('answers', {})
        time_spent  = int(body.get('time_spent', 0))
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({'error': 'Invalid payload'}, status=400)

    question_ids = request.session.get('quiz_question_ids', [])
    if not question_ids:
        return JsonResponse({'error': 'No active quiz session'}, status=400)

    questions = list(QuizQuestion.objects.filter(id__in=question_ids))
    id_order  = {qid: idx for idx, qid in enumerate(question_ids)}
    questions.sort(key=lambda q: id_order.get(q.id, 999))

    score, correct_count, bonus_earned, result_detail = grade_submission(questions, raw_answers)

    session_id   = request.session.get('quiz_session_id')
    game_session = None
    if session_id:
        from games.models import GameSession
        try:
            game_session = GameSession.objects.get(id=session_id)
        except GameSession.DoesNotExist:
            pass

    QuizSubmission.objects.update_or_create(
        session=game_session,
        viewer=viewer,
        defaults={
            'answers':          raw_answers,
            'score':            score,
            'total_questions':  len(questions),
            'correct_count':    correct_count,
            'bonus_earned':     bonus_earned,
            'time_spent_seconds': time_spent,
        }
    )

    return JsonResponse({
        'score':         score,
        'correct_count': correct_count,
        'total':         len(questions),
        'bonus_earned':  bonus_earned,
        'result_detail': result_detail,
    })


# ─────────────────────────────────────────────
# LEADERBOARD
# ─────────────────────────────────────────────

@require_http_methods(['GET'])
def quiz_leaderboard(request):
    session = get_active_session()
    entries = (
        QuizSubmission.objects
        .filter(session=session)
        .select_related('viewer')
        .order_by('-score', 'time_spent_seconds')[:20]
    )
    data = [
        {
            'rank':    idx + 1,
            'name':    getattr(e.viewer, 'full_name', str(e.viewer)),
            'score':   e.score,
            'correct': e.correct_count,
            'total':   e.total_questions,
            'time':    e.time_spent_seconds,
        }
        for idx, e in enumerate(entries)
    ]
    return JsonResponse({'leaderboard': data})