# ScholarMatch

Answer a few questions and see the scholarships you may be eligible for, with the documents needed and the official link to apply. Works in English, Hindi and Marathi. No login, and nothing the student types is stored.

## Run it

**Option A: GitHub Codespaces (nothing to install)**
1. On the repo page, click **Code → Codespaces → Create codespace on main**.
2. Wait about 2 minutes while it installs everything.
3. In the terminal at the bottom, type `bash run.sh` and press Enter.
4. A browser tab opens with the website. If it doesn't, open the **Ports** tab and click the globe next to port 8000.

**Option B: Your own laptop**
1. Install Python 3.12 and Git.
2. `git clone https://github.com/<your-username>/scholarmatch.git` then `cd scholarmatch`
3. `pip install -r backend/requirements.txt`
4. Windows: `run.bat` · Mac/Linux: `bash run.sh`
5. Open http://localhost:8000

API docs (try every endpoint in the browser): http://localhost:8000/docs

## Run the tests

```
cd backend
python -m pytest -v
```

## Project layout

```
scholarmatch/
├── frontend/              FRONTEND: what the student sees
│   ├── index.html         the single page
│   ├── css/style.css      all styling (mobile first)
│   ├── js/                config, i18n, api, results, checklist, speech, ocr, app
│   └── i18n/              en.json, hi.json, mr.json (every word on screen)
├── backend/
│   ├── app/
│   │   ├── main.py        entry point: starts the app, serves the website
│   │   ├── middleware.py  MIDDLEWARE: logging, security headers, rate limit, CORS, errors
│   │   ├── api.py         MIDDLEWARE: the /api routes
│   │   ├── models.py      MIDDLEWARE: checks every request's data
│   │   ├── matcher.py     BACKEND: the eligibility rules engine
│   │   ├── messages.py    BACKEND: "why you match" sentences in 3 languages
│   │   ├── options.py     the fixed lists (states, categories, courses...)
│   │   └── db.py          DATABASE ACCESS: reads schemes from SQLite
│   ├── tests/             pytest tests
│   └── requirements.txt
├── database/              DATABASE
│   ├── schemes.json       the scholarship data (edit this)
│   ├── schema.sql         table design
│   ├── seed.py            builds scholarmatch.db from schemes.json
│   └── scholarmatch.db    generated, not committed
├── .devcontainer/         GitHub Codespaces setup
├── run.sh / run.bat       one-command start
└── README.md
```

## Adding a scholarship

1. Open `database/schemes.json` and copy a whole `{ ... }` block.
2. Change every field. Use only the allowed values listed in `database/seed.py`.
3. Run `python database/seed.py`. It tells you exactly what's wrong if anything is.
4. Restart the server and test with a profile that should match.

## Important

Results show what a student *may* be eligible for. Always verify on the official portal. Every scheme has a `source_url` and `last_verified` date; re-check them before the demo.
