"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import ResultsView from "@/components/results-view";

interface FinalPayload {
  final_markdown: string;
  fairy_tale?: string | null;
}

export default function ResultsPage() {
  const router = useRouter();
  const [payload, setPayload] = useState<FinalPayload | null>(null);

  useEffect(() => {
    const raw = sessionStorage.getItem("nurtureai_final");
    if (raw) {
      try {
        setPayload(JSON.parse(raw));
      } catch {
        router.replace("/session");
      }
    } else {
      router.replace("/session");
    }
  }, [router]);

  if (!payload) {
    return (
      <main className="flex min-h-screen items-center justify-center text-inkSoft">
        Загружаем отчёт…
      </main>
    );
  }

  const reset = () => {
    sessionStorage.removeItem("nurtureai_final");
    router.push("/session");
  };

  return (
    <main className="min-h-screen py-12">
      <ResultsView
        markdown={payload.final_markdown}
        fairyTale={payload.fairy_tale}
        onReset={reset}
      />
    </main>
  );
}
