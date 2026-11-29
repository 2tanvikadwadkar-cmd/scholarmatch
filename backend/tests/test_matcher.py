"""
Tests for the matcher and the API. Run from the backend folder:

    python -m pytest -v

Each test describes one student and checks which schemes they should (and shouldn't) get.
When Backend 1 adds schemes, add a test for each new kind of rule.
"""

from datetime import date

import pytest
from fastapi.testclient import TestClient

from app import db, matcher
from app.main import app
from app.messages import inr

TODAY = date(2026, 11, 28)


def student(**changes):
    """A default student. Pass only what differs, e.g. student(category='SC')."""
    base = dict(
        state="Maharashtra", income=180000, category="General", minority=False,
        gender="Male", pwd=False, course_level="UG", stream="Engineering",
        marks=70, first_year=False,
    )
    base.update(changes)
    return base


def ids(cards):
    return {c["scheme_id"] for c in cards}


@pytest.fixture(scope="module")
def schemes():
    return db.load_schemes()


# ---------- Formatting ----------

def test_indian_rupee_format():
    assert inr(180000) == "₹1,80,000"
    assert inr(1500000) == "₹15,00,000"
    assert inr(999) == "₹999"


# ---------- Matching rules ----------

def test_sc_ug_student_gets_post_matric_sc(schemes):
    r = matcher.match(student(category="SC", income=200000), schemes, today=TODAY)
    assert "PMS-SC" in ids(r["matches"])


def test_income_above_limit_becomes_near_miss(schemes):
    r = matcher.match(student(category="SC", income=290000), schemes, today=TODAY)
    assert "PMS-SC" not in ids(r["matches"])
    assert "PMS-SC" in ids(r["near_misses"])
    miss = next(c for c in r["near_misses"] if c["scheme_id"] == "PMS-SC")
    assert "₹40,000" in miss["failed_reason"]


def test_pragati_only_for_first_year_girls_in_engineering(schemes):
    girl = matcher.match(student(gender="Female", first_year=True), schemes, today=TODAY)
    boy = matcher.match(student(gender="Male", first_year=True), schemes, today=TODAY)
    assert "AICTE-PRAGATI" in ids(girl["matches"])
    assert "AICTE-PRAGATI" not in ids(boy["matches"])


def test_marks_cut_off(schemes):
    high = matcher.match(student(marks=85), schemes, today=TODAY)
    low = matcher.match(student(marks=75), schemes, today=TODAY)
    assert "CSSS-PMUSP" in ids(high["matches"])
    assert "CSSS-PMUSP" not in ids(low["matches"])
    assert "CSSS-PMUSP" in ids(low["near_misses"])


def test_state_scheme_only_for_that_state(schemes):
    mh = matcher.match(student(state="Maharashtra"), schemes, today=TODAY)
    ka = matcher.match(student(state="Karnataka"), schemes, today=TODAY)
    assert "MH-RCSM-EBC" in ids(mh["matches"])
    assert "MH-RCSM-EBC" not in ids(ka["matches"])


def test_minority_and_disability_flags(schemes):
    r = matcher.match(student(minority=True, pwd=True, income=150000, marks=60), schemes, today=TODAY)
    assert {"PMS-MINORITY", "PMS-PWD"} <= ids(r["matches"])
    plain = matcher.match(student(income=150000, marks=60), schemes, today=TODAY)
    assert "PMS-MINORITY" not in ids(plain["matches"])


def test_two_failures_are_hidden(schemes):
    # A rich Class 9 student fails income AND course for most college schemes
    r = matcher.match(student(course_level="Class 9-10", income=5000000), schemes, today=TODAY)
    assert "AICTE-PRAGATI" not in ids(r["matches"]) | ids(r["near_misses"])


def test_near_misses_are_only_close_calls(schemes):
    # A UG student should never be told they "almost" qualify for a Class 9-10 scheme
    r = matcher.match(student(category="SC", income=200000), schemes, today=TODAY)
    assert "PRE-SC" not in ids(r["near_misses"])
    # Income far above the limit is not "almost"
    rich = matcher.match(student(category="SC", income=900000), schemes, today=TODAY)
    assert "PMS-SC" not in ids(rich["near_misses"])


def test_checklist_has_no_duplicates(schemes):
    r = matcher.match(student(category="SC", income=200000, marks=85), schemes, today=TODAY)
    assert len(r["checklist"]) == len(set(r["checklist"]))
    assert r["count"] == len(r["matches"])


def test_hindi_and_marathi_text(schemes):
    hi = matcher.match(student(category="SC", income=200000), schemes, lang="hi", today=TODAY)
    mr = matcher.match(student(category="SC", income=200000), schemes, lang="mr", today=TODAY)
    card_hi = next(c for c in hi["matches"] if c["scheme_id"] == "PMS-SC")
    card_mr = next(c for c in mr["matches"] if c["scheme_id"] == "PMS-SC")
    assert "छात्रवृत्ति" in card_hi["name"]
    assert "शिष्यवृत्ती" in card_mr["name"]


def test_deadline_status():
    assert matcher.deadline_status(None, TODAY) == "check_portal"
    assert matcher.deadline_status("2026-11-01", TODAY) == "closed"
    assert matcher.deadline_status("2026-12-05", TODAY) == "closing_soon"
    assert matcher.deadline_status("2027-03-31", TODAY) == "open"


# ---------- API ----------

client = TestClient(app)


def test_api_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["schemes"] >= 10


def test_api_match():
    r = client.post("/api/match", json={"profile": student(category="SC", income=200000), "lang": "en"})
    assert r.status_code == 200
    assert "PMS-SC" in ids(r.json()["matches"])


def test_api_rejects_bad_input():
    r = client.post("/api/match", json={"profile": student(marks=150, state="Atlantis")})
    assert r.status_code == 422
    fields = {f["field"] for f in r.json()["fields"]}
    assert {"marks", "state"} <= fields


def test_website_is_served():
    r = client.get("/")
    assert r.status_code == 200
    assert "ScholarMatch" in r.text
