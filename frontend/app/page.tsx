import Link from "next/link";

export default function LandingPage() {
  return (
    <main className="min-h-screen">
      <section className="mx-auto flex min-h-screen max-w-4xl flex-col items-center justify-center px-6 py-16 text-center">
        <p className="mb-4 inline-flex items-center gap-2 rounded-full bg-accent-soft px-4 py-1.5 text-sm font-semibold text-accent">
          <span className="h-2 w-2 rounded-full bg-accent" />
          Хранитель родительского спокойствия
        </p>
        <h1 className="max-w-2xl font-display text-4xl font-extrabold leading-tight text-ink sm:text-5xl">
          Доверительный разговор о&nbsp;воспитании
        </h1>
        <p className="mt-5 max-w-xl text-lg leading-relaxed text-inkSoft">
          Наговорите о том, что вас тревожит. Эмпатичный хранитель выслушает,
          задаст уточняющие вопросы и поможет составить план — вместе с
          терапевтической сказкой для ребёнка.
        </p>

        <div className="mt-10 w-full max-w-md rounded-2xl bg-surface p-6 text-left shadow-soft">
          <h2 className="mb-4 font-display font-bold text-ink">Как это работает</h2>
          <ul className="space-y-3 text-sm text-inkSoft">
            <li className="flex items-start gap-2">
              <span className="mt-0.5 text-accent">●</span> Отвечаете голосом — всего 9 вопросов в 3 раундах
            </li>
            <li className="flex items-start gap-2">
              <span className="mt-0.5 text-accent">●</span> Текст ответа появляется сразу под вопросом
            </li>
            <li className="flex items-start gap-2">
              <span className="mt-0.5 text-accent">●</span> В конце — план на неделю и сказка на ночь
            </li>
            <li className="flex items-start gap-2">
              <span className="mt-0.5 text-accent">●</span> ~5 минут, всё конфиденциально
            </li>
          </ul>
        </div>

        <Link
          href="/session"
          className="mt-8 rounded-full bg-accent px-8 py-4 font-display text-lg font-bold text-white shadow-lift transition hover:opacity-90"
        >
          Начать сессию →
        </Link>
      </section>
    </main>
  );
}
