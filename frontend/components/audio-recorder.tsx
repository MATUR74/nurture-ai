"use client";

import { useEffect, useRef, useState } from "react";
import { transcribeAudio, IS_DEMO } from "@/lib/api";
import type { RecorderStatus } from "@/lib/types";

interface AudioRecorderProps {
  onTranscribed: (text: string) => void;
  disabled?: boolean;
}

export default function AudioRecorder({
  onTranscribed,
  disabled,
}: AudioRecorderProps) {
  const [status, setStatus] = useState<RecorderStatus>("idle");
  const [seconds, setSeconds] = useState(0);
  const [demoText, setDemoText] = useState("");
  const [errorText, setErrorText] = useState<string | null>(null);
  const mediaRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const stopTimer = () => {
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
  };

  const cleanup = () => {
    stopTimer();
    setSeconds(0);
  };

  useEffect(() => () => cleanup(), []);

  const startRecording = async () => {
    setErrorText(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      mediaRef.current = recorder;
      chunksRef.current = [];

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };

      recorder.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        cleanup();
        const blob = new Blob(chunksRef.current, {
          type: recorder.mimeType || "audio/webm",
        });
        if (blob.size === 0) {
          setErrorText("Запись пустая — микрофон не захватил звук. Проверь устройство ввода в Windows.");
          setStatus("error");
          return;
        }
        setStatus("transcribing");
        try {
          const text = await transcribeAudio(blob);
          setStatus("done");
          onTranscribed(text);
        } catch {
          setErrorText("Не удалось распознать аудио. Проверь, что бэкенд запущен.");
          setStatus("error");
        }
      };

      recorder.start();
      setStatus("recording");
      setSeconds(0);
      timerRef.current = setInterval(() => setSeconds((s) => s + 1), 1000);
    } catch (e) {
      const err = e as DOMException;
      const reason =
        err?.name === "NotAllowedError"
          ? "Доступ к микрофону запрещён. Разреши его в адресной строке (иконка замка) и попробуй снова."
          : err?.name === "NotFoundError"
            ? "Микрофон не найден. Проверь подключение и устройство по умолчанию в Windows."
            : `Ошибка микрофона: ${err?.name || "unknown"} — ${err?.message || ""}`;
      setErrorText(reason);
      setStatus("error");
    }
  };

  const stopRecording = () => {
    mediaRef.current?.stop();
  };

  const recording = status === "recording";
  const busy = recording || status === "transcribing";

  // ===== ДЕМО-РЕЖИМ: текстовый ввод вместо микрофона =====
  if (IS_DEMO) {
    return (
      <div className="w-full">
        <textarea
          value={demoText}
          onChange={(e) => setDemoText(e.target.value)}
          rows={2}
          disabled={disabled}
          placeholder="Введите ответ текстом (демо, без микрофона)…"
          className="w-full rounded-xl border border-[#e2d3b8] bg-canvas p-3 text-sm text-ink outline-none focus:border-accent disabled:opacity-50"
        />
        <button
          type="button"
          disabled={disabled || !demoText.trim()}
          onClick={() => {
            if (demoText.trim()) {
              onTranscribed(demoText.trim());
              setDemoText("");
            }
          }}
          className="mt-2 inline-flex items-center gap-2 rounded-full bg-accent px-5 py-2.5 font-display text-sm font-semibold text-white shadow-soft transition hover:opacity-90 disabled:opacity-50"
        >
          <EditIcon />
          Ответить (демо)
        </button>
      </div>
    );
  }

  return (
    <div className="flex items-center gap-3">
      {status === "transcribing" ? (
        <div className="w-full">
          <div className="mb-2 flex items-center gap-2 text-sm text-inkSoft">
            <span
              aria-hidden
              className="h-4 w-4 animate-spin rounded-full border-2 border-accent/30 border-t-accent"
            />
            Распознавание голоса…
          </div>
          {/* Скелетон «скоро появится текст» */}
          <div className="space-y-2" aria-hidden>
            <div className="skeleton-shimmer h-3 w-full" />
            <div className="skeleton-shimmer h-3 w-5/6" />
            <div className="skeleton-shimmer h-3 w-2/3" />
          </div>
        </div>
      ) : (
        <div className="w-full">
          <button
            type="button"
            disabled={disabled}
            onClick={recording ? stopRecording : startRecording}
            className={`inline-flex items-center gap-2 rounded-full px-5 py-2.5 font-display text-sm font-semibold transition
              ${
                recording
                  ? "bg-[#a8542f] text-white shadow-lift"
                  : "bg-accent text-white shadow-soft hover:opacity-90"
              }
              disabled:opacity-50`}
          >
            {recording ? (
              <>
                <span className="h-3 w-3 rounded-full bg-white animate-pulse" />
                Остановить · {seconds}с
              </>
            ) : (
              <>
                <MicIcon />
                Записать ответ
              </>
            )}
          </button>
          {status === "error" && errorText && (
            <p
              role="alert"
              className="mt-2 rounded-xl bg-[#fbe9e0] px-3 py-2 text-sm text-[#8a3d1f]"
            >
              {errorText}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

function MicIcon() {
  return (
    <svg
      width="16"
      height="16"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
      <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
      <line x1="12" y1="19" x2="12" y2="22" />
    </svg>
  );
}

function EditIcon() {
  return (
    <svg
      width="15"
      height="15"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="M12 20h9" />
      <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z" />
    </svg>
  );
}
