# 🚀 Деплой бэкенда (Whisper + DeepSeek) на Hugging Face Spaces

Бэкенд уезжает на HF Spaces (Docker SDK), фронтенд остаётся локальным (без Vercel).
На HF **ffmpeg ставится в Dockerfile** — там и происходит конвертация webm→wav.

---

## 0. Подготовка (локально)
- Установлен `huggingface_hub[cli]` (мы добавили).
- Созданы `Dockerfile` и `.dockerignore` в `backend/`.

## 1. Логин в HF
```bash
huggingface-cli login
# вставите ваш HF-токен (read/write), или
$env:HF_TOKEN="hf_..."

## 2. Создать Space (Docker SDK)
```bash
huggingface-cli repo create nurtureai-backend --repo-type space --space-sdk docker
# или с конкретным юзером:
#   huggingface-cli repo create <username>/nurtureai-backend --repo-type space --space-sdk docker
```

## 3. Загрузить файлы бэкенда в Space
Из папки `backend/` загружаем: `Dockerfile`, `app/`, `data/`, `requirements.txt`.
```bash
cd backend
huggingface-cli upload <username>/nurtureai-backend . --repo-type space \
  --include "Dockerfile" "app/*" "data/*" "requirements.txt"
```

> `.dockerignore` и `.env` исключаются — секреты не уезжают!

## 4. Добавить secrets в Space (настройки Space → Settings → Secrets)
| Ключ | Значение |
|------|----------|
| `CLOUDRU_API_KEY` | ваш ключ Cloud.ru |
| `CLOUDRU_BASE_URL` | `https://foundation-models.api.cloud.ru/v1` |
| `LLM_MODEL` | `deepseek-ai/DeepSeek-V4-Flash` |
| `ENVIRONMENT` | `production` |

> Как вариант (Node/Python compatible добавление):
> ```python
> from huggingface_hub import HfApi
> api = HfApi()
> api.add_space_secret("username/nurtureai-backend", "CLOUDRU_API_KEY", "ваш_ключ")
> ```

## 5. Дождаться сборки
- Space соберёт Docker (скачает зависимости + Whisper). Первый запуск ~3–7 мин.
- По завершении — URL: `https://<username>-nurtureai-backend.hf.space`.

## 6. Проверить health
Открыть в браузере:
```
https://<username>-nurtureai-backend.hf.space/health
# => {"status":"ok"}
```

## 7. Подключить фронтенд
В `frontend/.env.local`:
```
NEXT_PUBLIC_API_URL=https://<username>-nurtureai-backend.hf.space
```
Запустить фронт локально (`npm run dev`) и прогнать E2E 3×3.

---

## ⚠️ Важные заметки
- **Порт 7860** — стандарт для HF Spaces (задан в Dockerfile).
- **ffmpeg** ставится в Dockerfile (`apt-get install ffmpeg libsndfile1`).
- **Whisper предзагружен** при сборке (быстрее холодный старт).
- **CPU** — HF free tier CPU-only: транскрипция `whisper-small` занимает несколько секунд.
- Если CORS фронт в HF не проходит — расширить `ALLOWED_ORIGINS` в секретах Space (например, на локальный порт фронта).