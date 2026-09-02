"use client";

import { useState } from "react";
import AudioRecorder from "./audio-recorder";

interface QuestionCardProps {
  question: string;
  index: number;
  locked?: boolean;
  onAnswer: (text: string) => void;
}

export default function QuestionCard({
  question,
  index,
  locked,
  onAnswer,
}: QuestionCardProps) {
  const [answer, setAnswer] = useState("");
  const [editing, setEditing] = useState(false);

  const handleTranscribed = (text: string) => {
    setAnswer(text);
    setEditing(false);
    onAnswer(text);
  };

  return (
    <div
      className="rounded-2xl border border-[#e2d3b8] bg-surface p-6 shadow-soft transition"
      aria-live="polite"
    >
      <div className="mb-3 flex items-baseline gap-2">
        <span className="font-display text-xs font-bold uppercase tracking-wider text-accent">
          Вопрос {index}
        </span>
      </div>
      <h3 className="mb-4 font-display text-lg font-bold leading-snug text-ink">
        {question}
      </h3>

      <AudioRecorder onTranscribed={handleTranscribed} disabled={locked} />

      {editing ? (
        <div className="mt-4">
          <textarea
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            rows={3}
            className="w-full rounded-xl border border-[#e2d3b8] bg-canvas p-3 text-sm text-ink outline-none focus:border-accent"
          />
          <div className="mt-2 flex gap-2">
            <button
              type="button"
              onClick={() => {
                const clean = answer.trim();
                if (!clean) return;
                setAnswer(clean);
                setEditing(false);
                onAnswer(clean);
              }}
              disabled={!answer.trim()}
              className="rounded-full bg-accent px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
            >
              Сохранить
            </button>
            <button
              type="button"
              onClick={() => setEditing(false)}
              className="rounded-full border border-[#e2d3b8] px-4 py-2 text-sm text-inkSoft"
            >
              Отмена
            </button>
          </div>
        </div>
      ) : (
        answer && (
          <div className="mt-4 rounded-xl bg-accent-soft p-3">
            <p className="text-sm leading-relaxed text-ink">{answer}</p>
            <button
              type="button"
              onClick={() => setEditing(true)}
              className="mt-2 text-xs font-semibold text-accent hover:underline"
            >
              Изменить текст
            </button>
          </div>
        )
      )}
    </div>
  );
}
