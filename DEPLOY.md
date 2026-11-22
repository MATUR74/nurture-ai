# 🚀 Развёртывание NurtureAI — три варианта

**Дайджест:** проект состоит из двух частей —
- **Backend**: FastAPI + Whisper (транскрибация) + DeepSeek (Cloud.ru) — здесь живёт ffmpeg и ML-нагрузка.
- **Frontend**: Next.js 15 (запускается локально, без Vercel).

Ниже — **три способа запустить backend**: на своём **VPS** (рекомендуемый проды), на **Hugging Face** (когда доступен PRO/бесплатный Docker) и **локально на Windows** (без затрат, но аккуратно с диском).

> 🎓 **Идея:** механизмы вроде HF удобны «до поры до времени» — платформы меняют условия (например, Docker Spaces стали платными). Поэтому VPS — самый независимый путь.

---

## Часть 0. Общие настройки (для всех вариантов)

Все секреты/конфиг задаются **переменными окружения** (приоритет над `.env`):

| Переменная | Значение |
|------------|----------|
| `CLOUDRU_API_KEY` | ключ Cloud.ru |
| `CLOUDRU_BASE_URL` | `https://foundation-models.api.cloud.ru/v1` |
| `LLM_MODEL` | `deepseek-ai/DeepSeek-V4-Flash` |
| `WHISPER_MODEL` | `openai/whisper-small` |
| `ENVIRONMENT` | `development` / `production` |
| `ALLOWED_ORIGINS` | через запятую (например `http://localhost:3000,https://site.ru`) |
| `HF_HOME` | куда кэшировать Whisper (несистемный диск) |

---

## 🖥️ Вариант 1. VPS (рекомендуется для прода)
Полный контроль, не зависит от прихотей бесплатных платформ.

### 1. Установить Docker на VPS
```bash
# Debian/Ubuntu
curl -fsSL https://get.docker.com -o get-docker.sh && sh get-docker.sh
sudo usermod -aG docker $USER
```

### 2. Перенести backend на VPS
```bash
# с локальной машины (из папки backend/):
cd backend
rsync -av --exclude='.venv' --exclude='__pycache__' --exclude='.env' ./ user@SERVER:/opt/nurtureai/
```

### 3. Собрать и запустить (на VPS)
```bash
cd /opt/nurtureai
docker build -t nurtureai-backend .
docker run -d --name nurtureai \
  -p 7860:7860 \
  -e CLOUDRU_API_KEY=ваш_ключ \
  -e CLOUDRU_BASE_URL=https://foundation-models.api.cloud.ru/v1 \
  -e LLM_MODEL=deepseek-ai/DeepSeek-V4-Flash \
  -e ENVIRONMENT=production \
  -e ALLOWED_ORIGINS=https://ваш_домен \
  -v nurtureai_data:/app/hfcache \
  nurtureai-backend
```
> Логи: `docker logs -f nurtureai` · Перезапуск: `docker restart nurtureai`.

### 4. Доступ
Бэкенд на `http://VPS_IP:7860`, health: `http://VPS_IP:7860/health`.
Перед этим «продом» желательно reverse-proxy (nginx/Caddy) с TLS — но это уже для robustness.

---

## ☁️ Вариант 2. Hugging Face Spaces (когда доступен Docker/PRO)

> Актуально на момент написания: Docker/Gradio Spaces на `cpu-basic` **требуют подписки PRO**.
> Статику (static Spaces) можно хостить бесплатно, но нам это не подходит (нужен FastAPI).

### Файлы уже готовы: `backend/Dockerfile`, `backend/.dockerignore`.

```bash
huggingface-cli login          # вставить токен (read/write / fine-grained)
huggingface-cli repo create nurtureai-backend --repo-type space --space-sdk docker
cd backend
huggingface-cli upload CryonicsMatur/nurtureai-backend . --repo-type space \
  --include "Dockerfile" "app/*" "data/*" "requirements.txt"
```
Добавить **secrets** в настройках Space (или через `HfApi().add_space_secret`):
`CLOUDRU_API_KEY`, `CLOUDRU_BASE_URL`, `LLM_MODEL`, `ENVIRONMENT`.

URL: `https://<username>-nurtureai-backend.hf.space`.

---

## 💻 Вариант 3. Локально (Windows, без затрат) — для демо/разработки

### Важно про системный диск!
`torch` + Whisper весят несколько ГБ. Чтобы **не загаживать системный диск (C:)**, всё держим на несистемном:

1. **venv** — уже создан в `backend\.venv` (лежит на D через проект).
2. **Кэш Whisper** — перенаправлен на D через переменные в `backend\.env`
   (`HF_HOME=<несистемный диск>\nurture-ai\.hfcache`, `TRANSFORMERS_CACHE=...`).
3. **torch CPU-only** — ставим без CUDA (экономия ~2ГБ).

### Установка (первые запуски)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
# CPU-only torch (экономия места и не трогает C:)
.\.venv\Scripts\pip install torch==2.13.0+cpu --index-url https://download.pytorch.org/whl/cpu
# основные зависимости (кроме torch, чтобы не переустановить поверх)
.\.venv\Scripts\pip install -r requirements.txt
# ffmpeg обязателен для webm->wav (транскрибация голоса):
#   winget install ffmpeg  (или portable-бинарники + добавить в PATH)
#   проверка: ffmpeg -version
```

> ✅ **Уже установлено локально:** torch 2.13.0+cpu, transformers 4.53.0, numpy 1.26.4, soundfile, fastapi, uvicorn, openai. Whisper-модель скачана в кэш D (`~930 МБ`). Backend стартует, `/health` → 200.

> 🎧 **ffmpeg** установлен **portable на несистемный диск** (например, `<несистемный диск>\tools\ffmpeg\bin\ffmpeg.exe`) и прописан в `FFMPEG_PATH` в `.env`. Приложение само добавляет его папку в PATH при старте (`main.py`), НЕ трогая системный PATH и диск C:.

> 🔑 **Проверено:** `/api/analyze` с реальным DeepSeek вернул `ROUND=2, MOOD=stressed, Q_COUNT=3` через запущенный на порту сервер.

### Запуск backend
```powershell
cd backend
copy .env.example .env   # заполнить ключи (можно уже есть)
.\\.venv\Scripts\uvicorn app.main:app --reload --port 8000
```
Health: `http://localhost:8000/health`.

### Запуск frontend (отдельный терминал)
```powershell
cd frontend
npm install
# .env.local: NEXT_PUBLIC_API_URL=http://localhost:8000
copy .env.local.example .env.local
npm run dev
```
Открыть `http://localhost:3000`.

---

## ✅ Чек-лист перед «показом работодателю»

- [ ] Backend отвечает `/health` → `{"status":"ok"}`
- [ ] Fron mente отвечает `/` (лендинг «Хранитель...»)
- [ ] DeepSeek отвечает (проверка: `python live_probe.py`)
- [ ] Транскрибация: записать голос в микрофон → текст под вопросом
- [ ] Полный сценарий 3×3 → итоговый MD + сказка
- [ ] Скрипты для быстрого старта в `README.md`/`DEPLOY.md`

---
*Ссылки: детали ТЗ — `SPEC.md`, структура — `README.md`.*