export type Mood = "calm" | "stressed" | "exhausted" | "happy" | string;

export interface QA {
  question: string;
  answer: string;
}

export interface AnalyzeResult {
  round: number;
  parent_mood: Mood;
  questions?: string[] | null;
  final_markdown?: string | null;
  fairy_tale?: string | null;
}

export type RecorderStatus =
  | "idle"
  | "recording"
  | "transcribing"
  | "done"
  | "error";
