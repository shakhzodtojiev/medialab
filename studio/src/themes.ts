export interface MotionTheme {
  name: string;
  bgGradient: string;
  orbPrimary: string;
  orbSecondary: string;
  gridColor: string;
  cardBg: string;
  cardBorder: string;
  textPrimary: string;
  textMuted: string;
  accentPrimary: string;
  accentSecondary: string;
  accentGold: string;
  accentSuccess: string;
  accentDanger: string;
}

export const MOTION_THEMES: Record<string, MotionTheme> = {
  midnight: {
    name: "midnight",
    bgGradient: "radial-gradient(circle at 50% 35%, #131f40 0%, #091022 60%, #050814 100%)",
    orbPrimary: "rgba(56,189,248,0.13)",
    orbSecondary: "rgba(167,139,250,0.11)",
    gridColor: "rgba(148, 163, 184, 0.28)",
    cardBg: "rgba(11, 18, 38, 0.94)",
    cardBorder: "rgba(78, 114, 184, 0.55)",
    textPrimary: "#f8fafc",
    textMuted: "#cbd5e1",
    accentPrimary: "#38bdf8",
    accentSecondary: "#a78bfa",
    accentGold: "#fbbf24",
    accentSuccess: "#34d399",
    accentDanger: "#f87171",
  },
  obsidian: {
    name: "obsidian",
    bgGradient: "radial-gradient(circle at 50% 35%, #1f2230 0%, #10121a 62%, #090a0f 100%)",
    orbPrimary: "rgba(251,191,36,0.12)",
    orbSecondary: "rgba(56,189,248,0.10)",
    gridColor: "rgba(255, 255, 255, 0.16)",
    cardBg: "rgba(22, 25, 36, 0.95)",
    cardBorder: "rgba(120, 130, 165, 0.45)",
    textPrimary: "#fafafa",
    textMuted: "#cbd5e1",
    accentPrimary: "#fbbf24",
    accentSecondary: "#38bdf8",
    accentGold: "#f59e0b",
    accentSuccess: "#4ade80",
    accentDanger: "#f87171",
  },
  emerald: {
    name: "emerald",
    bgGradient: "radial-gradient(circle at 50% 35%, #0c2c2a 0%, #061817 62%, #030c0c 100%)",
    orbPrimary: "rgba(52,211,153,0.13)",
    orbSecondary: "rgba(34,211,238,0.10)",
    gridColor: "rgba(94, 234, 212, 0.18)",
    cardBg: "rgba(8, 28, 28, 0.94)",
    cardBorder: "rgba(45, 212, 191, 0.42)",
    textPrimary: "#f0fdfa",
    textMuted: "#a7f3d0",
    accentPrimary: "#34d399",
    accentSecondary: "#22d3ee",
    accentGold: "#fbbf24",
    accentSuccess: "#4ade80",
    accentDanger: "#fb7185",
  },
  crimson: {
    name: "crimson",
    bgGradient: "radial-gradient(circle at 50% 35%, #2b1322 0%, #150912 62%, #090408 100%)",
    orbPrimary: "rgba(251,113,133,0.13)",
    orbSecondary: "rgba(251,191,36,0.10)",
    gridColor: "rgba(253, 164, 175, 0.18)",
    cardBg: "rgba(26, 12, 22, 0.94)",
    cardBorder: "rgba(251, 113, 133, 0.42)",
    textPrimary: "#fff1f2",
    textMuted: "#fecdd3",
    accentPrimary: "#fb7185",
    accentSecondary: "#fbbf24",
    accentGold: "#f59e0b",
    accentSuccess: "#34d399",
    accentDanger: "#ef4444",
  },
};

export const resolveTheme = (name?: string): MotionTheme =>
  MOTION_THEMES[(name || "midnight").toLowerCase()] || MOTION_THEMES.midnight;
