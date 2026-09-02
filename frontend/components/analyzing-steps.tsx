"use client";

import { useEffect, useState } from "react";

const ROUND_STEPS = [
  "Анализируем ваши ответы…",
  "Ищем полезные материалы…",
  "Готовим следующие вопросы…",
];

const FINAL_STEPS = [
  "Анализируем ваши ответы…",
  "Ищем полезные материалы…",
  "Собираем ваш отчёт…",
];

/**
 * Шаги «думающего» хранителя: последовательно подчёркиваем активный шаг,
 * отмеченные галочками завершённые. Заполняет паузу, пока LLM обрабатывает.
 * В финальном режиме (после 3-го раунда) показывает «Собираем ваш отчёт…»
 * и живой дышащий круг, чтобы ожидание не было скучным.
 */
export default function AnalyzingSteps({
  onDone,
  final = false,
}: {
  onDone?: () => void;
  final?: boolean;
}) {
  const STEPS = final ? FINAL_STEPS : ROUND_STEPS;
  const [active, setActive] = useState(0);

  useEffect(() => {
    if (active >= STEPS.length) {
      onDone?.();
      return;
    }
    const t = setTimeout(() => setActive((a) => a + 1), 900);
    return () => clearTimeout(t);
  }, [active, onDone, STEPS.length]);

  return (
    <div className="flex flex-col items-center gap-2 rounded-2xl bg-surface p-6 shadow-soft">
      {STEPS.map((step, i) => {
        const isDone = i < active;
        const isActive = i === active;
        return (
          <div key={step} className="flex w-full max-w-xs items-center gap-3">
            <span
              className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-xs font-bold transition
                ${isDone ? "bg-accent text-white" : isActive ? "bg-accent-soft text-accent" : "bg-canvas text-inkSoft"}`}
            >
              {isDone ? "✓" : i + 1}
            </span>
            <span
              className={`text-sm transition ${
                isActive ? "font-semibold text-ink" : "text-inkSoft"
              }`}
            >
              {step}
            </span>
          </div>
        );
      })}
      {/* Живой «дышащий» круг + бьющееся сердце: анимация ожидания.
          Контейнер уменьшен и с отступами, чтобы круг при увеличении не залезал на текст */}
      <div className="my-4 flex h-16 w-16 items-center justify-center">
        <span className="breathe-ring absolute h-16 w-16 rounded-full" />
        <span className="breathe-core absolute h-11 w-11 rounded-full" />
        <span className="breathe-heart relative text-2xl" aria-hidden>
          🧡
        </span>
      </div>
      <p className="mt-1 text-xs text-inkSoft">
        {final
          ? "Хранитель внимательно читает вашу историю"
          : "Хранитель думает, не закрывайте страницу"}
      </p>
    </div>
  );
}