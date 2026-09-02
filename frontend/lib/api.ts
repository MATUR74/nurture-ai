import type { AnalyzeResult } from "./types";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// Демо-режим: если NEXT_PUBLIC_DEMO=1, запись заменяется на текстовый ввод,
// чтобы прогнать сценарий без микрофона. Код реальной записи не удаляется.
export const IS_DEMO = process.env.NEXT_PUBLIC_DEMO === "1";

export async function transcribeAudio(blob: Blob): Promise<string> {
  const form = new FormData();
  form.append("audio_file", blob, "answer.webm");

  const res = await fetch(`${API_URL}/api/transcribe`, {
    method: "POST",
    body: form,
  });

  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`Ошибка транскрибации: ${detail}`);
  }
  const data = await res.json();
  return data.text as string;
}

export async function analyze(
  round: number,
  history: { question: string; answer: string }[]
): Promise<AnalyzeResult> {
  const res = await fetch(`${API_URL}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ round, history }),
  });

  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`Ошибка анализа: ${detail}`);
  }
  return (await res.json()) as AnalyzeResult;
}

export { API_URL };
