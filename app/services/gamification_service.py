from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from sqlalchemy import select, func

from app.database import transactional, session
from app.models import GamificationEvent, GamificationProfile, PythonDraft
from app.core.utils import utcnow

XP_BY_KIND = {"lesson_start": 0, "lesson_complete": 20, "practice_submit": 10, "python_run": 3}
ALMATY = ZoneInfo("Asia/Almaty")


def _profile(student_id: int) -> GamificationProfile:
    profile = session().get(GamificationProfile, student_id)
    if profile is None:
        profile = GamificationProfile(student_id=student_id, total_xp=0, current_streak=0, longest_streak=0)
        session().add(profile)
        session().flush()
    return profile


def _stats(student_id: int, profile: GamificationProfile | None = None) -> dict:
    profile = profile or _profile(student_id)
    rows = list(session().scalars(select(GamificationEvent).where(GamificationEvent.student_id == student_id)))
    lessons = sum(row.kind == "lesson_complete" for row in rows)
    practices = sum(row.kind == "practice_submit" for row in rows)
    runs = sum(row.kind == "python_run" for row in rows)
    started = sorted({int(row.event_key.split(":", 1)[1]) for row in rows
                      if row.kind == "lesson_start" and row.event_key.startswith("start:")
                      and row.event_key.split(":", 1)[1].isdigit()})
    badges = []
    if lessons >= 1: badges.append("first_lesson")
    if lessons >= 5: badges.append("five_lessons")
    if runs >= 1: badges.append("python_starter")
    if runs >= 5: badges.append("python_explorer")
    if practices >= 1: badges.append("first_submission")
    if practices >= 5: badges.append("practice_streak")
    if profile.longest_streak >= 3: badges.append("three_day_streak")
    return {
        "total_xp": profile.total_xp,
        "current_streak": profile.current_streak,
        "longest_streak": profile.longest_streak,
        "last_active_date": profile.last_active_date,
        "badges": badges,
        "lessons_completed": lessons,
        "practices_submitted": practices,
        "python_runs": runs,
        "started_lessons": started,
    }


@transactional
def get_stats(student_id: int) -> dict:
    return _stats(student_id)


@transactional
def award_event(student_id: int, event_key: str, kind: str) -> dict:
    xp = XP_BY_KIND[kind]
    prior = session().scalar(select(GamificationEvent).where(
        GamificationEvent.student_id == student_id,
        GamificationEvent.event_key == event_key,
    ))
    profile = _profile(student_id)
    if prior is not None:
        return {"event_key": event_key, "kind": kind, "xp_awarded": 0, "stats": _stats(student_id, profile)}

    now = utcnow()
    today = datetime.now(ALMATY).date()
    if profile.last_active_date is None:
        profile.current_streak = 1
    elif profile.last_active_date == today:
        pass
    elif profile.last_active_date == today - timedelta(days=1):
        profile.current_streak += 1
    else:
        profile.current_streak = 1
    profile.longest_streak = max(profile.longest_streak, profile.current_streak)
    profile.last_active_date = today
    profile.total_xp += xp
    session().add(GamificationEvent(student_id=student_id, event_key=event_key, kind=kind, xp=xp, created_at=now))
    session().flush()
    return {"event_key": event_key, "kind": kind, "xp_awarded": xp, "stats": _stats(student_id, profile)}


@transactional
def get_draft(student_id: int, lesson_key: str) -> dict:
    draft = session().get(PythonDraft, (student_id, lesson_key))
    return {"lesson_key": lesson_key, "code": draft.code if draft else "", "updated_at": draft.updated_at if draft else None}


@transactional
def save_draft(student_id: int, lesson_key: str, code: str) -> dict:
    draft = session().get(PythonDraft, (student_id, lesson_key))
    if draft is None:
        draft = PythonDraft(student_id=student_id, lesson_key=lesson_key, code=code, updated_at=utcnow())
        session().add(draft)
    else:
        draft.code = code
        draft.updated_at = utcnow()
    session().flush()
    return {"lesson_key": lesson_key, "code": draft.code, "updated_at": draft.updated_at}
