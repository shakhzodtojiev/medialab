/**
 * MedKit pictograms: 37 flat medical icons as SVG (viewBox 0..100), accent-coloured.
 * Ported once from the former Python/PIL drawings; Remotion is now the only place they exist.
 * Use <MedIcon name accent label size />; Python only checks names (src/films/remotion_medkit.py).
 */
import React from "react";
import { FONT_HEAD, mix } from "../theme";

type IconProps = { a: string; label?: string; id: string };

export const MED_ICONS: Record<string, React.FC<IconProps>> = {
  bicycle: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <circle cx={28} cy={62} r={13.5} strokeWidth={3} fill="none" stroke="#1e293b" />
      <polyline points="15,62 41,62" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <polyline points="18.81,52.81 37.19,71.19" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <polyline points="28,49 28,75" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <polyline points="37.19,52.81 18.81,71.19" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <circle cx={72} cy={62} r={13.5} strokeWidth={3} fill="none" stroke="#1e293b" />
      <polyline points="59,62 85,62" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <polyline points="62.81,52.81 81.19,71.19" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <polyline points="72,49 72,75" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <polyline points="81.19,52.81 62.81,71.19" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <polyline points="28,62 46,62 62,40 40,40 28,62" strokeWidth={3.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke={a} />
      <polyline points="46,62 40,40 38,32" strokeWidth={3.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke={a} />
      <polyline points="62,40 72,62" strokeWidth={3.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke={a} />
      <polyline points="62,40 60,30 68,28" strokeWidth={3} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#1e293b" />
      <polyline points="33,32 43,32" strokeWidth={3.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#1e293b" />
    </>
  ),
  bladder_residual: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="50,23 52.65,23.11 55.27,23.44 57.84,23.99 60.33,24.75 62.73,25.72 65,26.88 67.13,28.22 69.09,29.74 70.87,31.41 72.45,33.22 73.81,35.16 74.94,37.2 75.84,39.32 76.48,41.51 76.87,43.75 77,46 76.87,48.45 76.48,50.88 75.84,53.26 74.94,55.57 73.81,57.78 72.45,59.89 70.87,61.86 69.09,63.68 64.75,65.89 60.86,67.98 58.02,69.78 56.15,71.28 55.09,72.46 54.64,73.31 54.56,73.83 50,74 45.44,73.83 45.36,73.31 44.91,72.46 43.85,71.28 41.98,69.78 39.14,67.98 35.25,65.89 30.91,63.68 29.13,61.86 27.55,59.89 26.19,57.78 25.06,55.57 24.16,53.26 23.52,50.88 23.13,48.45 23,46 23.13,43.75 23.52,41.51 24.16,39.32 25.06,37.2 26.19,35.16 27.55,33.22 29.13,31.41 30.91,29.74 32.87,28.22 35,26.88 37.27,25.72 39.67,24.75 42.16,23.99 44.73,23.44 47.35,23.11 50,23" fill="#eea698" />
      <polygon points="50,27.54 52.22,27.63 54.42,27.9 56.58,28.35 58.68,28.98 60.69,29.77 62.6,30.72 64.39,31.82 66.04,33.06 67.53,34.44 68.86,35.92 70,37.51 70.95,39.18 71.7,40.93 72.24,42.72 72.57,44.55 72.68,46.4 72.57,48.41 72.24,50.4 71.7,52.35 70.95,54.25 70,56.06 68.86,57.79 67.53,59.41 66.04,60.9 62.23,62.71 58.77,64.42 56.23,65.9 54.52,67.13 53.53,68.1 53.07,68.8 52.96,69.22 50,69.36 47.04,69.22 46.93,68.8 46.47,68.1 45.48,67.13 43.77,65.9 41.23,64.42 37.77,62.71 33.96,60.9 32.47,59.41 31.14,57.79 30,56.06 29.05,54.25 28.3,52.35 27.76,50.4 27.43,48.41 27.32,46.4 27.43,44.55 27.76,42.72 28.3,40.93 29.05,39.18 30,37.51 31.14,35.92 32.47,34.44 33.96,33.06 35.61,31.82 37.4,30.72 39.31,29.77 41.32,28.98 43.42,28.35 45.58,27.9 47.78,27.63 50,27.54" fill="#f7d7d1" />
      <mask id={`${id}-m1`} maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">
          <polygon points="50,27.54 52.22,27.63 54.42,27.9 56.58,28.35 58.68,28.98 60.69,29.77 62.6,30.72 64.39,31.82 66.04,33.06 67.53,34.44 68.86,35.92 70,37.51 70.95,39.18 71.7,40.93 72.24,42.72 72.57,44.55 72.68,46.4 72.57,48.41 72.24,50.4 71.7,52.35 70.95,54.25 70,56.06 68.86,57.79 67.53,59.41 66.04,60.9 62.23,62.71 58.77,64.42 56.23,65.9 54.52,67.13 53.53,68.1 53.07,68.8 52.96,69.22 50,69.36 47.04,69.22 46.93,68.8 46.47,68.1 45.48,67.13 43.77,65.9 41.23,64.42 37.77,62.71 33.96,60.9 32.47,59.41 31.14,57.79 30,56.06 29.05,54.25 28.3,52.35 27.76,50.4 27.43,48.41 27.32,46.4 27.43,44.55 27.76,42.72 28.3,40.93 29.05,39.18 30,37.51 31.14,35.92 32.47,34.44 33.96,33.06 35.61,31.82 37.4,30.72 39.31,29.77 41.32,28.98 43.42,28.35 45.58,27.9 47.78,27.63 50,27.54" fill="#ffffff" />
      </mask>
      <g mask={`url(#${id}-m1)`}>
        <polygon points="23,34.13 24.35,34.74 25.7,35.23 27.05,35.5 28.4,35.49 29.75,35.22 31.1,34.73 32.45,34.12 33.8,33.51 35.15,33.03 36.5,32.76 37.85,32.77 39.2,33.05 40.55,33.54 41.9,34.15 43.25,34.76 44.6,35.24 45.95,35.5 47.3,35.49 48.65,35.2 50,34.71 51.35,34.09 52.7,33.49 54.05,33.01 55.4,32.76 56.75,32.78 58.1,33.06 59.45,33.56 60.8,34.18 62.15,34.78 63.5,35.26 64.85,35.51 66.2,35.48 67.55,35.19 68.9,34.69 70.25,34.07 71.6,33.47 72.95,33 74.3,32.75 75.65,32.78 77,33.08 77,78.5 23,78.5" fill="#fad65c" />
      </g>
      <polygon points="50,23 52.65,23.11 55.27,23.44 57.84,23.99 60.33,24.75 62.73,25.72 65,26.88 67.13,28.22 69.09,29.74 70.87,31.41 72.45,33.22 73.81,35.16 74.94,37.2 75.84,39.32 76.48,41.51 76.87,43.75 77,46 76.87,48.45 76.48,50.88 75.84,53.26 74.94,55.57 73.81,57.78 72.45,59.89 70.87,61.86 69.09,63.68 64.75,65.89 60.86,67.98 58.02,69.78 56.15,71.28 55.09,72.46 54.64,73.31 54.56,73.83 50,74 45.44,73.83 45.36,73.31 44.91,72.46 43.85,71.28 41.98,69.78 39.14,67.98 35.25,65.89 30.91,63.68 29.13,61.86 27.55,59.89 26.19,57.78 25.06,55.57 24.16,53.26 23.52,50.88 23.13,48.45 23,46 23.13,43.75 23.52,41.51 24.16,39.32 25.06,37.2 26.19,35.16 27.55,33.22 29.13,31.41 30.91,29.74 32.87,28.22 35,26.88 37.27,25.72 39.67,24.75 42.16,23.99 44.73,23.44 47.35,23.11 50,23" strokeWidth={2.4} fill="none" strokeLinejoin="round" stroke="#c45c56" />
      <polyline points="30,62 34,62" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#dc2626" />
      <polyline points="39,62 43,62" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#dc2626" />
      <polyline points="48,62 52,62" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#dc2626" />
      <polyline points="57,62 61,62" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#dc2626" />
      <polyline points="66,62 70,62" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#dc2626" />
      <rect x={46} y={70} width={8} height={14} rx={3} fill="#eea698" />
      <rect x={46.6} y={70.6} width={6.8} height={12.8} rx={2.4} strokeWidth={1.2} fill="none" stroke="#c45c56" />
    </>
  ),
  blocked: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={14} y={42} width={42} height={16} rx={8} fill="#eea698" />
      <rect x={14.7} y={42.7} width={40.6} height={14.6} rx={7.3} strokeWidth={1.4} fill="none" stroke="#c45c56" />
      <circle cx={18} cy={50} r={2} fill="#e2b028" />
      <circle cx={28.67} cy={50} r={2} fill="#e2b028" />
      <circle cx={39.33} cy={50} r={2} fill="#e2b028" />
      <rect x={54} y={34} width={7} height={32} rx={2} fill="#dc2626" />
      <circle cx={76} cy={50} r={11.28} fill="#dc2626" />
      <polyline points="71,45 81,55" strokeWidth={3} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
      <polyline points="81,45 71,55" strokeWidth={3} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
    </>
  ),
  blood_drop: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <ellipse cx={50} cy={80} rx={9.2} ry={2.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#dd676f", 0.95)} />
      <ellipse cx={50} cy={80} rx={20.2} ry={4.7} strokeWidth={1.6} fill="none" stroke={mix(a, "#edafb3", 0.90)} />
      <polygon points="33,52 33.11,53.9 33.43,55.78 33.95,57.61 34.68,59.38 35.61,61.04 36.71,62.6 37.98,64.02 39.4,65.29 40.96,66.39 42.62,67.32 44.39,68.05 46.22,68.57 48.1,68.89 50,69 51.9,68.89 53.78,68.57 55.61,68.05 57.38,67.32 59.04,66.39 60.6,65.29 62.02,64.02 63.29,62.6 64.39,61.04 65.32,59.38 66.05,57.61 66.57,55.78 66.89,53.9 67,52 60.54,42.65 50,19.7 39.46,42.65" fill="#cd202c" />
      <ellipse cx={44} cy={52} rx={3.2} ry={5} fill="#e89ba0" />
    </>
  ),
  blood_thinner: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="25.6,56 25.69,57.61 25.96,59.2 26.41,60.76 27.03,62.25 27.81,63.66 28.74,64.98 29.82,66.18 31.02,67.26 32.34,68.19 33.75,68.97 35.24,69.59 36.8,70.04 38.39,70.31 40,70.4 41.61,70.31 43.2,70.04 44.76,69.59 46.25,68.97 47.66,68.19 48.98,67.26 50.18,66.18 51.26,64.98 52.19,63.66 52.97,62.25 53.59,60.76 54.04,59.2 54.31,57.61 54.4,56 48.93,48.08 40,28.64 31.07,48.08" fill="#cd202c" />
      <circle cx={35} cy={54} r={3.5} fill="#e89ba0" />
      <circle cx={66} cy={64} r={12} fill="#ffffff" />
      <circle cx={66} cy={64} r={11.3} strokeWidth={1.4} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="58,64 74,64" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="72,19.4 85,41.5 59,41.5" fill="#f5b024" />
      <text x={72} y={33.05} fontSize={12} fill="#1e293b" textAnchor="middle" dominantBaseline="central" fontFamily={FONT_HEAD} fontWeight={900}>!</text>
    </>
  ),
  briefcase: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={39.5} y={25.5} width={21} height={9} rx={2.5} strokeWidth={3} fill="none" stroke="#1e293b" />
      <rect x={20} y={32} width={60} height={44} rx={6} fill={a} />
      <rect x={20} y={48} width={60} height={4} rx={0} fill={mix(a, "#1e283c", 0.30)} />
      <rect x={45} y={45} width={10} height={10} rx={2} fill="#f5b024" />
      <circle cx={76} cy={74} r={12} fill="#16a34a" />
      <polyline points="71,74 74.5,77.5 81.5,70" strokeWidth={2.6} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
    </>
  ),
  calendar: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={22} y={26} width={56} height={54} rx={6} fill="#ffffff" />
      <rect x={22.8} y={26.8} width={54.4} height={52.4} rx={5.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={22} y={26} width={56} height={14} rx={6} fill={a} />
      <rect x={22} y={34} width={56} height={6} rx={0} fill={a} />
      <rect x={33.5} y={20} width={5} height={12} rx={2} fill="#1e293b" />
      <rect x={61.5} y={20} width={5} height={12} rx={2} fill="#1e293b" />
      <polyline points="40,60 47,67 61,52" strokeWidth={4.5} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#16a34a" />
      <circle cx={70} cy={74} r={4.75} fill="#16a34a" />
    </>
  ),
  catheter: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="30,14 30,30 36,40 50,42 58,50 58,56" strokeWidth={4.2} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#f8c866" />
      <polyline points="30,14 30,30 36,40 50,42 58,50 58,56" strokeWidth={2.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#eac478" />
      <polygon points="44,56 72,56 74,86 42,86" fill="#ffffff" />
      <polygon points="44,56 72,56 74,86 42,86" strokeWidth={1.6} fill="none" strokeLinejoin="round" stroke="#94a3b8" />
      <polygon points="42.45,72.65 73,72.65 73.6,85 42.6,85" fill="#fad65c" />
      <circle cx={30} cy={14} r={1.6} fill="#e2b028" />
      <circle cx={43} cy={41} r={1.6} fill="#e2b028" />
      <polyline points="66,64 71,64" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <polyline points="66,70 71,70" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <polyline points="66,76 71,76" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
    </>
  ),
  clot: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="31,54 31.12,56.13 31.48,58.23 32.07,60.28 32.88,62.24 33.91,64.11 35.15,65.85 36.56,67.44 38.15,68.85 39.89,70.09 41.76,71.12 43.72,71.93 45.77,72.52 47.87,72.88 50,73 52.13,72.88 54.23,72.52 56.28,71.93 58.24,71.12 60.11,70.09 61.85,68.85 63.44,67.44 64.85,65.85 66.09,64.11 67.12,62.24 67.93,60.28 68.52,58.23 68.88,56.13 69,54 61.78,43.55 50,17.9 38.22,43.55" fill="#cd202c" />
      <polygon points="49.5,58 49.3,61.08 45.5,61.69 42.5,61.69 38.7,61.08 38.5,58 40.4,55.91 42.1,53.32 45.9,53.32 47.6,55.91" fill="#8c101c" />
      <polygon points="59.29,52 58.71,54.16 55.87,54.14 53.56,55.56 51.57,53.99 51.29,52 52.24,50.4 53.4,48.06 56.03,49.47 58.05,50.23" fill="#8c101c" />
      <polygon points="55.96,64 54.59,65.51 52.92,66.26 50.65,67.32 49.38,65.52 48.96,64 48.93,62.22 50.76,60.94 52.81,62 55.04,62.23" fill="#8c101c" />
      <ellipse cx={42} cy={48} rx={3} ry={4.6} fill="#e69096" />
    </>
  ),
  doctor: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="22,92 26,68 40,60 60,60 74,68 78,92" fill="#ffffff" />
      <polygon points="22,92 26,68 40,60 60,60 74,68 78,92" strokeWidth={1.4} fill="none" strokeLinejoin="round" stroke="#94a3b8" />
      <polygon points="44,60 50,74 56,60" fill={a} />
      <circle cx={50} cy={40} r={15} fill="#f0c8aa" />
      <polygon points="35,38 38,26 50,22 62,26 65,38 60,32 40,32" fill="#1e293b" />
      <polyline points="40,62 38,76 46,84" strokeWidth={2.2} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#475569" />
      <circle cx={47} cy={85} r={3.2} fill="#475569" />
      <rect x={62} y={72} width={10} height={4} rx={1} fill="#dc2626" />
      <rect x={65} y={69} width={4} height={10} rx={1} fill="#dc2626" />
    </>
  ),
  drip: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={40} y={14} width={20} height={22} rx={6} fill="#eea698" />
      <rect x={40.7} y={14.7} width={18.6} height={20.6} rx={5.3} strokeWidth={1.4} fill="none" stroke="#c45c56" />
      <polygon points="47,41 47.02,41.34 47.08,41.67 47.17,41.99 47.3,42.3 47.46,42.6 47.65,42.87 47.88,43.12 48.13,43.35 48.4,43.54 48.7,43.7 49.01,43.83 49.33,43.92 49.66,43.98 50,44 50.34,43.98 50.67,43.92 50.99,43.83 51.3,43.7 51.6,43.54 51.87,43.35 52.12,43.12 52.35,42.87 52.54,42.6 52.7,42.3 52.83,41.99 52.92,41.67 52.98,41.34 53,41 51.86,39.35 50,35.3 48.14,39.35" fill="#e2b028" />
      <ellipse cx={50} cy={84} rx={14} ry={3} fill={mix(a, "#fde79a", 0.93)} />
      <text x={78} y={30} fontSize={11} fill={a} textAnchor="middle" dominantBaseline="central" fontFamily={FONT_HEAD} fontWeight={900}>{label || ""}</text>
    </>
  ),
  flame: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="30,76 30.17,73.65 30.68,71.34 31.52,69.11 32.68,67 34.13,65.04 35.86,63.27 37.82,61.72 40,60.41 42.35,59.37 44.82,58.61 47.39,58.15 50,58 52.61,58.15 55.18,58.61 57.65,59.37 60,60.41 62.18,61.72 64.14,63.27 65.87,65.04 67.32,67 68.48,69.11 69.32,71.34 69.83,73.65 70,76 61,44.1 50,18 38,47" fill="#f97316" />
      <polygon points="38,76 38.1,74.59 38.41,73.2 38.91,71.87 39.61,70.6 40.48,69.43 41.51,68.36 42.69,67.43 44,66.65 45.41,66.02 46.89,65.57 48.43,65.29 50,65.2 51.57,65.29 53.11,65.57 54.59,66.02 56,66.65 57.31,67.43 58.49,68.36 59.52,69.43 60.39,70.6 61.09,71.87 61.59,73.2 61.9,74.59 62,76 56.6,55.1 52.99,38 42.8,57" fill="#facc15" />
      <polygon points="45,76 45.04,75.41 45.17,74.84 45.38,74.28 45.67,73.75 46.03,73.26 46.46,72.82 46.96,72.43 47.5,72.1 48.09,71.84 48.71,71.65 49.35,71.54 50,71.5 50.65,71.54 51.29,71.65 51.91,71.84 52.5,72.1 53.04,72.43 53.54,72.82 53.97,73.26 54.33,73.75 54.62,74.28 54.83,74.84 54.96,75.41 55,76 52.75,66.1 50.42,58 47,67" fill="#ffffff" />
    </>
  ),
  flow_meter: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <path d="M23.00 62.00A27.00 27.00 0 0 1 35.69 39.10" strokeWidth={6} fill="none" stroke="#dc2626" />
      <path d="M36.50 38.62A27.00 27.00 0 0 1 62.68 38.16" strokeWidth={6} fill="none" stroke="#f5b024" />
      <path d="M63.50 38.62A27.00 27.00 0 0 1 76.98 61.06" strokeWidth={6} fill="none" stroke="#16a34a" />
      <polyline points="50,62 48.08,40.08" strokeWidth={3} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#1e293b" />
      <circle cx={50} cy={62} r={4} fill="#1e293b" />
      <polygon points="46.5,74 46.52,74.39 46.59,74.78 46.7,75.16 46.85,75.52 47.04,75.86 47.26,76.18 47.53,76.47 47.82,76.74 48.14,76.96 48.48,77.15 48.84,77.3 49.22,77.41 49.61,77.48 50,77.5 50.39,77.48 50.78,77.41 51.16,77.3 51.52,77.15 51.86,76.96 52.18,76.74 52.47,76.47 52.74,76.18 52.96,75.86 53.15,75.52 53.3,75.16 53.41,74.78 53.48,74.39 53.5,74 52.17,72.08 50,67.35 47.83,72.08" fill="#e2b028" />
    </>
  ),
  frequency: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <path d="M77.75 50.00A27.75 27.75 0 0 1 54.82 77.33" strokeWidth={4.5} fill="none" stroke={a} />
      <polygon points="49.3,80.59 56.08,84.47 54.34,74.62" fill={a} />
      <path d="M36.13 74.03A27.75 27.75 0 0 1 23.92 40.51" strokeWidth={4.5} fill="none" stroke={a} />
      <polygon points="23.86,34.1 17.11,38.03 26.51,41.45" fill={a} />
      <path d="M36.12 25.97A27.75 27.75 0 0 1 71.26 32.16" strokeWidth={4.5} fill="none" stroke={a} />
      <polygon points="76.84,35.31 76.81,27.5 69.15,33.93" fill={a} />
      <polygon points="40,55 40.06,56.12 40.25,57.23 40.56,58.3 40.99,59.34 41.53,60.32 42.18,61.23 42.93,62.07 43.77,62.82 44.68,63.47 45.66,64.01 46.7,64.44 47.77,64.75 48.88,64.94 50,65 51.12,64.94 52.23,64.75 53.3,64.44 54.34,64.01 55.32,63.47 56.23,62.82 57.07,62.07 57.82,61.23 58.47,60.32 59.01,59.34 59.44,58.3 59.75,57.23 59.94,56.12 60,55 56.2,49.5 50,36 43.8,49.5" fill="#e2b028" />
    </>
  ),
  hospital_bed: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={18} y={54} width={66} height={8} rx={2} fill={a} />
      <rect x={18} y={40} width={5} height={34} rx={2} fill="#1e293b" />
      <rect x={79} y={50} width={5} height={24} rx={2} fill="#1e293b" />
      <rect x={25} y={46} width={15} height={8} rx={4} fill="#ffffff" />
      <rect x={25.6} y={46.6} width={13.8} height={6.8} rx={3.4} strokeWidth={1.2} fill="none" stroke="#94a3b8" />
      <rect x={38} y={47} width={40} height={7} rx={3} fill={mix(a, "#ffffff", 0.60)} />
      <polyline points="70,30 51.6,30" strokeWidth={3.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#16a34a" />
      <polygon points="46,30 52.14,26.64 52.14,33.36" fill="#16a34a" />
      <text x={50} y={84} fontSize={11} fill={a} textAnchor="middle" dominantBaseline="central" fontFamily={FONT_HEAD} fontWeight={900}>{label || ""}</text>
    </>
  ),
  lab_tubes: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={20} y={62} width={60} height={8} rx={2} fill="#475569" />
      <rect x={26} y={20} width={12} height={46} rx={6} fill="#ffffff" />
      <rect x={26.7} y={20.7} width={10.6} height={44.6} rx={5.3} strokeWidth={1.4} fill="none" stroke="#94a3b8" />
      <rect x={27.2} y={42} width={9.6} height={22.8} rx={4.8} fill="#fad65c" />
      <circle cx={32} cy={62} r={1.3} fill="#fdefbe" />
      <rect x={25} y={17} width={14} height={5} rx={1.5} fill={a} />
      <rect x={44} y={20} width={12} height={46} rx={6} fill="#ffffff" />
      <rect x={44.7} y={20.7} width={10.6} height={44.6} rx={5.3} strokeWidth={1.4} fill="none" stroke="#94a3b8" />
      <rect x={45.2} y={36} width={9.6} height={28.8} rx={4.8} fill="#cd202c" />
      <circle cx={49.72} cy={52.38} r={1.3} fill="#eba6ab" />
      <rect x={43} y={17} width={14} height={5} rx={1.5} fill={a} />
      <rect x={62} y={20} width={12} height={46} rx={6} fill="#ffffff" />
      <rect x={62.7} y={20.7} width={10.6} height={44.6} rx={5.3} strokeWidth={1.4} fill="none" stroke="#94a3b8" />
      <rect x={63.2} y={46} width={9.6} height={18.8} rx={4.8} fill="#7c3aed" />
      <circle cx={68.55} cy={50.16} r={1.3} fill="#cbb0f8" />
      <rect x={61} y={17} width={14} height={5} rx={1.5} fill={a} />
    </>
  ),
  laser: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="16,82 50,48" strokeWidth={6} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#475569" />
      <polyline points="50,48 58,40" strokeWidth={3} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#94a3b8" />
      <g>
        <circle cx={60} cy={38} r={15.75} fill="#22c55e" fillOpacity={0.2} />
        <circle cx={60} cy={38} r={10.5} fill="#22c55e" fillOpacity={0.35} />
        <circle cx={60} cy={38} r={6.12} fill="#22c55e" fillOpacity={0.67} />
      </g>
      <circle cx={60} cy={38} r={4} fill="#ffffff" />
      <polyline points="67,38 75,38" strokeWidth={1.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#22c55e" />
      <polyline points="63.5,44.06 68.45,52.64" strokeWidth={1.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#22c55e" />
      <polyline points="56.5,44.06 51.91,52.01" strokeWidth={1.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#22c55e" />
      <polyline points="53,38 46.18,38" strokeWidth={1.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#22c55e" />
      <polyline points="56.5,31.94 53.45,26.66" strokeWidth={1.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#22c55e" />
      <polyline points="63.5,31.94 67.5,25.01" strokeWidth={1.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#22c55e" />
    </>
  ),
  less_blood: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="28.06,56 28.15,57.56 28.41,59.1 28.84,60.6 29.44,62.05 30.2,63.42 31.1,64.69 32.14,65.86 33.31,66.9 34.58,67.8 35.95,68.56 37.4,69.16 38.9,69.59 40.44,69.85 42,69.94 43.56,69.85 45.1,69.59 46.6,69.16 48.05,68.56 49.42,67.8 50.69,66.9 51.86,65.86 52.9,64.69 53.8,63.42 54.56,62.05 55.16,60.6 55.59,59.1 55.85,57.56 55.94,56 50.64,48.33 42,29.51 33.36,48.33" fill="#cd202c" />
      <ellipse cx={37} cy={54} rx={3} ry={4.6} fill="#e89ba0" />
      <polyline points="72,30 72,58.8" strokeWidth={4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#16a34a" />
      <polygon points="72,66 67.69,58.1 76.31,58.1" fill="#16a34a" />
    </>
  ),
  microscope: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={26} y={78} width={48} height={6} rx={2} fill="#1e293b" />
      <polyline points="64,78 64,50 56,32" strokeWidth={5} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#1e293b" />
      <rect x={28} y={60} width={38} height={4} rx={1.5} fill="#475569" />
      <polygon points="32.67,24.64 41.33,19.64 57.33,47.36 48.67,52.36" fill={a} />
      <circle cx={37} cy={55} r={4} fill="#475569" />
      <polygon points="30,16.5 31.24,20.76 35.5,22 31.24,23.24 30,27.5 28.76,23.24 24.5,22 28.76,20.76" fill="#f5b024" />
      <rect x={34} y={57} width={16} height={3} rx={1} fill="#eea995" />
    </>
  ),
  moon_night: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <circle cx={46} cy={52} r={25} fill="#f5b024" />
      <circle cx={57} cy={43} r={22} fill={mix(a, "#ffffff", 0.86)} />
      <polygon points="74,22.96 75.14,26.86 79.04,28 75.14,29.14 74,33.04 72.86,29.14 68.96,28 72.86,26.86" fill="#f5b024" />
      <polygon points="78,51.63 78.99,55.01 82.37,56 78.99,56.99 78,60.37 77.01,56.99 73.63,56 77.01,55.01" fill="#f5b024" />
      <polygon points="66,71.07 66.66,73.34 68.93,74 66.66,74.66 66,76.93 65.34,74.66 63.07,74 65.34,73.34" fill="#f5b024" />
      <text x={24} y={40} fontSize={9} fill="#334187" textAnchor="middle" dominantBaseline="central" fontFamily={FONT_HEAD} fontWeight={900}>z</text>
      <text x={28} y={29} fontSize={11.5} fill={mix(a, "#606ca2", 0.96)} textAnchor="middle" dominantBaseline="central" fontFamily={FONT_HEAD} fontWeight={900}>z</text>
    </>
  ),
  morcellator: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={12} y={44} width={48} height={12} rx={5} fill="#94a3b8" />
      <rect x={12.7} y={44.7} width={46.6} height={10.6} rx={4.3} strokeWidth={1.4} fill="none" stroke="#475569" />
      <rect x={56} y={42} width={8} height={16} rx={3} fill="#475569" />
      <polyline points="60,50 67,50" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
      <polyline points="60,50 56.5,56.06" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
      <polyline points="60,50 56.5,43.94" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
      <polygon points="94.5,50 93.86,53.41 89.87,54.6 86.13,54.6 82.14,53.41 81.5,50 83.34,47.29 85.85,44.71 90.15,44.71 92.66,47.29" fill="#e68468" />
      <polygon points="94.5,50 93.86,53.41 89.87,54.6 86.13,54.6 82.14,53.41 81.5,50 83.34,47.29 85.85,44.71 90.15,44.71 92.66,47.29" strokeWidth={0.6} fill="none" strokeLinejoin="round" stroke="#a04038" />
      <polygon points="87.26,59.06 86.36,61.89 82.9,62.52 79.62,63.69 76.87,61.75 76.21,59.06 77.42,56.7 79.49,54.11 83.03,55.29 85.81,56.56" fill="#e68468" />
      <polygon points="87.26,59.06 86.36,61.89 82.9,62.52 79.62,63.69 76.87,61.75 76.21,59.06 77.42,56.7 79.49,54.11 83.03,55.29 85.81,56.56" strokeWidth={0.6} fill="none" strokeLinejoin="round" stroke="#a04038" />
      <polygon points="79.91,43.9 78.5,45.93 76.28,47.05 73.39,47.88 71.48,45.94 70.81,43.9 71.13,41.65 73.47,40.13 76.2,40.95 78.85,41.66" fill="#e68468" />
      <polygon points="79.91,43.9 78.5,45.93 76.28,47.05 73.39,47.88 71.48,45.94 70.81,43.9 71.13,41.65 73.47,40.13 76.2,40.95 78.85,41.66" strokeWidth={0.6} fill="none" strokeLinejoin="round" stroke="#a04038" />
      <polygon points="72.28,50.06 70.93,51.47 69.71,53.04 67.35,52.89 65.8,51.63 65.13,50.06 65.15,48.11 67.5,47.6 69.56,47.45 71.58,48.27" fill="#e68468" />
      <polygon points="72.28,50.06 70.93,51.47 69.71,53.04 67.35,52.89 65.8,51.63 65.13,50.06 65.15,48.11 67.5,47.6 69.56,47.45 71.58,48.27" strokeWidth={0.6} fill="none" strokeLinejoin="round" stroke="#a04038" />
      <circle cx={56} cy={50} r={1.4} fill="#e68468" />
      <circle cx={42.67} cy={50} r={1.4} fill="#e68468" />
      <circle cx={29.33} cy={50} r={1.4} fill="#e68468" />
    </>
  ),
  narrowing: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="12,37 15.8,37 19.6,37 23.4,37.01 27.2,37.04 31,37.21 34.8,37.77 38.6,39.13 42.4,41.38 46.2,43.75 50,44.8 53.8,43.75 57.6,41.38 61.4,39.13 65.2,37.77 69,37.21 72.8,37.04 76.6,37.01 80.4,37 84.2,37 88,37 88,63 84.2,63 80.4,63 76.6,62.99 72.8,62.96 69,62.79 65.2,62.23 61.4,60.87 57.6,58.62 53.8,56.25 50,55.2 46.2,56.25 42.4,58.62 38.6,60.87 34.8,62.23 31,62.79 27.2,62.96 23.4,62.99 19.6,63 15.8,63 12,63" fill="#f5cac1" />
      <polyline points="12,37 15.8,37 19.6,37 23.4,37.01 27.2,37.04 31,37.21 34.8,37.77 38.6,39.13 42.4,41.38 46.2,43.75 50,44.8 53.8,43.75 57.6,41.38 61.4,39.13 65.2,37.77 69,37.21 72.8,37.04 76.6,37.01 80.4,37 84.2,37 88,37" strokeWidth={2.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#c45c56" />
      <polyline points="12,63 15.8,63 19.6,63 23.4,62.99 27.2,62.96 31,62.79 34.8,62.23 38.6,60.87 42.4,58.62 46.2,56.25 50,55.2 53.8,56.25 57.6,58.62 61.4,60.87 65.2,62.23 69,62.79 72.8,62.96 76.6,62.99 80.4,63 84.2,63 88,63" strokeWidth={2.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#c45c56" />
      <circle cx={14} cy={44} r={1.8} fill="#e2b028" />
      <circle cx={32} cy={48.05} r={1.8} fill="#e2b028" />
      <circle cx={50} cy={50.8} r={1.8} fill="#e2b028" />
      <circle cx={68} cy={55.86} r={1.8} fill="#e2b028" />
      <polyline points="50,16 50,34" strokeWidth={2.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#dc2626" />
      <polygon points="50,38 47.6,33.61 52.4,33.61" fill="#dc2626" />
      <polyline points="50,84 50,66" strokeWidth={2.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#dc2626" />
      <polygon points="50,62 52.4,66.39 47.6,66.39" fill="#dc2626" />
    </>
  ),
  no_lifting: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={30} y={50} width={40} height={6} rx={2} fill="#1e293b" />
      <rect x={18} y={45} width={8} height={16} rx={2} fill="#475569" />
      <rect x={28} y={41} width={8} height={24} rx={2} fill="#475569" />
      <rect x={64} y={41} width={8} height={24} rx={2} fill="#475569" />
      <rect x={74} y={45} width={8} height={16} rx={2} fill="#475569" />
      <circle cx={50} cy={52} r={31.5} strokeWidth={5} fill="none" stroke="#dc2626" />
      <polyline points="25.96,27.96 74.04,76.04" strokeWidth={5} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#dc2626" />
    </>
  ),
  pain_bolt: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="55.7,15.8 31,53.8 48.1,53.8 40.5,84.2 70.9,42.4 52.85,42.4 61.4,15.8" fill="#f5b024" />
      <polygon points="55.7,15.8 31,53.8 48.1,53.8 40.5,84.2 70.9,42.4 52.85,42.4 61.4,15.8" strokeWidth={1.4} fill="none" strokeLinejoin="round" stroke="#aa812c" />
      <polyline points="77.63,61.68 85.46,64.99" strokeWidth={2.2} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#dc2626" />
      <polyline points="53.7,79.77 54.93,89.66" strokeWidth={2.2} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#dc2626" />
      <polyline points="26.07,68.09 17.39,74.65" strokeWidth={2.2} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#dc2626" />
      <polyline points="22.37,38.32 12.35,34.08" strokeWidth={2.2} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#dc2626" />
      <polyline points="46.3,20.23 45.07,10.34" strokeWidth={2.2} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#dc2626" />
      <polyline points="73.93,31.91 80.71,26.79" strokeWidth={2.2} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#dc2626" />
    </>
  ),
  pelvic_exercise: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={12} y={74} width={76} height={4} rx={2} fill={mix(a, "#fefeff", 0.55)} />
      <circle cx={22} cy={68} r={5.5} fill="#1e293b" />
      <polyline points="30,70 54,57" strokeWidth={6} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke={a} />
      <polyline points="54,57 66,50 74,72" strokeWidth={5} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke={a} />
      <polyline points="30,70 40,73" strokeWidth={3.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#1e293b" />
      <path d="M49.11 49.22A5.20 5.20 0 0 1 58.89 49.22" strokeWidth={1.6} fill="none" stroke={a} />
      <path d="M45.35 47.85A9.20 9.20 0 0 1 62.65 47.85" strokeWidth={1.6} fill="none" stroke={mix(a, "#ffffff", 0.42)} />
    </>
  ),
  pills: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="20.82,51.25 38.84,38.63 49.16,53.37 31.14,65.99" fill={a} />
      <polygon points="38.84,38.63 56.86,26.01 67.18,40.75 49.16,53.37" fill="#ffffff" />
      <polygon points="38.84,38.63 56.86,26.01 67.18,40.75 49.16,53.37" strokeWidth={1.2} fill="none" strokeLinejoin="round" stroke={mix(a, "#fefeff", 0.55)} />
      <circle cx={25.98} cy={58.62} r={9} fill={a} />
      <circle cx={62.02} cy={33.38} r={9} fill="#ffffff" />
      <circle cx={62.02} cy={33.38} r={8.4} strokeWidth={1.2} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <circle cx={70} cy={72} r={11} fill="#ffffff" />
      <circle cx={70} cy={72} r={10.3} strokeWidth={1.4} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="63,72 77,72" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke={mix(a, "#fefeff", 0.55)} />
      <circle cx={76} cy={26} r={11} fill="#dc2626" />
      <polyline points="71.5,21.5 80.5,30.5" strokeWidth={3} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
      <polyline points="80.5,21.5 71.5,30.5" strokeWidth={3} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
    </>
  ),
  repeat_surgery: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <path d="M77.75 50.00A27.75 27.75 0 1 1 59.49 23.92" strokeWidth={4.5} fill="none" stroke={a} />
      <polygon points="66.84,24.2 62.31,16.17 58.21,27.45" fill={a} />
      <polyline points="36,64 58,42" strokeWidth={5} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#475569" />
      <polygon points="58,42 68,30 64,46" fill="#94a3b8" />
    </>
  ),
  retention: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="50,19.76 52.55,19.86 55.07,20.15 57.55,20.63 59.95,21.3 62.26,22.15 64.44,23.17 66.49,24.35 68.38,25.69 70.1,27.16 71.62,28.76 72.93,30.46 74.02,32.25 74.88,34.12 75.5,36.05 75.87,38.02 76,40 75.87,42.16 75.5,44.29 74.88,46.39 74.02,48.42 72.93,50.37 71.62,52.22 70.1,53.96 68.38,55.56 64.21,57.51 60.45,59.34 57.72,60.93 55.92,62.25 54.9,63.29 54.46,64.04 54.39,64.49 50,64.64 45.61,64.49 45.54,64.04 45.1,63.29 44.08,62.25 42.28,60.93 39.55,59.34 35.79,57.51 31.62,55.56 29.9,53.96 28.38,52.22 27.07,50.37 25.98,48.42 25.12,46.39 24.5,44.29 24.13,42.16 24,40 24.13,38.02 24.5,36.05 25.12,34.12 25.98,32.25 27.07,30.46 28.38,28.76 29.9,27.16 31.62,25.69 33.51,24.35 35.56,23.17 37.74,22.15 40.05,21.3 42.45,20.63 44.93,20.15 47.45,19.86 50,19.76" fill="#eea698" />
      <polygon points="50,23.8 52.14,23.88 54.26,24.12 56.34,24.52 58.36,25.07 60.3,25.76 62.13,26.6 63.86,27.57 65.44,28.66 66.88,29.87 68.16,31.18 69.26,32.58 70.18,34.05 70.9,35.58 71.42,37.16 71.73,38.77 71.84,40.4 71.73,42.17 71.42,43.92 70.9,45.64 70.18,47.3 69.26,48.9 68.16,50.42 66.88,51.84 65.44,53.16 61.77,54.75 58.44,56.26 56,57.56 54.35,58.64 53.4,59.5 52.96,60.11 52.85,60.48 50,60.6 47.15,60.48 47.04,60.11 46.6,59.5 45.65,58.64 44,57.56 41.56,56.26 38.23,54.75 34.56,53.16 33.12,51.84 31.84,50.42 30.74,48.9 29.82,47.3 29.1,45.64 28.58,43.92 28.27,42.17 28.16,40.4 28.27,38.77 28.58,37.16 29.1,35.58 29.82,34.05 30.74,32.58 31.84,31.18 33.12,29.87 34.56,28.66 36.14,27.57 37.87,26.6 39.7,25.76 41.64,25.07 43.66,24.52 45.74,24.12 47.86,23.88 50,23.8" fill="#f7d7d1" />
      <mask id={`${id}-m1`} maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">
          <polygon points="50,23.8 52.14,23.88 54.26,24.12 56.34,24.52 58.36,25.07 60.3,25.76 62.13,26.6 63.86,27.57 65.44,28.66 66.88,29.87 68.16,31.18 69.26,32.58 70.18,34.05 70.9,35.58 71.42,37.16 71.73,38.77 71.84,40.4 71.73,42.17 71.42,43.92 70.9,45.64 70.18,47.3 69.26,48.9 68.16,50.42 66.88,51.84 65.44,53.16 61.77,54.75 58.44,56.26 56,57.56 54.35,58.64 53.4,59.5 52.96,60.11 52.85,60.48 50,60.6 47.15,60.48 47.04,60.11 46.6,59.5 45.65,58.64 44,57.56 41.56,56.26 38.23,54.75 34.56,53.16 33.12,51.84 31.84,50.42 30.74,48.9 29.82,47.3 29.1,45.64 28.58,43.92 28.27,42.17 28.16,40.4 28.27,38.77 28.58,37.16 29.1,35.58 29.82,34.05 30.74,32.58 31.84,31.18 33.12,29.87 34.56,28.66 36.14,27.57 37.87,26.6 39.7,25.76 41.64,25.07 43.66,24.52 45.74,24.12 47.86,23.88 50,23.8" fill="#ffffff" />
      </mask>
      <g mask={`url(#${id}-m1)`}>
        <polygon points="24,24.44 25.3,25.05 26.6,25.54 27.9,25.81 29.2,25.8 30.5,25.53 31.8,25.04 33.1,24.43 34.4,23.82 35.7,23.34 37,23.07 38.3,23.08 39.6,23.36 40.9,23.85 42.2,24.47 43.5,25.07 44.8,25.55 46.1,25.81 47.4,25.8 48.7,25.52 50,25.02 51.3,24.41 52.6,23.8 53.9,23.32 55.2,23.07 56.5,23.09 57.8,23.37 59.1,23.88 60.4,24.49 61.7,25.09 63,25.57 64.3,25.82 65.6,25.79 66.9,25.5 68.2,25 69.5,24.38 70.8,23.78 72.1,23.31 73.4,23.06 74.7,23.09 76,23.39 76,68.6 24,68.6" fill="#fad65c" />
      </g>
      <polygon points="50,19.76 52.55,19.86 55.07,20.15 57.55,20.63 59.95,21.3 62.26,22.15 64.44,23.17 66.49,24.35 68.38,25.69 70.1,27.16 71.62,28.76 72.93,30.46 74.02,32.25 74.88,34.12 75.5,36.05 75.87,38.02 76,40 75.87,42.16 75.5,44.29 74.88,46.39 74.02,48.42 72.93,50.37 71.62,52.22 70.1,53.96 68.38,55.56 64.21,57.51 60.45,59.34 57.72,60.93 55.92,62.25 54.9,63.29 54.46,64.04 54.39,64.49 50,64.64 45.61,64.49 45.54,64.04 45.1,63.29 44.08,62.25 42.28,60.93 39.55,59.34 35.79,57.51 31.62,55.56 29.9,53.96 28.38,52.22 27.07,50.37 25.98,48.42 25.12,46.39 24.5,44.29 24.13,42.16 24,40 24.13,38.02 24.5,36.05 25.12,34.12 25.98,32.25 27.07,30.46 28.38,28.76 29.9,27.16 31.62,25.69 33.51,24.35 35.56,23.17 37.74,22.15 40.05,21.3 42.45,20.63 44.93,20.15 47.45,19.86 50,19.76" strokeWidth={2.4} fill="none" strokeLinejoin="round" stroke="#c45c56" />
      <rect x={45.5} y={58} width={9} height={28} rx={3} fill="#eea698" />
      <rect x={46.1} y={58.6} width={7.8} height={26.8} rx={2.4} strokeWidth={1.2} fill="none" stroke="#c45c56" />
      <rect x={36} y={64.22} width={28} height={5.55} rx={2} fill="#dc2626" />
      <circle cx={76} cy={74} r={8.32} fill="#dc2626" />
      <polyline points="72,70 80,78" strokeWidth={2.6} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
      <polyline points="80,70 72,78" strokeWidth={2.6} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
    </>
  ),
  retrograde: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="42,19.6 44.16,19.69 46.29,19.95 48.39,20.39 50.42,21 52.37,21.77 54.22,22.7 55.96,23.78 57.56,24.99 59.01,26.33 60.29,27.78 61.4,29.33 62.33,30.96 63.05,32.66 63.58,34.41 63.89,36.2 64,38 63.89,39.96 63.58,41.9 63.05,43.81 62.33,45.65 61.4,47.43 60.29,49.11 59.01,50.69 57.56,52.14 54.02,53.91 50.85,55.58 48.54,57.03 47.01,58.23 46.15,59.17 45.78,59.85 45.71,60.26 42,60.4 38.29,60.26 38.22,59.85 37.85,59.17 36.99,58.23 35.46,57.03 33.15,55.58 29.98,53.91 26.44,52.14 24.99,50.69 23.71,49.11 22.6,47.43 21.67,45.65 20.95,43.81 20.42,41.9 20.11,39.96 20,38 20.11,36.2 20.42,34.41 20.95,32.66 21.67,30.96 22.6,29.33 23.71,27.78 24.99,26.33 26.44,24.99 28.04,23.78 29.78,22.7 31.63,21.77 33.58,21 35.61,20.39 37.71,19.95 39.84,19.69 42,19.6" fill="#eea698" />
      <polygon points="42,23.31 43.81,23.38 45.61,23.6 47.36,23.96 49.07,24.46 50.71,25.09 52.27,25.85 53.72,26.74 55.07,27.73 56.29,28.83 57.37,30.02 58.3,31.29 59.07,32.63 59.68,34.02 60.12,35.46 60.39,36.92 60.48,38.4 60.39,40.01 60.12,41.6 59.68,43.16 59.07,44.68 58.3,46.13 57.37,47.51 56.29,48.8 55.07,50 51.96,51.45 49.14,52.82 47.07,54 45.68,54.98 44.87,55.76 44.5,56.32 44.41,56.66 42,56.77 39.59,56.66 39.5,56.32 39.13,55.76 38.32,54.98 36.93,54 34.86,52.82 32.04,51.45 28.93,50 27.71,48.8 26.63,47.51 25.7,46.13 24.93,44.68 24.32,43.16 23.88,41.6 23.61,40.01 23.52,38.4 23.61,36.92 23.88,35.46 24.32,34.02 24.93,32.63 25.7,31.29 26.63,30.02 27.71,28.83 28.93,27.73 30.28,26.74 31.73,25.85 33.29,25.09 34.93,24.46 36.64,23.96 38.39,23.6 40.19,23.38 42,23.31" fill="#f7d7d1" />
      <mask id={`${id}-m1`} maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">
          <polygon points="42,23.31 43.81,23.38 45.61,23.6 47.36,23.96 49.07,24.46 50.71,25.09 52.27,25.85 53.72,26.74 55.07,27.73 56.29,28.83 57.37,30.02 58.3,31.29 59.07,32.63 59.68,34.02 60.12,35.46 60.39,36.92 60.48,38.4 60.39,40.01 60.12,41.6 59.68,43.16 59.07,44.68 58.3,46.13 57.37,47.51 56.29,48.8 55.07,50 51.96,51.45 49.14,52.82 47.07,54 45.68,54.98 44.87,55.76 44.5,56.32 44.41,56.66 42,56.77 39.59,56.66 39.5,56.32 39.13,55.76 38.32,54.98 36.93,54 34.86,52.82 32.04,51.45 28.93,50 27.71,48.8 26.63,47.51 25.7,46.13 24.93,44.68 24.32,43.16 23.88,41.6 23.61,40.01 23.52,38.4 23.61,36.92 23.88,35.46 24.32,34.02 24.93,32.63 25.7,31.29 26.63,30.02 27.71,28.83 28.93,27.73 30.28,26.74 31.73,25.85 33.29,25.09 34.93,24.46 36.64,23.96 38.39,23.6 40.19,23.38 42,23.31" fill="#ffffff" />
      </mask>
      <g mask={`url(#${id}-m1)`}>
        <polygon points="20,39.46 21.1,40.07 22.2,40.56 23.3,40.83 24.4,40.82 25.5,40.55 26.6,40.06 27.7,39.45 28.8,38.84 29.9,38.36 31,38.09 32.1,38.1 33.2,38.38 34.3,38.87 35.4,39.48 36.5,40.09 37.6,40.57 38.7,40.83 39.8,40.82 40.9,40.53 42,40.04 43.1,39.42 44.2,38.82 45.3,38.34 46.4,38.09 47.5,38.11 48.6,38.39 49.7,38.89 50.8,39.51 51.9,40.11 53,40.59 54.1,40.84 55.2,40.81 56.3,40.52 57.4,40.02 58.5,39.4 59.6,38.8 60.7,38.33 61.8,38.08 62.9,38.11 64,38.41 64,64 20,64" fill="#fad65c" />
      </g>
      <polygon points="42,19.6 44.16,19.69 46.29,19.95 48.39,20.39 50.42,21 52.37,21.77 54.22,22.7 55.96,23.78 57.56,24.99 59.01,26.33 60.29,27.78 61.4,29.33 62.33,30.96 63.05,32.66 63.58,34.41 63.89,36.2 64,38 63.89,39.96 63.58,41.9 63.05,43.81 62.33,45.65 61.4,47.43 60.29,49.11 59.01,50.69 57.56,52.14 54.02,53.91 50.85,55.58 48.54,57.03 47.01,58.23 46.15,59.17 45.78,59.85 45.71,60.26 42,60.4 38.29,60.26 38.22,59.85 37.85,59.17 36.99,58.23 35.46,57.03 33.15,55.58 29.98,53.91 26.44,52.14 24.99,50.69 23.71,49.11 22.6,47.43 21.67,45.65 20.95,43.81 20.42,41.9 20.11,39.96 20,38 20.11,36.2 20.42,34.41 20.95,32.66 21.67,30.96 22.6,29.33 23.71,27.78 24.99,26.33 26.44,24.99 28.04,23.78 29.78,22.7 31.63,21.77 33.58,21 35.61,20.39 37.71,19.95 39.84,19.69 42,19.6" strokeWidth={1.8} fill="none" strokeLinejoin="round" stroke="#c45c56" />
      <rect x={38} y={54} width={8} height={34} rx={3} fill="#eea698" />
      <rect x={38.6} y={54.6} width={6.8} height={32.8} rx={2.4} strokeWidth={1.2} fill="none" stroke="#c45c56" />
      <polyline points="70,86 70,62 64,54 54,50" strokeWidth={3.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke={a} />
      <polygon points="48,48 56,44 55,55" fill={a} />
      <circle cx={70} cy={86} r={2.4} fill="#ffffff" />
    </>
  ),
  shield_check: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="50,14 78,24 76,52 50,86 24,52 22,24" fill={a} />
      <g>
        <polygon points="50,20 72,28 70,50 50,78 30,50 28,28" fill="#ffffff" fillOpacity={0.22} />
      </g>
      <polyline points="37,50 46.1,59.1 64.3,39.6" strokeWidth={5.5} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
    </>
  ),
  size_large: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="71.84,52 72.22,53.98 72.21,56.01 71.72,58.02 70.75,59.91 69.35,61.63 67.61,63.12 65.66,64.4 63.59,65.49 61.45,66.43 59.27,67.24 57.04,67.94 54.75,68.48 52.39,68.82 50,68.94 47.61,68.82 45.25,68.48 42.96,67.94 40.73,67.24 38.55,66.43 36.41,65.49 34.34,64.4 32.39,63.12 30.65,61.63 29.25,59.91 28.28,58.02 27.79,56.01 27.78,53.98 28.16,52 28.81,50.11 29.62,48.32 30.49,46.6 31.4,44.91 32.36,43.23 33.46,41.56 34.78,39.95 36.35,38.45 38.21,37.15 40.32,36.09 42.62,35.3 45.03,34.76 47.5,34.46 50,34.36 52.5,34.46 54.97,34.76 57.38,35.3 59.68,36.09 61.79,37.15 63.65,38.45 65.22,39.95 66.54,41.56 67.64,43.23 68.6,44.91 69.51,46.6 70.38,48.32 71.19,50.11" fill="#e68468" />
      <polygon points="71.84,52 72.22,53.98 72.21,56.01 71.72,58.02 70.75,59.91 69.35,61.63 67.61,63.12 65.66,64.4 63.59,65.49 61.45,66.43 59.27,67.24 57.04,67.94 54.75,68.48 52.39,68.82 50,68.94 47.61,68.82 45.25,68.48 42.96,67.94 40.73,67.24 38.55,66.43 36.41,65.49 34.34,64.4 32.39,63.12 30.65,61.63 29.25,59.91 28.28,58.02 27.79,56.01 27.78,53.98 28.16,52 28.81,50.11 29.62,48.32 30.49,46.6 31.4,44.91 32.36,43.23 33.46,41.56 34.78,39.95 36.35,38.45 38.21,37.15 40.32,36.09 42.62,35.3 45.03,34.76 47.5,34.46 50,34.36 52.5,34.46 54.97,34.76 57.38,35.3 59.68,36.09 61.79,37.15 63.65,38.45 65.22,39.95 66.54,41.56 67.64,43.23 68.6,44.91 69.51,46.6 70.38,48.32 71.19,50.11" strokeWidth={1.6} fill="none" strokeLinejoin="round" stroke="#a04038" />
      <polyline points="50,36.53 50,67.47" strokeWidth={1.2} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#a04038" />
      <circle cx={50} cy={52} r={3.2} fill="#f5cac1" />
      <circle cx={50} cy={52} r={2.8} strokeWidth={0.8} fill="none" stroke="#a04038" />
      <polyline points="26.34,52 17,52" strokeWidth={2.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke={a} />
      <polygon points="13,52 17.39,49.6 17.39,54.4" fill={a} />
      <polyline points="73.66,52 83,52" strokeWidth={2.4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke={a} />
      <polygon points="87,52 82.61,54.4 82.61,49.6" fill={a} />
      <text x={50} y={84} fontSize={13} fill={a} textAnchor="middle" dominantBaseline="central" fontFamily={FONT_HEAD} fontWeight={900}>{label || "80+"}</text>
    </>
  ),
  stone_infection: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="50,24.24 53.14,24.36 56.24,24.73 59.29,25.35 62.25,26.2 65.08,27.28 67.78,28.58 70.3,30.09 72.63,31.78 74.74,33.66 76.61,35.69 78.22,37.86 79.56,40.14 80.62,42.52 81.39,44.97 81.85,47.48 82,50 81.85,52.74 81.39,55.46 80.62,58.13 79.56,60.72 78.22,63.2 76.61,65.56 74.74,67.76 72.63,69.8 67.49,72.28 62.87,74.62 59.51,76.64 57.29,78.32 56.03,79.64 55.5,80.59 55.4,81.17 50,81.36 44.6,81.17 44.5,80.59 43.97,79.64 42.71,78.32 40.49,76.64 37.13,74.62 32.51,72.28 27.37,69.8 25.26,67.76 23.39,65.56 21.78,63.2 20.44,60.72 19.38,58.13 18.61,55.46 18.15,52.74 18,50 18.15,47.48 18.61,44.97 19.38,42.52 20.44,40.14 21.78,37.86 23.39,35.69 25.26,33.66 27.37,31.78 29.7,30.09 32.22,28.58 34.92,27.28 37.75,26.2 40.71,25.35 43.76,24.73 46.86,24.36 50,24.24" fill="#eea698" />
      <polygon points="50,29.28 52.63,29.38 55.24,29.68 57.8,30.19 60.29,30.88 62.67,31.77 64.93,32.84 67.05,34.07 69.01,35.46 70.78,37 72.35,38.66 73.71,40.44 74.83,42.32 75.72,44.27 76.36,46.28 76.75,48.33 76.88,50.4 76.75,52.65 76.36,54.88 75.72,57.06 74.83,59.19 73.71,61.22 72.35,63.16 70.78,64.97 69.01,66.64 64.49,68.67 60.39,70.59 57.38,72.24 55.36,73.62 54.18,74.7 53.64,75.48 53.5,75.96 50,76.12 46.5,75.96 46.36,75.48 45.82,74.7 44.64,73.62 42.62,72.24 39.61,70.59 35.51,68.67 30.99,66.64 29.22,64.97 27.65,63.16 26.29,61.22 25.17,59.19 24.28,57.06 23.64,54.88 23.25,52.65 23.12,50.4 23.25,48.33 23.64,46.28 24.28,44.27 25.17,42.32 26.29,40.44 27.65,38.66 29.22,37 30.99,35.46 32.95,34.07 35.07,32.84 37.33,31.77 39.71,30.88 42.2,30.19 44.76,29.68 47.37,29.38 50,29.28" fill="#f7d7d1" />
      <mask id={`${id}-m1`} maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">
          <polygon points="50,29.28 52.63,29.38 55.24,29.68 57.8,30.19 60.29,30.88 62.67,31.77 64.93,32.84 67.05,34.07 69.01,35.46 70.78,37 72.35,38.66 73.71,40.44 74.83,42.32 75.72,44.27 76.36,46.28 76.75,48.33 76.88,50.4 76.75,52.65 76.36,54.88 75.72,57.06 74.83,59.19 73.71,61.22 72.35,63.16 70.78,64.97 69.01,66.64 64.49,68.67 60.39,70.59 57.38,72.24 55.36,73.62 54.18,74.7 53.64,75.48 53.5,75.96 50,76.12 46.5,75.96 46.36,75.48 45.82,74.7 44.64,73.62 42.62,72.24 39.61,70.59 35.51,68.67 30.99,66.64 29.22,64.97 27.65,63.16 26.29,61.22 25.17,59.19 24.28,57.06 23.64,54.88 23.25,52.65 23.12,50.4 23.25,48.33 23.64,46.28 24.28,44.27 25.17,42.32 26.29,40.44 27.65,38.66 29.22,37 30.99,35.46 32.95,34.07 35.07,32.84 37.33,31.77 39.71,30.88 42.2,30.19 44.76,29.68 47.37,29.38 50,29.28" fill="#ffffff" />
      </mask>
      <g mask={`url(#${id}-m1)`}>
        <polygon points="18,45.07 19.6,45.68 21.2,46.17 22.8,46.44 24.4,46.44 26,46.16 27.6,45.67 29.2,45.06 30.8,44.45 32.4,43.97 34,43.7 35.6,43.71 37.2,43.99 38.8,44.48 40.4,45.1 42,45.7 43.6,46.18 45.2,46.44 46.8,46.43 48.4,46.15 50,45.65 51.6,45.04 53.2,44.43 54.8,43.95 56.4,43.7 58,43.72 59.6,44.01 61.2,44.51 62.8,45.12 64.4,45.72 66,46.2 67.6,46.45 69.2,46.42 70.8,46.13 72.4,45.63 74,45.01 75.6,44.41 77.2,43.94 78.8,43.69 80.4,43.72 82,44.02 82,86.4 18,86.4" fill="#fad65c" />
      </g>
      <polygon points="50,24.24 53.14,24.36 56.24,24.73 59.29,25.35 62.25,26.2 65.08,27.28 67.78,28.58 70.3,30.09 72.63,31.78 74.74,33.66 76.61,35.69 78.22,37.86 79.56,40.14 80.62,42.52 81.39,44.97 81.85,47.48 82,50 81.85,52.74 81.39,55.46 80.62,58.13 79.56,60.72 78.22,63.2 76.61,65.56 74.74,67.76 72.63,69.8 67.49,72.28 62.87,74.62 59.51,76.64 57.29,78.32 56.03,79.64 55.5,80.59 55.4,81.17 50,81.36 44.6,81.17 44.5,80.59 43.97,79.64 42.71,78.32 40.49,76.64 37.13,74.62 32.51,72.28 27.37,69.8 25.26,67.76 23.39,65.56 21.78,63.2 20.44,60.72 19.38,58.13 18.61,55.46 18.15,52.74 18,50 18.15,47.48 18.61,44.97 19.38,42.52 20.44,40.14 21.78,37.86 23.39,35.69 25.26,33.66 27.37,31.78 29.7,30.09 32.22,28.58 34.92,27.28 37.75,26.2 40.71,25.35 43.76,24.73 46.86,24.36 50,24.24" strokeWidth={2} fill="none" strokeLinejoin="round" stroke="#c45c56" />
      <polygon points="47.5,66 46.68,69.14 42.87,69.96 39.44,69.55 35.71,67.83 37.96,64.82 39.06,61.93 43.04,61.29 45.74,63.49" fill="#78716c" />
      <polygon points="47.5,66 46.68,69.14 42.87,69.96 39.44,69.55 35.71,67.83 37.96,64.82 39.06,61.93 43.04,61.29 45.74,63.49" strokeWidth={0.8} fill="none" strokeLinejoin="round" stroke="#504a46" />
      <polygon points="59.17,68 58.18,70.32 55.32,70.69 52.3,71.36 50.72,69.17 51.48,67.05 52.22,64.53 55.41,64.91 57.74,65.98" fill="#78716c" />
      <polygon points="59.17,68 58.18,70.32 55.32,70.69 52.3,71.36 50.72,69.17 51.48,67.05 52.22,64.53 55.41,64.91 57.74,65.98" strokeWidth={0.8} fill="none" strokeLinejoin="round" stroke="#504a46" />
      <polygon points="63.15,63 61.82,64.63 59.93,65.44 57.31,65.89 56.85,63.74 56.05,62.03 57.51,60.39 59.92,60.64 62,61.25" fill="#78716c" />
      <polygon points="63.15,63 61.82,64.63 59.93,65.44 57.31,65.89 56.85,63.74 56.05,62.03 57.51,60.39 59.92,60.64 62,61.25" strokeWidth={0.8} fill="none" strokeLinejoin="round" stroke="#504a46" />
      <ellipse cx={38} cy={40} rx={6} ry={3.6} fill="#16a34a" />
      <polyline points="44,40 46.2,41.35 48.4,41.45 50.6,40.23 52.8,38.79" strokeWidth={1.1} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#16a34a" />
      <ellipse cx={62.27} cy={35.08} rx={6} ry={3.6} fill="#16a34a" />
      <polyline points="68.27,35.08 70.47,36.43 72.67,36.54 74.87,35.31 77.07,33.87" strokeWidth={1.1} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#16a34a" />
    </>
  ),
  thermometer: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={42} y={14} width={16} height={60} rx={8} fill="#ffffff" />
      <rect x={42.8} y={14.8} width={14.4} height={58.4} rx={7.2} strokeWidth={1.6} fill="none" stroke="#475569" />
      <circle cx={50} cy={76} r={11} fill="#dc2626" />
      <circle cx={50} cy={76} r={10.2} strokeWidth={1.6} fill="none" stroke="#475569" />
      <rect x={46} y={21.78} width={8} height={54.22} rx={4} fill="#dc2626" />
      <circle cx={50} cy={76} r={8} fill="#dc2626" />
      <polyline points="60,28.8 68,28.8" strokeWidth={2.2} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#dc2626" />
      <text x={76} y={28.8} fontSize={10} fill="#dc2626" textAnchor="middle" dominantBaseline="central" fontFamily={FONT_HEAD} fontWeight={900}>{label || "38°"}</text>
      <polyline points="42,26 46,26" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <polyline points="42,36 46,36" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <polyline points="42,46 46,46" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <polyline points="42,56 46,56" strokeWidth={1} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke="#94a3b8" />
      <path d="M34.78 70.46A16.20 16.20 0 0 1 65.22 70.46" strokeWidth={1.6} fill="none" stroke={mix(a, "#f2adac", 0.91)} />
    </>
  ),
  ultrasound: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <ellipse cx={62} cy={64} rx={16} ry={12} fill="#e68468" />
      <ellipse cx={62} cy={64} rx={15.3} ry={11.3} strokeWidth={1.4} fill="none" stroke="#a04038" />
      <path d="M36.66 31.79A6.90 6.90 0 0 1 31.79 36.66" strokeWidth={2.2} fill="none" stroke={a} />
      <path d="M47.61 34.72A18.23 18.23 0 0 1 34.72 47.61" strokeWidth={2.2} fill="none" stroke={mix(a, "#fffefc", 0.29)} />
      <path d="M58.56 37.65A29.57 29.57 0 0 1 37.65 58.56" strokeWidth={2.2} fill="none" stroke={mix(a, "#ffffff", 0.57)} />
      <polygon points="13.03,21.51 21.51,13.03 37.78,25.05 25.05,37.78" fill="#475569" />
      <circle cx={30} cy={30} r={6} fill={a} />
      <polyline points="48,64 76,64" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
    </>
  ),
  urgency: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <circle cx={46} cy={54} r={27} fill="#ffffff" />
      <circle cx={46} cy={54} r={25} strokeWidth={4} fill="none" stroke={a} />
      <polyline points="68,54 71,54" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="65.05,65 67.65,66.5" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="57,73.05 58.5,75.65" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="46,76 46,79" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="35,73.05 33.5,75.65" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="26.95,65 24.35,66.5" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="24,54 21,54" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="26.95,43 24.35,41.5" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="35,34.95 33.5,32.35" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="46,32 46,29" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="57,34.95 58.5,32.35" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="65.05,43 67.65,41.5" strokeWidth={1.6} fill="none" strokeLinejoin="round" strokeLinecap="butt" stroke={mix(a, "#fefeff", 0.55)} />
      <polyline points="46,54 46,35" strokeWidth={3} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#1e293b" />
      <polyline points="46,54 46,42" strokeWidth={4} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#1e293b" />
      <circle cx={46} cy={54} r={3.2} fill={a} />
      <circle cx={76} cy={26} r={11.1} fill="#dc2626" />
      <text x={76} y={26.5} fontSize={15.72} fill="#ffffff" textAnchor="middle" dominantBaseline="central" fontFamily={FONT_HEAD} fontWeight={900}>!</text>
    </>
  ),
  water_glass: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <polygon points="30,26 70,26 65,84 35,84" fill="#f0f9ff" />
      <polygon points="31.12,39 33.48,39.77 35.84,40.18 38.2,40.04 40.56,39.4 42.92,38.58 45.28,37.95 47.64,37.82 50,38.24 52.36,39.02 54.72,39.79 57.08,40.19 59.44,40.03 61.8,39.38 64.16,38.56 66.52,37.94 68.88,37.82 65,83.5 35,83.5" fill="#38a0e6" />
      <polygon points="30,26 70,26 65,84 35,84" strokeWidth={2} fill="none" strokeLinejoin="round" stroke="#307cb3" />
      <polyline points="38,34 40,74" strokeWidth={2} fill="none" strokeLinejoin="round" strokeLinecap="round" stroke="#ffffff" />
      <polygon points="46.6,6 46.62,6.38 46.69,6.76 46.79,7.12 46.94,7.48 47.12,7.81 47.34,8.12 47.6,8.4 47.88,8.66 48.19,8.88 48.52,9.06 48.88,9.21 49.24,9.31 49.62,9.38 50,9.4 50.38,9.38 50.76,9.31 51.12,9.21 51.48,9.06 51.81,8.88 52.12,8.66 52.4,8.4 52.66,8.12 52.88,7.81 53.06,7.48 53.21,7.12 53.31,6.76 53.38,6.38 53.4,6 52.11,4.13 50,-0.46 47.89,4.13" fill="#38a0e6" />
    </>
  ),
  weak_stream: ({ a, label, id }) => (
    <>
      <circle cx={50} cy={50} r={48} fill={mix(a, "#ffffff", 0.86)} />
      <circle cx={50} cy={50} r={47.2} strokeWidth={1.6} fill="none" stroke={mix(a, "#fefeff", 0.55)} />
      <rect x={10} y={24} width={44} height={14} rx={7} fill="#eea698" />
      <rect x={10.7} y={24.7} width={42.6} height={12.6} rx={6.3} strokeWidth={1.4} fill="none" stroke="#c45c56" />
      <rect x={44} y={27} width={10} height={8} rx={3} fill="#c45c56" />
      <polygon points="46.2,44 46.22,44.43 46.3,44.85 46.41,45.26 46.58,45.65 46.78,46.02 47.03,46.37 47.31,46.69 47.63,46.97 47.98,47.22 48.35,47.42 48.74,47.59 49.15,47.7 49.57,47.78 50,47.8 50.43,47.78 50.85,47.7 51.26,47.59 51.65,47.42 52.02,47.22 52.37,46.97 52.69,46.69 52.97,46.37 53.22,46.02 53.42,45.65 53.59,45.26 53.7,44.85 53.78,44.43 53.8,44 52.36,41.91 50,36.78 47.64,41.91" fill="#e2b028" />
      <polygon points="46.4,56.67 46.42,57.07 46.49,57.47 46.6,57.86 46.76,58.23 46.95,58.58 47.19,58.91 47.45,59.21 47.76,59.48 48.08,59.71 48.44,59.91 48.81,60.06 49.2,60.18 49.6,60.24 50,60.27 50.4,60.24 50.8,60.18 51.19,60.06 51.56,59.91 51.92,59.71 52.24,59.48 52.55,59.21 52.81,58.91 53.05,58.58 53.24,58.23 53.4,57.86 53.51,57.47 53.58,57.07 53.6,56.67 52.23,54.69 50,49.83 47.77,54.69" fill="#e2b028" />
      <polygon points="46.6,69.33 46.62,69.71 46.69,70.09 46.79,70.46 46.94,70.81 47.12,71.14 47.34,71.45 47.6,71.74 47.88,71.99 48.19,72.21 48.52,72.4 48.88,72.54 49.24,72.65 49.62,72.71 50,72.73 50.38,72.71 50.76,72.65 51.12,72.54 51.48,72.4 51.81,72.21 52.12,71.99 52.4,71.74 52.66,71.45 52.88,71.14 53.06,70.81 53.21,70.46 53.31,70.09 53.38,69.71 53.4,69.33 52.11,67.46 50,62.87 47.89,67.46" fill="#e2b028" />
      <ellipse cx={50} cy={86} rx={16} ry={3.2} fill={mix(a, "#fce390", 0.95)} />
      <rect x={66} y={60} width={5} height={14} rx={1.5} fill={a} />
      <rect x={73} y={53} width={5} height={21} rx={1.5} fill={mix(a, "#fefeff", 0.55)} />
      <rect x={80} y={46} width={5} height={28} rx={1.5} fill={mix(a, "#fefeff", 0.55)} />
    </>
  ),
};

export const MED_ICON_NAMES = Object.keys(MED_ICONS);

let seq = 0;

export const MedIcon: React.FC<{ name: string; accent: string; label?: string; size?: number | string; style?: React.CSSProperties }> = ({
  name,
  accent,
  label,
  size = "100%",
  style,
}) => {
  const id = React.useMemo(() => `mi${++seq}`, []);
  const Icon = MED_ICONS[name];
  if (!Icon) return null;
  return (
    <svg viewBox="0 0 100 100" width={size} height={size} style={style}>
      <Icon a={accent} label={label} id={id} />
    </svg>
  );
};
