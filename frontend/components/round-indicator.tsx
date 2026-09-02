interface RoundIndicatorProps {
  currentRound: number;
  totalRounds: number;
  answeredCount?: number;
}

const TOTAL_QUESTIONS = 9;

export default function RoundIndicator({
  currentRound,
  totalRounds,
  answeredCount,
}: RoundIndicatorProps) {
  const answered = Math.min(answeredCount ?? 0, TOTAL_QUESTIONS);
  // Прогресс отражает фактические ответы (0 из 9 в начале), а не номер раунда
  const pct = (answered / TOTAL_QUESTIONS) * 100;
  return (
    <div className="mb-6">
      <div className="mb-2 flex items-center justify-between text-sm">
        <span className="font-display font-bold text-ink">
          Раунд {currentRound} из {totalRounds}
        </span>
        <span className="text-inkSoft">
          Ответ {answered} из {TOTAL_QUESTIONS} · {Math.round(pct)}%
        </span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-[#e2d3b8]">
        <div
          className="h-full rounded-full bg-accent transition-all duration-500"
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}
