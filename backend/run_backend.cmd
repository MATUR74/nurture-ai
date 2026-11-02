@echo off
cd /d "%~dp0"
set "HF_HOME=%~dp0.hfcache"
set "TRANSFORMERS_CACHE=%~dp0.hfcache"
set "HUGGINGFACE_HUB_CACHE=%~dp0.hfcache"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
