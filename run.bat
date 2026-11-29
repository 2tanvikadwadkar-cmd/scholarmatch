@echo off
REM Start ScholarMatch on Windows: double-click this file, or type run.bat in the terminal.
cd /d "%~dp0"
python database\seed.py || goto :error
cd backend
python -m uvicorn app.main:app --reload --port 8000
goto :eof

:error
echo.
echo Something went wrong. Read the message above, fix schemes.json, and try again.
pause
