"""
MIDDLEWARE: API ROUTES

The doors the frontend knocks on. Each route checks the input (models.py),
asks the backend for the answer (matcher.py, db.py) and returns JSON.

  GET  /api/health              is the server up and how many schemes are loaded
  GET  /api/options             lists for the form's dropdowns
  POST /api/match               the main call: profile in, eligible schemes out
  GET  /api/schemes/{id}        one scheme in full
"""

from datetime import date

from fastapi import APIRouter, HTTPException, Query

from . import db, matcher
from .models import MatchRequest, MatchResponse, SchemeCard
from .options import CATEGORIES, COURSE_LEVELS, GENDERS, LANGS, STATES, STREAMS

router = APIRouter(prefix="/api")


@router.get("/health")
def health():
    return {"status": "ok", "schemes": len(db.load_schemes())}


@router.get("/options")
def options():
    return {
        "states": STATES,
        "categories": CATEGORIES,
        "genders": GENDERS,
        "course_levels": COURSE_LEVELS,
        "streams": STREAMS,
        "languages": LANGS,
    }


@router.post("/match", response_model=MatchResponse)
def match(req: MatchRequest):
    # model_dump() turns the checked Profile into a plain dictionary for the matcher.
    # Nothing is saved: the profile is forgotten as soon as this function returns.
    return matcher.match(req.profile.model_dump(), db.load_schemes(), lang=req.lang)


@router.get("/schemes/{scheme_id}", response_model=SchemeCard)
def scheme_details(scheme_id: str, lang: str = Query("en", pattern="^(en|hi|mr)$")):
    s = db.get_scheme(scheme_id)
    if s is None:
        raise HTTPException(status_code=404, detail="Scheme not found")
    return matcher.scheme_card(s, lang, date.today())
