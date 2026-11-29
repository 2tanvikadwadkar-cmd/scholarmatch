#!/usr/bin/env bash
# Start ScholarMatch on Mac, Linux or GitHub Codespaces:   bash run.sh
set -e
cd "$(dirname "$0")"
python3 database/seed.py
cd backend
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
