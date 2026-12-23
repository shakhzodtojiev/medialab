/**
 * On-screen script of a film: "cyrillic" (default) or "latin". The pipeline takes it from the video's project
 * (projects/<project>/project.json) and writes it into the props.
 * shots.json writes its own texts in the project's script; `useTx()` turns any Cyrillic default label of a kind into
 * Uzbek Latin when the film is Latin (T and Text3D call it), so one kind serves both scripts.
 * Same rules as src/voice/uzbek_normalizer.cyrillic_to_latin, with typographic marks: o‘ g‘ (U+2018) and ’ (U+2019).
 */
import { createContext, useContext } from "react";
import React from "react";

export type Script = "cyrillic" | "latin";
export const ScriptCtx = createContext<Script>("cyrillic");

const SIMPLE: Record<string, string> = {
  а: "a", б: "b", в: "v", г: "g", д: "d", ж: "j", з: "z", и: "i", й: "y", к: "k", қ: "q", л: "l", м: "m",
  н: "n", о: "o", п: "p", р: "r", с: "s", т: "t", у: "u", ф: "f", х: "x", ҳ: "h", э: "e",
};
const PAIR: Record<string, [string, string]> = {
  ё: ["yo", "Yo"], ю: ["yu", "Yu"], я: ["ya", "Ya"], ш: ["sh", "Sh"], щ: ["sh", "Sh"], ч: ["ch", "Ch"],
};
const VOWELS = new Set("аеёиоуўэюяaeiouy");
const WORD_START = /[\s\-—_"'`«»([{‘“|]/;

const isUp = (c: string) => c !== c.toLowerCase();
const isLetter = (c: string) => c.toLowerCase() !== c.toUpperCase();

export function toLatin(text: string): string {
  if (!/[\u0400-\u04FF]/.test(text)) return text;
  const s = text;
  const out: string[] = [];
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    const low = ch.toLowerCase();
    const up = isUp(ch);
    const prev = i > 0 ? s[i - 1] : "";
    const next = i + 1 < s.length ? s[i + 1] : "";
    const caps = up && ((next !== "" && isLetter(next) && isUp(next)) || ((next === "" || !isLetter(next)) && prev !== "" && isUp(prev)));
    const start = i === 0 || WORD_START.test(prev);
    let rep: string;
    if (low === "е") {
      const y = start || VOWELS.has(prev.toLowerCase());
      rep = y ? (caps ? "YE" : up ? "Ye" : "ye") : up ? "E" : "e";
    } else if (low === "ц") {
      rep = start || prev.toLowerCase() === "к" ? (up ? "S" : "s") : caps ? "TS" : up ? "Ts" : "ts";
    } else if (PAIR[low]) {
      rep = caps ? PAIR[low][0].toUpperCase() : up ? PAIR[low][1] : PAIR[low][0];
    } else if (low === "ў") {
      rep = up ? "O‘" : "o‘";
    } else if (low === "ғ") {
      rep = up ? "G‘" : "g‘";
    } else if (low === "ъ") {
      rep = "ўғ".includes(prev.toLowerCase()) ? "" : "’";
    } else if (low === "ь") {
      rep = "";
    } else if (SIMPLE[low]) {
      rep = up ? SIMPLE[low].toUpperCase() : SIMPLE[low];
    } else {
      rep = ch;
    }
    out.push(rep);
  }
  return out.join("");
}

/** Text converter for the film's script: identity for Cyrillic films, Cyrillic -> Latin for Latin films. */
export function useTx(): (s: string) => string {
  const script = useContext(ScriptCtx);
  return script === "latin" ? toLatin : (s: string) => s;
}

/** Applies `tx` to the plain-string parts of React children (numbers and elements stay as they are). */
export function txChildren(children: React.ReactNode, tx: (s: string) => string): React.ReactNode {
  return React.Children.map(children, (c) => (typeof c === "string" ? tx(c) : c));
}

/** Inline label in the film's script, for raw <text>/<div> that do not go through T: <Tx>УЗИ</Tx>. */
export const Tx: React.FC<{ children: string }> = ({ children }) => React.createElement(React.Fragment, null, useTx()(children));

/** The clinic logo in the film's script (studio/public/brand). */
export const LOGO_FILE: Record<Script, string> = { cyrillic: "brand/logo_cyrillic.png", latin: "brand/logo_latin.png" };
export function useLogo(): string {
  return LOGO_FILE[useContext(ScriptCtx)];
}
