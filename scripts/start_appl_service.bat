@echo off
TITLE APPL Offline AI Document Assistant & DPR Watchdog
cd /d "%~dp0\.."

echo =========================================================================
echo    AMARBHAW POWER PRIVATE LIMITED (APPL) - OFFLINE AI INDUSTRIAL ENGINE
echo =========================================================================
echo [1/3] Checking Database and Seed Data...
python scripts/init_db.py

echo [2/3] Checking Document Ingestion & FAISS Vector Index...
python scripts/ingest_samples.py

echo [3/3] Starting APPL Offline Server on 0.0.0.0:8000 (LAN Accessible)...
start http://localhost:8000
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000
pause
