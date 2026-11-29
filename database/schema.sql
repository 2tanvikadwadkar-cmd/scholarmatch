-- ScholarMatch database schema (SQLite)
-- Three tables:
--   schemes           one row per scholarship: links, dates and eligibility rules
--   scheme_text       the name, summary, amount and notes in each language (en, hi, mr)
--   scheme_documents  which documents each scholarship needs
--
-- Lists (states, categories, ...) are stored as comma-separated text, e.g. "SC,ST".
-- An empty string means "no restriction".

DROP TABLE IF EXISTS scheme_documents;
DROP TABLE IF EXISTS scheme_text;
DROP TABLE IF EXISTS schemes;

CREATE TABLE schemes (
    scheme_id       TEXT PRIMARY KEY,
    provider_type   TEXT NOT NULL CHECK (provider_type IN ('Central', 'State', 'Private')),
    provider_name   TEXT NOT NULL,
    apply_url       TEXT NOT NULL,
    source_url      TEXT NOT NULL,
    deadline        TEXT,               -- 'YYYY-MM-DD' or NULL when not announced
    last_verified   TEXT NOT NULL,      -- 'YYYY-MM-DD'
    -- eligibility rules
    states          TEXT NOT NULL DEFAULT '',
    max_income      INTEGER,            -- NULL = no income limit
    categories      TEXT NOT NULL DEFAULT '',
    genders         TEXT NOT NULL DEFAULT '',
    course_levels   TEXT NOT NULL DEFAULT '',
    streams         TEXT NOT NULL DEFAULT '',
    min_marks       REAL,               -- NULL = no marks cut-off
    minority_only   INTEGER NOT NULL DEFAULT 0,   -- 0 = false, 1 = true
    pwd_only        INTEGER NOT NULL DEFAULT 0,
    first_year_only INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE scheme_text (
    scheme_id TEXT NOT NULL REFERENCES schemes(scheme_id) ON DELETE CASCADE,
    lang      TEXT NOT NULL CHECK (lang IN ('en', 'hi', 'mr')),
    name      TEXT NOT NULL,
    summary   TEXT NOT NULL,
    amount    TEXT NOT NULL,
    notes     TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (scheme_id, lang)
);

CREATE TABLE scheme_documents (
    scheme_id TEXT NOT NULL REFERENCES schemes(scheme_id) ON DELETE CASCADE,
    doc_code  TEXT NOT NULL,
    position  INTEGER NOT NULL,
    PRIMARY KEY (scheme_id, doc_code)
);
