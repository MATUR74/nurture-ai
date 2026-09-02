import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Дизайн-токены через CSS-переменные (позволяют плавно менять палитру по parent_mood)
        canvas: "var(--c-canvas)",
        surface: "var(--c-surface)",
        ink: "var(--c-ink)",
        inkSoft: "var(--c-ink-soft)",
        accent: "var(--c-accent)",
        accentSoft: "var(--c-accent-soft)",
        calm: "var(--c-calm)",
        calmSoft: "var(--c-calm-soft)",
      },
      fontFamily: {
        display: ["var(--font-display)", "system-ui", "sans-serif"],
        body: ["var(--font-body)", "system-ui", "sans-serif"],
      },
      boxShadow: {
        soft: "0 6px 24px -8px rgba(74, 59, 46, 0.12)",
        lift: "0 14px 40px -12px rgba(74, 59, 46, 0.18)",
      },
      borderRadius: {
        "2xl": "1.25rem",
        "3xl": "1.75rem",
      },
      keyframes: {
        breathe: {
          "0%, 100%": { transform: "scale(1)", opacity: "0.55" },
          "50%": { transform: "scale(1.6)", opacity: "0.9" },
        },
        breathering: {
          "0%, 100%": { transform: "scale(1)" },
          "50%": { transform: "scale(1.8)" },
        },
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
        strip: {
          "0%, 100%": { opacity: "0.5" },
          "50%": { opacity: "1" },
        },
      },
      animation: {
        breathe: "breathe 8s ease-in-out infinite",
        breatheRing: "breathering 8s ease-in-out infinite",
        shimmer: "shimmer 1.6s linear infinite",
        strip: "strip 1.2s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};

export default config;
