"""
BACKEND: THE MATCHING ENGINE

This is the most important file in the project. It decides who is eligible.
It uses plain rules, never AI, so every answer can be explained and tested.

How it works, for each scheme:
  1. Run every rule the scheme has (state, income, category, ...).
  2. Every rule passed          -> the scheme goes in `matches`.
     Exactly one rule failed, and only by a little (income up to 50% over the limit,
     or marks up to 10 points short) -> the scheme goes in `near_misses` ("almost eligible").
     Anything else              -> the scheme is not shown.
"""

from collections import Counter
from datetime import date

from .messages import inr, join_labels, label, say

CLOSING_SOON_DAYS = 14
NEAR_INCOME_FACTOR = 1.5   # income up to 1.5 x the limit counts as "almost"
NEAR_MARKS_GAP = 10        # marks up to 10 points below the cut-off count as "almost"


def _fmt_number(x):
    """80.0 -> '80', 72.5 -> '72.5'"""
    return f"{x:g}"


def check_rules(rules, p, lang):
    """
    Compare one scheme's rules with one student profile.
    Returns a list of (passed, sentence, close) for each rule the scheme actually has.
    `close` is True only when a failed rule was missed by a little (see NEAR_* above).
    `p` is the student profile as a dictionary.
    """
    results = []

    if rules["states"]:
        ok = p["state"] in rules["states"]
        text = (say(lang, "state_ok", state=label(p["state"], lang)) if ok
                else say(lang, "state_fail", allowed=join_labels(rules["states"], lang)))
        results.append((ok, text, False))

    if rules["max_income"] is not None:
        limit = rules["max_income"]
        ok = p["income"] <= limit
        text = (say(lang, "income_ok", income=inr(p["income"]), limit=inr(limit)) if ok
                else say(lang, "income_fail", over=inr(p["income"] - limit), limit=inr(limit)))
        close = (not ok) and p["income"] <= limit * NEAR_INCOME_FACTOR
        results.append((ok, text, close))

    if rules["categories"]:
        ok = p["category"] in rules["categories"]
        text = (say(lang, "category_ok", category=label(p["category"], lang)) if ok
                else say(lang, "category_fail", allowed=join_labels(rules["categories"], lang)))
        results.append((ok, text, False))

    if rules["minority_only"]:
        ok = bool(p["minority"])
        results.append((ok, say(lang, "minority_ok" if ok else "minority_fail"), False))

    if rules["genders"]:
        ok = p["gender"] in rules["genders"]
        text = (say(lang, "gender_ok", gender=label(p["gender"], lang)) if ok
                else say(lang, "gender_fail", allowed=join_labels(rules["genders"], lang)))
        results.append((ok, text, False))

    if rules["pwd_only"]:
        ok = bool(p["pwd"])
        results.append((ok, say(lang, "pwd_ok" if ok else "pwd_fail"), False))

    if rules["course_levels"]:
        ok = p["course_level"] in rules["course_levels"]
        text = (say(lang, "course_ok", course=label(p["course_level"], lang)) if ok
                else say(lang, "course_fail", allowed=join_labels(rules["course_levels"], lang)))
        results.append((ok, text, False))

    if rules["streams"]:
        ok = p["stream"] in rules["streams"]
        text = (say(lang, "stream_ok", stream=label(p["stream"], lang)) if ok
                else say(lang, "stream_fail", allowed=join_labels(rules["streams"], lang)))
        results.append((ok, text, False))

    if rules["min_marks"] is not None:
        need = rules["min_marks"]
        ok = p["marks"] >= need
        text = (say(lang, "marks_ok", marks=_fmt_number(p["marks"]), min=_fmt_number(need)) if ok
                else say(lang, "marks_fail", min=_fmt_number(need), short=_fmt_number(round(need - p["marks"], 1))))
        close = (not ok) and need - p["marks"] <= NEAR_MARKS_GAP
        results.append((ok, text, close))

    if rules["first_year_only"]:
        ok = bool(p["first_year"])
        results.append((ok, say(lang, "first_year_ok" if ok else "first_year_fail"), False))

    return results


def deadline_status(deadline, today):
    """'open', 'closing_soon', 'closed', or 'check_portal' when no date is known."""
    if not deadline:
        return "check_portal"
    d = date.fromisoformat(deadline)
    if d < today:
        return "closed"
    if (d - today).days <= CLOSING_SOON_DAYS:
        return "closing_soon"
    return "open"


def scheme_card(s, lang, today):
    """The fields the frontend needs to draw one result card, in the chosen language."""
    text = s["text"].get(lang) or s["text"]["en"]
    return {
        "scheme_id": s["scheme_id"],
        "name": text["name"],
        "summary": text["summary"],
        "amount": text["amount"],
        "notes": text["notes"],
        "provider_type": s["provider_type"],
        "provider_name": s["provider_name"],
        "deadline": s["deadline"],
        "status": deadline_status(s["deadline"], today),
        "apply_url": s["apply_url"],
        "source_url": s["source_url"],
        "last_verified": s["last_verified"],
        "documents": list(s["documents"]),
    }


_STATUS_ORDER = {"closing_soon": 0, "open": 1, "check_portal": 2, "closed": 3}


def _sort_key(card):
    """Soonest deadline first; schemes with no date next; closed ones last."""
    return (_STATUS_ORDER[card["status"]], card["deadline"] or "9999-12-31", card["name"])


def match(profile, schemes, lang="en", today=None):
    """
    profile: dict with state, income, category, minority, gender, pwd,
             course_level, stream, marks, first_year
    schemes: list from db.load_schemes()
    Returns: {"count", "matches", "near_misses", "checklist"}
    """
    today = today or date.today()
    matches, near_misses = [], []

    for s in schemes:
        results = check_rules(s["rules"], profile, lang)
        failed = [(text, close) for ok, text, close in results if not ok]
        passed = [text for ok, text, _ in results if ok]

        if not failed:
            card = scheme_card(s, lang, today)
            card["reasons"] = passed
            matches.append(card)
        elif len(failed) == 1 and failed[0][1]:
            card = scheme_card(s, lang, today)
            card["reasons"] = passed
            card["failed_reason"] = failed[0][0]
            near_misses.append(card)

    matches.sort(key=_sort_key)
    near_misses.sort(key=_sort_key)

    # One combined checklist: documents needed by the most schemes come first.
    counts = Counter(code for card in matches for code in card["documents"])
    checklist = [code for code, _ in counts.most_common()]

    return {
        "count": len(matches),
        "matches": matches,
        "near_misses": near_misses,
        "checklist": checklist,
    }
