import React from "react";
import { BRAND } from "./theme";
import { springAt } from "../animation/timing";

/** clip-08 v2 props («Điện thoại úp bàn»). L-050: meaning by objects + actions + scale, no word drawn inside any image
 *  (every on-screen word stays a template overlay). Accent is reserved for the thing that CHANGES (the phone / the stack that grows).
 *  Times are scene seconds, shifted by build-final for the *At keys listed in C08_TIME_KEYS (and `mv` rows).
 *  Shot-card ports (see skills/video-shotcraft, resources/refs/video-shotcraft/INTEGRATION.md): contact-shadow-lift
 *  (ui-entrance/element-body-moves, A: shadow is its own layer at the surface, never a box-shadow of the object),
 *  before-after-slider-scrub idea reduced to two matched columns (same layout, same eye level). */
const { ink, paper, soft, accent, muted } = BRAND;
type P = Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
const cl = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lin = (t: number, at: number, d: number) => cl((t - at) / Math.max(1e-3, d));
const eo = (u: number) => 1 - Math.pow(1 - u, 3);
const ei = (u: number) => u * u * u;
const pop = (t: number, at: number) => (t < at ? 0 : Math.min(1.1, springAt(t - at, 18, 9)));

/** Phone seen from above, FACE-DOWN: black back, camera bump, one accent lens (the only accent on it).
 *  `h` = height above the surface in px (0 = lying flat). The contact shadow is drawn at the surface, so it grows, blurs, fades and drifts as `h` rises. */
export const PhoneBack: React.FC<{ h?: number; w?: number; hh?: number; shadowOp?: number }> = ({ h = 0, w = 150, hh = 260, shadowOp = 1 }) => {
  const sh = 1 + h / 160;
  return <g>
    <g transform={`translate(${h * 0.18} ${h * 0.12})`} opacity={shadowOp * cl(0.34 - h / 380, 0.08)}>
      <rect x={-w / 2 * sh} y={-hh / 2 * sh + 10} width={w * sh} height={hh * sh} rx={30 * sh} fill={ink} />
    </g>
    <g transform={`translate(0 ${-h})`}>
      <rect x={-w / 2} y={-hh / 2} width={w} height={hh} rx={30} fill={ink} stroke={ink} strokeWidth={8} />
      <rect x={-w / 2 + 8} y={-hh / 2 + 8} width={w - 16} height={hh - 16} rx={24} fill="none" stroke={soft} strokeWidth={3} opacity={0.5} />
      <rect x={-w / 2 + 16} y={-hh / 2 + 16} width={62} height={62} rx={18} fill="#2a2a2a" stroke={muted} strokeWidth={3} />
      <circle cx={-w / 2 + 34} cy={-hh / 2 + 34} r={11} fill={accent} />
      <circle cx={-w / 2 + 60} cy={-hh / 2 + 60} r={9} fill={paper} opacity={0.75} />
    </g>
  </g>;
};

/** The hero phone: drops face-down on the surface (thud squash), optional glance pulses, optional lift (contact-shadow-lift), position keys `mv` live on the dispatcher.
 *  at: drop start. dropFrom: start height px. glanceAt: [t…] each = one short accent sight-line pulse (the eye going to the back of the phone).
 *  liftAt/liftDur/lift: rise `lift` px. fadeAt/fadeDur: dissolve (handed to another prop). */
export const Phone8: React.FC<{ p: P; t: number }> = ({ p, t }) => {
  const at = p.at ?? 0; if (t < at) return null;
  const d = 0.26, from = p.dropFrom ?? 560;
  const u = lin(t, at, d);
  let h = u < 1 ? from * (1 - ei(u)) : 0;
  const land = t - (at + d);
  const squash = land > 0 && land < 0.2 ? 1 - 0.07 * Math.sin((land / 0.2) * Math.PI) : 1;
  const thud = land > 0 && land < 0.35 ? (1 - land / 0.35) : 0;
  if (p.liftAt != null) h += (p.lift ?? 48) * eo(lin(t, p.liftAt, p.liftDur ?? 0.35));
  const op = p.fadeAt != null ? 1 - lin(t, p.fadeAt, p.fadeDur ?? 0.4) : 1; if (op <= 0) return null;
  const gl: number[] = p.glanceAt ?? [];
  return <g opacity={op}>
    {thud > 0 && <ellipse cx={0} cy={0} rx={150 + 90 * (1 - thud)} ry={210 + 90 * (1 - thud)} fill="none" stroke={ink} strokeWidth={5} opacity={0.35 * thud} />}
    <g transform={`scale(1 ${squash})`}><PhoneBack h={h} /></g>
    {gl.map((g, i) => { const v = lin(t, g, 0.4); if (v <= 0 || v >= 1) return null; const a = Math.sin(v * Math.PI);
      return <g key={i} opacity={a} transform={`translate(${-122 + 16 * v} ${-90 + (i % 3) * 70})`}>
        <path d="M-92,0 H-20" stroke={accent} strokeWidth={9} strokeLinecap="round" strokeDasharray="20 14" />
        <path d="M-34,-17 L-12,0 L-34,17" fill="none" stroke={accent} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
      </g>; })}
  </g>;
};

const Card: React.FC<{ y: number; fill: string; k: number; w?: number }> = ({ y, fill, k, w = 170 }) => k <= 0 ? null : <g transform={`translate(0 ${y - (1 - Math.min(k, 1)) * 90}) scale(${Math.min(1, 0.7 + 0.3 * k)})`} opacity={Math.min(1, k * 1.6)}>
  <rect x={-w / 2 + 5} y={-15 + 6} width={w} height={32} rx={9} fill={ink} />
  <rect x={-w / 2} y={-16} width={w} height={32} rx={9} fill={fill} stroke={ink} strokeWidth={6} />
  <path d={`M${-w / 2 + 22},0 H${-w / 2 + 70}`} stroke={ink} strokeWidth={5} strokeLinecap="round" opacity={0.28} />
</g>;

/** One experiment column: scene on top (desk + phone, or doorway + phone), a stack of answer cards below.
 *  Stack height is a SCHEMATIC of «nhớ bài tệ hơn», not data: no numbers anywhere. */
const Col: React.FC<{ kind: "desk" | "room"; n: number; at: number; t: number; extra: number; extraAt: number; phone?: React.ReactNode; mark?: number }> = ({ kind, n, at, t, extra, extraAt, phone, mark }) => {
  const baseY = 250, ch = 38;
  return <g>
    {kind === "desk" ? <g>
      <rect x={-92} y={-58} width={184} height={16} rx={7} fill={ink} />
      <path d="M-72,-42 V30 M72,-42 V30" stroke={ink} strokeWidth={14} strokeLinecap="round" />
    </g> : <g>
      <path d="M-84,40 V-96 a84,84 0 0 1 168,0 V40 Z" fill={soft} stroke={ink} strokeWidth={10} strokeLinejoin="round" />
      <path d="M-84,40 H84" stroke={ink} strokeWidth={14} strokeLinecap="round" />
    </g>}
    {phone}
    <path d={`M-96,${baseY + 22} H96`} stroke={ink} strokeWidth={8} strokeLinecap="round" />
    {Array.from({ length: n }, (_, i) => <Card key={i} y={baseY - i * ch} fill={i % 2 ? soft : paper} k={lin(t, at + i * 0.13, 0.28)} />)}
    {Array.from({ length: extra }, (_, i) => <Card key={`x${i}`} y={baseY - (n + i) * ch} fill={accent} k={lin(t, extraAt + i * 0.15, 0.3)} />)}
    {mark != null && <path d={`M-100,${baseY - (n - 1) * ch - 30} H100`} stroke={accent} strokeWidth={5} strokeDasharray="12 10" opacity={0.9 * pop(t, mark)} />}
  </g>;
};

/** b04b + b05: two matched columns (same layout, same eye level), desk vs other room.
 *  at: panel in · roomAt: right column in · growAt: both stacks grow (left stays shorter) ·
 *  switchAt: power toggle flips off (stack does NOT change; a dashed level line marks «không đổi») ·
 *  fixAt: LEFT phone lifts and leaves (contact-shadow-lift), left stack grows two accent cards to match the right one. */
export const Exp8: React.FC<{ p: P; t: number }> = ({ p, t }) => {
  const at = p.at ?? 0; const k = pop(t, at); if (k <= 0) return null;
  const roomAt = p.roomAt ?? at + 0.5, growAt = p.growAt ?? roomAt + 0.7, growBAt = p.growBAt ?? growAt;
  const sw = p.switchAt, fx = p.fixAt;
  const lift = fx != null ? 56 * eo(lin(t, fx, 0.4)) : 0;
  const gone = fx != null ? lin(t, fx + 0.25, 0.45) : 0;
  const leftPhone = <g transform={`translate(${gone * 150} ${-12 - gone * 70})`} opacity={1 - gone}><g transform="translate(0 -88) scale(0.34)"><PhoneBack h={lift / 0.34} /></g></g>;
  const rightPhone = <g transform="translate(0 -10) scale(0.3)"><PhoneBack h={0} /></g>;
  const swv = sw != null ? eo(lin(t, sw, 0.25)) : 0;
  return <g transform={`scale(${k})`}>
    <rect x={-250} y={-300} width={500} height={620} rx={34} fill={ink} transform="translate(9 12)" />
    <rect x={-250} y={-300} width={500} height={620} rx={34} fill={paper} stroke={ink} strokeWidth={10} />
    <path d="M0,-250 V290" stroke={soft} strokeWidth={6} strokeDasharray="14 12" />
    <g transform="translate(-125 -150)"><Col kind="desk" n={3} at={growAt} t={t} extra={fx != null ? 2 : 0} extraAt={(fx ?? 0) + 0.6} phone={leftPhone} mark={sw != null ? sw + 0.4 : undefined} /></g>
    {t >= roomAt && <g transform={`translate(125 -150) scale(${pop(t, roomAt)})`}><Col kind="room" n={5} at={growBAt} t={t} extra={0} extraAt={0} phone={rightPhone} /></g>}
    {sw != null && t >= sw - 0.15 && lin(t, sw - 0.15, 0.2) > 0 && (fx == null || t < fx + 0.1) && <g transform="translate(-125 -10)" opacity={lin(t, sw - 0.15, 0.2)}>
      <rect x={-52} y={-24} width={104} height={48} rx={24} fill={swv > 0.5 ? soft : accent} stroke={ink} strokeWidth={6} />
      <circle cx={26 - 52 * swv} cy={0} r={17} fill={paper} stroke={ink} strokeWidth={6} />
    </g>}
  </g>;
};

/** b06a: the phone's new home. Doorway on the right, cable from a wall socket, plug snaps on `plugAt` (accent spark), phone appears charging at `phoneAt`.
 *  The empty desk is the page background («desk»), this prop adds only the door. */
export const Door8: React.FC<{ p: P; t: number }> = ({ p, t }) => {
  const at = p.at ?? 0; const k = pop(t, at); if (k <= 0) return null;
  const phoneAt = p.phoneAt ?? at + 0.4, plugAt = p.plugAt ?? phoneAt + 0.4;
  const ph = pop(t, phoneAt), sp = lin(t, plugAt, 0.35);
  return <g transform={`scale(${k})`}>
    <path d="M-130,260 V-190 a130,130 0 0 1 260,0 V260 Z" fill={soft} stroke={ink} strokeWidth={12} strokeLinejoin="round" />
    <path d="M-130,260 H130" stroke={ink} strokeWidth={16} strokeLinecap="round" />
    <rect x={92} y={150} width={38} height={54} rx={9} fill={paper} stroke={ink} strokeWidth={6} />
    <circle cx={106} cy={168} r={4} fill={ink} /><circle cx={116} cy={168} r={4} fill={ink} />
    {ph > 0 && <g transform={`translate(-20 130) scale(${0.62 * ph})`}><PhoneBack /></g>}
    {t >= plugAt && <path d={`M-20,130 C40,150 70,200 104,${205 - 28 * eo(lin(t, plugAt - 0.2, 0.2))}`} fill="none" stroke={ink} strokeWidth={8} strokeLinecap="round" />}
    {sp > 0 && sp < 1 && <g transform="translate(104 190)" opacity={1 - sp}><circle r={22 + 44 * sp} fill="none" stroke={accent} strokeWidth={8} />{[0, 60, 120, 180, 240, 300].map((a) => <path key={a} d="M34,0 H52" stroke={accent} strokeWidth={7} strokeLinecap="round" transform={`rotate(${a}) translate(${26 * sp} 0)`} />)}</g>}
  </g>;
};

export const C08_KINDS: Record<string, React.FC<{ p: P; t: number }>> = { phone8: Phone8, exp8: Exp8, door8: Door8 };
export const C08_ABS = new Set<string>();
/** build-final shifts these keys (scene s relative to the first line start) in addition to at/until/tearAt/dropAt. */
export const C08_TIME_KEYS = ["roomAt", "growAt", "switchAt", "fixAt", "phoneAt", "plugAt", "liftAt", "fadeAt", "glanceAt"];
