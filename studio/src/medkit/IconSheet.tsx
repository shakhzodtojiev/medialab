/** Every MedKit pictogram in the four accents: the browsable icon library (Still "MedIcons"). */
import React from "react";
import { AbsoluteFill } from "remotion";
import { MED_ICON_NAMES, MedIcon } from "./art/icons";
import { FONT_BODY } from "./theme";

const ACCENTS = ["#2563eb", "#16a34a", "#f59e0b", "#dc2626"];

export const IconSheet: React.FC<{ accent?: string }> = ({ accent }) => (
  <AbsoluteFill style={{ background: "#f8fafc", padding: 30, display: "flex", flexDirection: "row", flexWrap: "wrap", gap: 14, alignContent: "flex-start" }}>
    {MED_ICON_NAMES.map((n, i) => (
      <div key={n} style={{ width: 190, display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
        <MedIcon name={n} accent={accent ?? ACCENTS[i % 4]} size={150} />
        <div style={{ fontFamily: FONT_BODY, fontSize: 18, color: "#334155" }}>{n}</div>
      </div>
    ))}
  </AbsoluteFill>
);
