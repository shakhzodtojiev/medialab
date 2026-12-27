/**
 * DocShort: a Short (1080 x 1920), made by itself or cut from a film; the same scenes, objects, style, voice and sounds as
 * a film (video.tsx). Inside the space the apps leave free: y 158 the clinic's name (its projects only) | y 236-1296 the
 * scene | y 1345-1505 the captions, in the project's script, two or three words, the spoken one lit (most people watch
 * without sound). The clinicCall line becomes the vertical clinic card (logo, name, phone, address: medkit/brand.ts).
 */
import React, { useContext } from "react";
import { AbsoluteFill, CalculateMetadataFunction, Img, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { CLINIC, CLINIC_LATIN } from "../medkit/brand";
import { filmFrames } from "../medkit/ClinicCard";
import { clamp } from "./kit";
import { ScriptCtx, useLogo, useTx } from "./script";
import { F, look } from "./theme";
import { Video, VideoProps, loadVideo } from "./video";

type Props = VideoProps & { endPill?: string };

export const shortMetadata: CalculateMetadataFunction<Props> = async ({ props }) => {
  const data = await loadVideo(props);
  const fps = data.fps ?? 25;
  return { props: data, fps, width: 1080, height: 1920, durationInFrames: filmFrames(data.durationSec ?? 10, fps, false) };
};

/** The clinic's name at the top, centred. */
const ClinicPill: React.FC = () => {
  const tx = useTx();
  const L = look();
  return (
    <div style={{ position: "absolute", top: 156, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
      <div style={{ padding: "9px 26px", borderRadius: 999, background: L.skin.caption.bg, border: L.skin.caption.border, fontFamily: L.titleFont(0), fontWeight: 800, fontSize: 32, lineHeight: "40px", letterSpacing: "0.04em", color: L.skin.caption.ink }}>{tx("ЯНГИ ЗАМОН · НАВОИЙ")}</div>
    </div>
  );
};

/** The vertical clinic card for the closing clinicCall line. */
const ClinicEnd: React.FC<{ pill?: string }> = ({ pill }) => {
  const tx = useTx();
  const clinic = useContext(ScriptCtx) === "latin" ? CLINIC_LATIN : CLINIC;
  const logo = useLogo();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = (d: number) => clamp(spring({ frame: frame - d, fps, config: { damping: 14, stiffness: 150 } }));
  const float = Math.sin((frame / fps) * 1.3) * 6;
  const L = look();
  const light = parseInt(L.endInk.slice(1, 3), 16) < 128; // a light end page (notebook): dark ink and accent
  const acc = light ? L.modern.accent : L.archive.accent;
  const grad: React.CSSProperties = light ? { color: acc } : { color: "transparent", backgroundImage: L.textGrad, WebkitBackgroundClip: "text", backgroundClip: "text" };
  return (
    <AbsoluteFill style={{ alignItems: "center", paddingTop: 300, background: L.endBg }}>
      <div style={{ width: 330, height: 330, borderRadius: "50%", overflow: "hidden", border: `8px solid ${L.ring}`, boxShadow: "0 0 60px rgba(0,0,0,0.25)", background: "#fff", scale: String(0.6 + 0.4 * pop(0)), opacity: pop(0), translate: `0 ${float}px` }}>
        <Img src={staticFile(logo)} style={{ width: "100%", height: "100%" }} />
      </div>
      <div style={{ marginTop: 46, fontFamily: F.head, fontWeight: 900, fontSize: 92, lineHeight: 1, color: L.endInk, opacity: pop(6), translate: `0 ${(1 - pop(6)) * 30}px` }}>{tx("ЯНГИ ЗАМОН")}</div>
      <div style={{ marginTop: 14, fontFamily: F.head, fontWeight: 800, fontSize: 40, letterSpacing: 3, ...grad, opacity: pop(9) }}>{tx("УРОЛОГИЯ ТИББИЁТ МАРКАЗИ")}</div>
      {pill ? <div style={{ marginTop: 44, padding: "12px 30px", borderRadius: 999, border: `3px solid ${acc}`, fontFamily: F.head, fontWeight: 900, fontSize: 36, color: acc, opacity: pop(14), textAlign: "center", maxWidth: 940 }}>{tx(pill)}</div> : null}
      <div style={{ marginTop: 40, display: "flex", alignItems: "center", gap: 20, padding: "22px 44px", borderRadius: 24, background: L.chip, boxShadow: "0 14px 30px rgba(0,0,0,0.25)", fontFamily: F.head, fontWeight: 900, fontSize: 76, color: L.chipInk, scale: String(0.85 + 0.15 * pop(18)), opacity: pop(18) }}>
        <svg width={44} height={70} viewBox="0 0 40 62"><rect x={3} y={3} width={34} height={56} rx={7} fill="none" stroke={L.chipInk} strokeWidth={5} /><circle cx={20} cy={50} r={3.5} fill={L.chipInk} /></svg>
        {clinic.phone}
      </div>
      <div style={{ marginTop: 34, fontFamily: F.head, fontWeight: 700, fontSize: 36, lineHeight: 1.35, color: L.endInk, textAlign: "center", opacity: pop(24) }}>{clinic.address.map((l) => <div key={l}>{l}</div>)}</div>
    </AbsoluteFill>
  );
};

export const DocShort: React.FC<Props> = (props) => {
  const { fps } = useVideoConfig();
  const end = props.shots?.find((s) => s.kind === "clinicCall")?.start ?? 1e6;
  return (
    <Video
      props={props}
      replace={(s) => (s.kind === "clinicCall" ? <ClinicEnd pill={props.endPill} /> : null)}
      under={props.clinic !== false ? <Sequence name="clinic" durationInFrames={Math.max(1, Math.round(end * fps))}><ClinicPill /></Sequence> : null}
    />
  );
};
