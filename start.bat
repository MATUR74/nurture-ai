@echo off
chcp 65001 >nul
title NurtureAI - запуск
echo ============================================
echo   NurtureAI - "Хранитель родительского спокойствия"
echo ============================================
echo.

REM ==== Настройки окружения для Whisper (диск D) ====
set "HF_HOME=D:\AI\nurture-ai\.hfcache"
set "TRANSFORMERS_CACHE=D:\AI\nurture-ai\.hfcache"
set "HUGGINGFACE_HUB_CACHE=D:\AI\nurture-ai\.hfcache"

REM ==== 1. Backend (порт 8000) ====
echo [1/3] Запускаю backend (порт 8000)...
cd /d "D:\AI\nurture-ai\backend"
start "NurtureAI Backend" cmd /k ".venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

REM ==== 2. Frontend (порт 3000) ====
echo [2/3] Запускаю frontend (порт 3000)...
cd /d "D:\AI\nurture-ai\frontend"
start "NurtureAI Frontend" cmd /k "npm run dev"

REM ==== 3. Ждём и открываем начальную страницу ====
echo [3/3] Ждём готовности серверов (бэкенд прогревает Whisper ~60 сек)...
timeout /t 65 /nobreak >nul
start "" http://localhost:3000

echo.
echo ============================================
echo   Готово! Приложение открыто на начальной странице
echo   Backend:  http://localhost:8000
echo   Frontend: http://localhost:3000
echo   (закрыть оба окна с серверами = остановить приложение)
echo ============================================
pause
