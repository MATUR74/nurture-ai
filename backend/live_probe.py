"""Живой тест связки OpenAI-клиента с Cloud.ru (base_url + model).

Использует авторизацию через X-Api-Key (проверено: Cloud.ru отвечает 200),
как и боевой клиент в app/llm.py.
"""
import os
from openai import OpenAI

BASE = os.getenv("CLOUDRU_BASE_URL", "https://foundation-models.api.cloud.ru/v1")
MODEL = os.getenv("LLM_MODEL", "deepseek-ai/DeepSeek-V4-Flash")


def _read_key():
    # берём ключ из .env так же, как приложение
    try:
        raw = open(".env", "r", encoding="utf-8").read()
        for line in raw.splitlines():
            if line.strip().startswith("CLOUDRU_API_KEY"):
                return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return os.getenv("API_KEY", "")


def main():
    key = _read_key()
    if not key:
        print("Ключ не найден. Укажите CLOUDRU_API_KEY в backend/.env")
        return

    client = OpenAI(api_key=key, base_url=BASE, default_headers={"X-Api-Key": key})
    try:
        resp = client.chat.completions.create(
            model=MODEL,
            max_tokens=50,
            temperature=0.5,
            messages=[{"role": "user", "content": "Ответь одной фразой: как дела?"}],
        )
        print("OK model:", resp.choices[0].message.content)
    except Exception as e:  # noqa: BLE001
        print(f"CALL FAILED: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()