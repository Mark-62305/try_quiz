"""
quiz_game.py  —  Pure business logic, no Django views here.
"""
import random


ALL_BONUS_THRESHOLD = 1.0   # 100% correct  →  bonus


def load_questions(session=None, limit=10, shuffle=True):
    """
    Return a list of QuizQuestion objects for a given session / game config.
    Falls back to pulling active questions globally when no session is given.
    """
    from games.quiz.quiz_models import QuizQuestion

    qs = QuizQuestion.objects.filter(is_active=True)

    if session is not None:
        # If the GameSession has a linked GameConfig we could filter by it.
        # For now we just respect the global pool.
        pass

    questions = list(qs)

    if shuffle:
        random.shuffle(questions)

    return questions[:limit]


def grade_submission(questions, raw_answers: dict):
    """
    questions  : list[QuizQuestion]
    raw_answers: {str(question_id): 'A'|'B'|'C'|'D'}

    Returns:
        score          int
        correct_count  int
        bonus_earned   bool
        result_detail  list[dict]   — per-question breakdown
    """
    score = 0
    correct_count = 0
    result_detail = []

    for q in questions:
        qid = str(q.id)
        given = raw_answers.get(qid, '').upper()
        correct = q.correct_answer.upper()
        is_correct = given == correct

        if is_correct:
            score += q.points
            correct_count += 1

        result_detail.append({
            'id': q.id,
            'question': q.question_text,
            'option_a': q.option_a,
            'option_b': q.option_b,
            'option_c': q.option_c,
            'option_d': q.option_d,
            'given': given,
            'correct': correct,
            'is_correct': is_correct,
            'points': q.points if is_correct else 0,
        })

    bonus_earned = False
    if questions and correct_count == len(questions):
        score += 5          # all-correct bonus
        bonus_earned = True

    return score, correct_count, bonus_earned, result_detail


def get_active_session():
    """
    Return the most recent active GameSession for the quiz game type,
    or None if none exists.
    """
    from games.models import GameSession, GameConfig
    try:
        cfg = GameConfig.objects.filter(game_type='quiz', is_active=True).latest('id')
        session = GameSession.objects.filter(game_config=cfg, is_active=True).latest('started_at')
        return session
    except Exception:
        return None