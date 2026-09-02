"use client";

import type { Mood } from "@/lib/types";

interface MoodRadarProps {
  mood: Mood;
  label?: string;
}

const LABELS: Record<string, string> = {
  calm: "Спокойствие",
  happy: "Тепло",
  stressed: "Напряжение",
  exhausted: "Усталость",
};

/** Signature-элемент: тёплый «радар» настроения родителя. Плавно меняет акцент. */
export default function MoodRadar({ mood, label }: MoodRadarProps) {
  const moodLabel = label ?? LABELS[mood.toLowerCase()] ?? "Настроение";
  return (
    <div className="flex items-center gap-3 rounded-full bg-surface px-4 py-2 shadow-soft">
      <div className="relative h-4 w-4">
        <span className="absolute inset-0 rounded-full bg-accent/25 animate-pulse" />
        <span className="absolute inset-1 rounded-full bg-accent" />
      </div>
      <span className="text-sm font-medium text-inkSoft">{moodLabel}</span>
    </div>
  );
}
