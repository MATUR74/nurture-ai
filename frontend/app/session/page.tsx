"use client";

import { useCallback, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import QuestionCard from "@/components/question-card";
import RoundIndicator from "@/components/round-indicator";
import SosBreathing from "@/components/sos-breathing";
import MoodRadar from "@/components/mood-radar";
import TopProgress from "@/components/top-progress";
import AnalyzingSteps from "@/components/analyzing-steps";
import { analyze } from "@/lib/api";
import type { AnalyzeResult, Mood, QA } from "@/lib/types";

const ROUND1_QUESTIONS = [
  "Расскажите немного о вашем ребенке: сколько ему лет, чем он увлекается и какой у него в целом характер?",
  "С какой главной трудностью в воспитании вы сейчас сталкиваетесь (например: гаджеты, истерики, нежелание учиться, сон)?",
  "Опишите любую недавнюю ситуацию, когда вы чувствовали себя абсолютно счастливым родителем рядом с ним.",
];

const SOS_MOODS = ["stressed", "exhausted"];

export default function SessionPage() {
  const router = useRouter();
  const [round, setRound] = useState(1);
  const [questions, setQuestions] = useState<string[]>(ROUND1_QUESTIONS);
  const [answers, setAnswers] = useState<string[]>(["", "", ""]);
  const [history, setHistory] = useState<QA[]>([]);
  const [mood, setMood] = useState<Mood>("calm");
  const [loading, setLoading] = useState(false);
  const [deciding, setDeciding] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showSos, setShowSos] = useState(false);
  const pendingRef = useRef<AnalyzeResult | null>(null);

  const setAnswer = useCallback(
    (idx: number, text: string) => {
      setAnswers((prev) => {
        const next = [...prev];
        next[idx] = text;
        return next;
      });
    },
    []
  );

  const answeredCount = history.length + answers.filter((a) => a && a.trim().length > 0).length;

  const allAnswered = answers.every((a) => a && a.trim().length > 0);

  const submitRound = async () => {
    if (!allAnswered || loading) return;
    setLoading(true);
    setDeciding(true);
    setError(null);

    // накапливаем ответы текущего раунда в историю
    const newHistory: QA[] = [
      ...history,
      ...questions.map((q, i) => ({ question: q, answer: answers[i].trim() })),
    ];
    setHistory(newHistory);
    // сбрасываем сразу — чтобы счётчик «Ответ N из 9» не считал ответы дважды
    setAnswers(["", "", ""]);

    try {
      const result = await analyze(round, newHistory);
      setMood(result.parent_mood);

      if (result.questions && round < 3) {
        // переходим к следующему раунду
        setRound(round + 1);
        setQuestions(result.questions);
        setAnswers(["", "", ""]);
        if (SOS_MOODS.includes(result.parent_mood.toLowerCase())) {
          pendingRef.current = result;
          setShowSos(true);
        }
      } else {
        // финал
        sessionStorage.setItem(
          "nurtureai_final",
          JSON.stringify({
            round: result.round,
            parent_mood: result.parent_mood,
            final_markdown: result.final_markdown ?? "",
            fairy_tale: result.fairy_tale ?? null,
          })
        );
        router.push("/results");
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Что-то пошло не так");
    } finally {
      setLoading(false);
      setDeciding(false);
    }
  };

  const continueAfterSos = () => {
    setShowSos(false);
    pendingRef.current = null;
  };

  return (
    <main className="min-h-screen">
      <TopProgress active={deciding} />
      <div className="mx-auto max-w-2xl px-6 py-10">
        <header className="mb-8 flex items-center justify-between">
          <span className="font-display text-xl font-extrabold text-ink">
            Nurture<span className="text-accent">AI</span>
          </span>
          <MoodRadar mood={mood} />
        </header>

        <RoundIndicator
          currentRound={round}
          totalRounds={3}
          answeredCount={answeredCount}
        />

        {showSos ? (
          <SosBreathing onDone={continueAfterSos} />
        ) : deciding ? (
          // Пауза «хранитель думает»: шаги + скелетон следующих карточек
          <div className="space-y-4">
            <AnalyzingSteps final={round === 3} />
            {[0, 1, 2].map((n) => (
              <div
                key={n}
                className="rounded-2xl border border-[#e2d3b8] bg-surface p-6 shadow-soft"
              >
                <div className="skeleton-shimmer mb-3 h-4 w-24" />
                <div className="skeleton-shimmer mb-2 h-5 w-3/4" />
                <div className="skeleton-shimmer h-5 w-2/3" />
              </div>
            ))}
          </div>
        ) : (
          <div key={round} className="fade-slide space-y-4">
            {questions.map((q, i) => (
              <QuestionCard
                key={`${round}-${i}`}
                question={q}
                index={round * 3 - 3 + i + 1}
                locked={loading || deciding}
                onAnswer={(text) => setAnswer(i, text)}
              />
            ))}
          </div>
        )}

        {!showSos && !deciding && (
          <div className="mt-8 flex flex-col items-center gap-3">
            {error && (
              <p className="text-sm text-[#9c3d3d]" role="alert">
                {error}
              </p>
            )}
            <button
              type="button"
              disabled={!allAnswered || loading}
              onClick={submitRound}
              className="w-full max-w-xs rounded-full bg-accent px-8 py-4 font-display text-lg font-bold text-white shadow-lift transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading
                ? "Анализируем ваши ответы…"
                : round === 3
                ? "Получить мой отчёт ✨"
                : "Отправить ответы →"}
            </button>
            <p className="text-xs text-inkSoft">
              {allAnswered
                ? "Готово, можно отправлять"
                : "Запишите ответы на все вопросы этого раунда"}
            </p>
          </div>
        )}
      </div>
    </main>
  );
}
