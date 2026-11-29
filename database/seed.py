"""
Builds the SQLite database (database/scholarmatch.db) from database/schemes.json.

Run it from the project folder every time you change schemes.json:

    python database/seed.py

It checks every scheme first and stops with a clear message if something is wrong,
so a typo in the JSON never reaches the app.
"""

import json
import sqlite3
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
JSON_FILE = HERE / "schemes.json"
SCHEMA_FILE = HERE / "schema.sql"
DB_FILE = HERE / "scholarmatch.db"

# The only values the app understands. Keep these in sync with backend/app/options.py.
CATEGORIES = {"General", "EWS", "OBC", "SC", "ST"}
GENDERS = {"Female", "Male", "Other"}
COURSE_LEVELS = {"Class 9-10", "Class 11-12", "Diploma", "UG", "PG", "PhD"}
STREAMS = {"Engineering", "Medical", "Science", "Commerce", "Arts", "Other"}
DOC_CODES = {
    "income_certificate", "caste_certificate", "domicile_certificate", "marksheet",
    "aadhaar", "bank_passbook", "photo", "admission_proof", "fee_receipt",
    "disability_certificate",
}
LANGS = ("en", "hi", "mr")
TEXT_FIELDS = ("name", "summary", "amount", "notes")


def check_date(value, field, sid, problems):
    if value is None:
        return
    try:
        date.fromisoformat(value)
    except (TypeError, ValueError):
        problems.append(f"{sid}: {field} must look like 2027-01-31, got {value!r}")


def check_subset(values, allowed, field, sid, problems):
    for v in values:
        if v not in allowed:
            problems.append(f"{sid}: unknown {field} value {v!r}. Allowed: {sorted(allowed)}")


def validate(schemes):
    """Return a list of problems. An empty list means the data is good."""
    problems = []
    seen = set()
    for s in schemes:
        sid = s.get("scheme_id", "<missing scheme_id>")
        if sid in seen:
            problems.append(f"{sid}: scheme_id is used twice")
        seen.add(sid)

        for field in ("provider_type", "provider_name", "apply_url", "source_url", "last_verified"):
            if not s.get(field):
                problems.append(f"{sid}: {field} is missing")
        if s.get("provider_type") not in ("Central", "State", "Private"):
            problems.append(f"{sid}: provider_type must be Central, State or Private")
        for field in ("apply_url", "source_url"):
            if s.get(field) and not str(s[field]).startswith("https://"):
                problems.append(f"{sid}: {field} should start with https://")
        check_date(s.get("deadline"), "deadline", sid, problems)
        check_date(s.get("last_verified"), "last_verified", sid, problems)

        r = s.get("rules", {})
        check_subset(r.get("categories", []), CATEGORIES, "category", sid, problems)
        check_subset(r.get("genders", []), GENDERS, "gender", sid, problems)
        check_subset(r.get("course_levels", []), COURSE_LEVELS, "course level", sid, problems)
        check_subset(r.get("streams", []), STREAMS, "stream", sid, problems)
        check_subset(s.get("documents", []), DOC_CODES, "document code", sid, problems)

        for lang in LANGS:
            t = s.get("text", {}).get(lang)
            if not t:
                problems.append(f"{sid}: text for language '{lang}' is missing")
                continue
            for f in ("name", "summary", "amount"):
                if not t.get(f):
                    problems.append(f"{sid}: text.{lang}.{f} is empty")
    return problems


def as_list_text(values):
    return ",".join(values or [])


def seed():
    data = json.loads(JSON_FILE.read_text(encoding="utf-8"))
    schemes = data["schemes"]

    problems = validate(schemes)
    if problems:
        print("Found problems in schemes.json, nothing was changed:\n")
        for p in problems:
            print("  -", p)
        sys.exit(1)

    conn = sqlite3.connect(DB_FILE)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        for s in schemes:
            r = s["rules"]
            conn.execute(
                """INSERT INTO schemes (scheme_id, provider_type, provider_name, apply_url, source_url,
                       deadline, last_verified, states, max_income, categories, genders, course_levels,
                       streams, min_marks, minority_only, pwd_only, first_year_only)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    s["scheme_id"], s["provider_type"], s["provider_name"], s["apply_url"],
                    s["source_url"], s.get("deadline"), s["last_verified"],
                    as_list_text(r.get("states")), r.get("max_income"),
                    as_list_text(r.get("categories")), as_list_text(r.get("genders")),
                    as_list_text(r.get("course_levels")), as_list_text(r.get("streams")),
                    r.get("min_marks"), int(bool(r.get("minority_only"))),
                    int(bool(r.get("pwd_only"))), int(bool(r.get("first_year_only"))),
                ),
            )
            for lang in LANGS:
                t = s["text"][lang]
                conn.execute(
                    "INSERT INTO scheme_text (scheme_id, lang, name, summary, amount, notes) VALUES (?, ?, ?, ?, ?, ?)",
                    (s["scheme_id"], lang, t["name"], t["summary"], t["amount"], t.get("notes", "")),
                )
            for pos, code in enumerate(s.get("documents", [])):
                conn.execute(
                    "INSERT INTO scheme_documents (scheme_id, doc_code, position) VALUES (?, ?, ?)",
                    (s["scheme_id"], code, pos),
                )
        conn.commit()
    finally:
        conn.close()

    print(f"Done: {len(schemes)} schemes loaded into {DB_FILE.name}")


if __name__ == "__main__":
    seed()
