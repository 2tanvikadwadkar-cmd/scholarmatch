"""
DATABASE ACCESS LAYER

The only file that talks to SQLite. Everything else asks this file for schemes.
The schemes are read once and kept in memory, because there are only 30-50 of them.
If you change schemes.json, run `python database/seed.py` and restart the server.
"""

import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # the project folder
DEFAULT_DB = ROOT / "database" / "scholarmatch.db"
DB_PATH = Path(os.environ.get("SCHOLARMATCH_DB", DEFAULT_DB))

_cache = None   # filled on first use


def _split(text):
    """'SC,ST' -> ['SC', 'ST'];  '' -> []"""
    return [part for part in (text or "").split(",") if part]


def _connect():
    if not DB_PATH.exists():
        raise RuntimeError(
            f"Database not found at {DB_PATH}. Run `python database/seed.py` from the project folder first."
        )
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row      # lets us read columns by name: row["scheme_id"]
    return conn


def load_schemes(force_reload=False):
    """Return every scheme as a dictionary. See README for the shape."""
    global _cache
    if _cache is not None and not force_reload:
        return _cache

    conn = _connect()
    try:
        schemes = {}
        for row in conn.execute("SELECT * FROM schemes ORDER BY scheme_id"):
            schemes[row["scheme_id"]] = {
                "scheme_id": row["scheme_id"],
                "provider_type": row["provider_type"],
                "provider_name": row["provider_name"],
                "apply_url": row["apply_url"],
                "source_url": row["source_url"],
                "deadline": row["deadline"],
                "last_verified": row["last_verified"],
                "rules": {
                    "states": _split(row["states"]),
                    "max_income": row["max_income"],
                    "categories": _split(row["categories"]),
                    "genders": _split(row["genders"]),
                    "course_levels": _split(row["course_levels"]),
                    "streams": _split(row["streams"]),
                    "min_marks": row["min_marks"],
                    "minority_only": bool(row["minority_only"]),
                    "pwd_only": bool(row["pwd_only"]),
                    "first_year_only": bool(row["first_year_only"]),
                },
                "text": {},
                "documents": [],
            }

        for row in conn.execute("SELECT * FROM scheme_text"):
            schemes[row["scheme_id"]]["text"][row["lang"]] = {
                "name": row["name"],
                "summary": row["summary"],
                "amount": row["amount"],
                "notes": row["notes"],
            }

        for row in conn.execute("SELECT * FROM scheme_documents ORDER BY scheme_id, position"):
            schemes[row["scheme_id"]]["documents"].append(row["doc_code"])
    finally:
        conn.close()

    _cache = list(schemes.values())
    return _cache


def get_scheme(scheme_id):
    for s in load_schemes():
        if s["scheme_id"] == scheme_id:
            return s
    return None
