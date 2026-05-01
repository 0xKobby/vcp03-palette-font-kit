"""
routers/fonts.py — Font Suggestion API Endpoints

This router handles font pairing suggestions keyed by mood/style tag.

Routes:
    GET /api/fonts/suggest?mood=elegant  — Return 2–3 font pairings for a mood
    GET /api/fonts/moods                 — Return the list of valid mood tags
"""

from fastapi import APIRouter, HTTPException
from models.schemas import FontResponse, MoodTag
from services.font_data import get_pairings_for_mood, FONT_PAIRINGS

router = APIRouter(prefix="/fonts", tags=["Fonts"])


@router.get("/suggest", response_model=FontResponse)
async def suggest_font_pairings(mood: MoodTag) -> FontResponse:
    """
    Return 2–3 curated font pairings for the given mood tag.

    FastAPI will enforce the MoodTag literal type on the query parameter,
    returning a 422 automatically if an invalid mood is passed.

    Query param:
        mood — one of: modern, elegant, playful, minimal, bold, soft
    """
    try:
        pairings = get_pairings_for_mood(mood)
    except ValueError as e:
        # Defensive — Pydantic should catch bad moods before this point.
        raise HTTPException(status_code=422, detail=str(e))

    return FontResponse(mood=mood, pairings=pairings)


@router.get("/moods")
async def list_moods() -> dict:
    """
    Return the list of valid mood tags.
    Useful for the frontend to dynamically populate the mood selector
    without hardcoding the list in two places.
    """
    return {"moods": list(FONT_PAIRINGS.keys())}
