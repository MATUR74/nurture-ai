"use client";

import { useMemo, type ReactNode } from "react";

interface ResultsViewProps {
  markdown: string;
  fairyTale?: string | null;
  onReset: () => void;
}

/** Инлайн-разметка: **жирный**, *курсив*, _курсив_; одиночные «звёздочки» убираем. */
function renderInline(text: string) {
  const parts: ReactNode[] = [];
  const re = /\*\*([^*]+)\*\*|\*([^*\n]+)\*|_([^_\n]+)_/g;
  let last = 0;
  let m: RegExpExecArray | null;
  let k = 0;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) parts.push(text.slice(last, m.index));
    if (m[1] !== undefined)
      parts.push(
        <strong key={`b${k++}`} className="font-bold text-ink">
          {m[1]}
        </strong>
      );
    else
      parts.push(
        <em key={`i${k++}`} className="italic">
          {m[2] ?? m[3]}
        </em>
      );
    last = re.lastIndex;
  }
  if (last < text.length) parts.push(text.slice(last));
  return parts;
}

/** Простой рендер Markdown без внешних зависимостей (блочные/инлайн правила). */
function renderMarkdown(md: string) {
  const lines = md.split("\n");
  return lines.map((line, i) => {
    const trimmed = line.trim();
    if (trimmed === "---" || trimmed === "***")
      return (
        <hr key={i} className="my-6 border-0 border-t border-[#e2d3b8]" />
      );
    if (trimmed.startsWith("### "))
      return (
        <h3 key={i} className="mt-6 mb-2 font-display text-xl font-bold text-ink">
          {renderInline(trimmed.slice(4))}
        </h3>
      );
    if (trimmed.startsWith("#### "))
      return (
        <h4 key={i} className="mt-5 mb-2 font-display text-base font-bold text-ink">
          {renderInline(trimmed.slice(5))}
        </h4>
      );
    if (trimmed.startsWith("##### "))
      return (
        <h5 key={i} className="mt-4 mb-1 font-display text-sm font-bold text-ink">
          {renderInline(trimmed.slice(6))}
        </h5>
      );
    if (trimmed.startsWith("## "))
      return (
        <h2 key={i} className="mt-8 mb-3 font-display text-2xl font-bold text-ink">
          {renderInline(trimmed.slice(3))}
        </h2>
      );
    if (trimmed.startsWith("# "))
      return (
        <h1 key={i} className="mt-4 mb-3 font-display text-3xl font-extrabold text-ink">
          {renderInline(trimmed.slice(2))}
        </h1>
      );
    if (trimmed.startsWith("- ") || trimmed.startsWith("* "))
      return (
        <li key={i} className="ml-4 list-disc text-ink/90">
          {renderInline(trimmed.slice(2))}
        </li>
      );
    if (trimmed === "") return <div key={i} className="h-3" />;
    return (
      <p key={i} className="mb-2 leading-relaxed text-ink/90">
        {renderInline(line)}
      </p>
    );
  });
}

export default function ResultsView({
  markdown,
  fairyTale,
  onReset,
}: ResultsViewProps) {
  const blocks = useMemo(
    () => renderMarkdown(markdown || ""),
    [markdown]
  );

  const downloadMd = () => {
    const full = fairyTale
      ? `${markdown}\n\n---\n\n## 📖 Сказка на ночь\n\n${fairyTale}\n`
      : markdown;
    const blob = new Blob([full], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "nurtureai-report.md";
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="fade-slide mx-auto max-w-2xl">
      <div className="rounded-3xl bg-surface p-8 shadow-soft">
        <div className="mb-6 flex items-center gap-2">
          <span className="text-2xl">✅</span>
          <h1 className="font-display text-2xl font-extrabold text-ink">
            Ваш отчёт готов
          </h1>
        </div>
        <div className="prose max-w-none">{blocks}</div>

        {fairyTale && (
          <div className="mt-8 rounded-2xl bg-calm-soft p-6">
            <h2 className="mb-3 font-display text-lg font-bold text-ink">
              📖 Сказка на ночь
            </h2>
            <div className="leading-relaxed text-ink/90 [&_p]:mb-2 [&_h2]:mb-3 [&_h2]:font-display [&_h2]:text-lg [&_h2]:font-bold [&_h3]:mb-2 [&_h3]:font-display [&_h3]:text-base [&_h3]:font-bold [&_h1]:mb-3 [&_h1]:font-display [&_h1]:text-xl [&_h1]:font-bold">
              {renderMarkdown(fairyTale)}
            </div>
          </div>
        )}

        <div className="mt-8 flex flex-wrap gap-3">
          <button
            type="button"
            onClick={downloadMd}
            className="rounded-full bg-accent px-6 py-3 font-display font-semibold text-white shadow-soft hover:opacity-90"
          >
            📥 Скачать .md
          </button>
          <button
            type="button"
            onClick={onReset}
            className="rounded-full border border-[#e2d3b8] px-6 py-3 text-inkSoft hover:text-ink"
          >
            🔄 Начать заново
          </button>
        </div>
      </div>
    </div>
  );
}
