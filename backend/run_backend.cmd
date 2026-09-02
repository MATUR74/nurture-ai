@echo off
cd /d D:\AI\nurture-ai\backend
set HF_HOME=D:\AI\nurture-ai\.hfcache
set TRANSFORMERS_CACHE=D:\AI\nurture-ai\.hfcache
set HUGGINGFACE_HUB_CACHE=D:\AI\nurture-ai\.hfcache
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
