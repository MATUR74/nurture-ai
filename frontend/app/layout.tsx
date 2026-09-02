import type { Metadata } from "next";
import { Nunito, Inter } from "next/font/google";
import "./globals.css";

const fontDisplay = Nunito({
  subsets: ["latin", "cyrillic"],
  variable: "--font-display",
  weight: ["600", "700", "800"],
});

const fontBody = Inter({
  subsets: ["latin", "cyrillic"],
  variable: "--font-body",
  weight: ["400", "500", "600"],
});

export const metadata: Metadata = {
  title: "NurtureAI — доверительный разговор о воспитании",
  description:
    "Поговорите голосом с хранителем родительского спокойствия и получите план действий и терапевтическую сказку для ребёнка.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="ru" className={`${fontDisplay.variable} ${fontBody.variable}`}>
      <body>{children}</body>
    </html>
  );
}
