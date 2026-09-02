"use client";

/** Тонкая анимированная полоса по верхнему краю окна — «стрип» загрузки. */
export default function TopProgress({ active }: { active: boolean }) {
  if (!active) return null;
  return (
    <div className="top-progress-strip" aria-hidden>
      <span />
    </div>
  );
}