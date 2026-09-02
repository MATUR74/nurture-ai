"use client";

import { useEffect, useState } from "react";

/** SOS-виджет: анимация глубокого дыхания ~30 сек перед следующим вопросом. */
export default function SosBreathing({ onDone }: { onDone?: () => void }) {
  const [count, setCount] = useState(30);

  useEffect(() => {
    if (count <= 0) {
      onDone?.();
      return;
    }
    const t = setTimeout(() => setCount((c) => c - 1), 1000);
    return () => clearTimeout(t);
  }, [count, onDone]);

  const phase = count % 6 < 3 ? "Вдох" : "Выдох";

  return (
    <div className="flex flex-col items-center gap-4 rounded-3xl bg-calm-soft p-8 text-center shadow-soft">
      <p className="font-display text-sm font-semibold uppercase tracking-wider text-calm">
        Побудьте с собой
      </p>
      <div className="relative flex h-40 w-40 items-center justify-center">
        <span className="breathe-calm breathe-ring absolute h-28 w-28 rounded-full" />
        <span className="breathe-calm breathe-core absolute inset-6 rounded-full" />
        <span className="relative flex h-20 w-20 items-center justify-center rounded-full bg-calm text-white">
          <span className="font-display text-2xl font-extrabold">{count}</span>
        </span>
      </div>
      <p className="font-display text-xl font-bold text-ink">{phase}</p>
      <p className="max-w-xs text-sm text-inkSoft">
        Дышите вместе с кругом. Когда будете готовы, продолжим.
      </p>
      <button
        type="button"
        onClick={onDone}
        className="mt-2 rounded-full bg-calm px-5 py-2 text-sm font-semibold text-white hover:opacity-90"
      >
        Я готов(а), дальше
      </button>
    </div>
  );
}
