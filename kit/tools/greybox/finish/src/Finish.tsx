import React from 'react';
import { AbsoluteFill, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

// Broadcast overlay kit copied from the What If Bagel board (video-research/whatifbagel/WHATIFBAGEL-REFERENCE-BOARD.jpg):
// navy scorebug with team blocks and a gold venue strip, a red-header stat card with gold numbers, small yellow
// lowercase captions with a black outline. Every element is a pure function of the frame.
export type Scorebug = { home: string; away: string; homeScore?: number | string; awayScore?: number | string; homeColor?: string; awayColor?: string;
  period: string; clock: string; venue?: string; from?: number; to?: number };
export type StatCard = { from: number; dur: number; name: string; number?: string; sub?: string; rows: { label: string; value: string }[] };
export type Caption = { from: number; to: number; text: string };
export type FinishProps = { video: string; frames: number; fps: number; width: number; height: number;
  scorebug?: Scorebug; cards?: StatCard[]; captions?: Caption[]; source?: string };

const NAVY = '#14203f', RED = '#c8102e', GOLD = '#f5c518', FONT = 'Inter, "Helvetica Neue", Arial, sans-serif';

const Bug: React.FC<{ b: Scorebug; u: number }> = ({ b, u }) => {
  const f = useCurrentFrame();
  if ((b.from !== undefined && f < b.from) || (b.to !== undefined && f >= b.to)) return null;
  const cell = (txt: string, bg: string, w: number, fg = '#fff') => (
    <div style={{ background: bg, color: fg, minWidth: w * u, height: 6 * u, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 800, fontSize: 3.0 * u, whiteSpace: 'nowrap', padding: `0 ${1.2 * u}px` }}>{txt}</div>);
  return (
    <div style={{ position: 'absolute', left: 4 * u, top: 7 * u, fontFamily: FONT, boxShadow: 'none' }}>
      <div style={{ display: 'flex' }}>
        {cell(b.home, b.homeColor || NAVY, 16)}{b.homeScore !== undefined ? cell(String(b.homeScore), b.homeColor || NAVY, 7, GOLD) : null}
        {cell(b.away, b.awayColor || '#d6337f', 16)}{b.awayScore !== undefined ? cell(String(b.awayScore), b.awayColor || '#d6337f', 7, GOLD) : null}
        {cell(b.period, '#0b1226', 10)}{cell(b.clock, '#0b1226', 12, GOLD)}
      </div>
      {b.venue ? <div style={{ background: GOLD, color: NAVY, fontWeight: 800, fontSize: 1.9 * u, padding: `${0.5 * u}px ${1.5 * u}px`, textTransform: 'uppercase', letterSpacing: 0.1 * u }}>{b.venue}</div> : null}
    </div>);
};

const Card: React.FC<{ c: StatCard; u: number }> = ({ c, u }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  if (f < c.from || f >= c.from + c.dur) return null;
  const inn = spring({ frame: f - c.from, fps, config: { damping: 16, stiffness: 160 } });
  const out = interpolate(f, [c.from + c.dur - 6, c.from + c.dur], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <div style={{ position: 'absolute', left: 6 * u, right: 6 * u, bottom: 22 * u, fontFamily: FONT, opacity: out,
      transform: `translateY(${(1 - inn) * 12 * u}px)`, border: `${0.5 * u}px solid #0b1226` }}>
      <div style={{ background: RED, color: '#fff', padding: `${1.6 * u}px ${3 * u}px`, display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 2 * u }}>
        <div style={{ minWidth: 0 }}>
          <div style={{ fontWeight: 900, fontSize: 4.2 * u, textTransform: 'uppercase', lineHeight: 1.05 }}>{c.name}</div>
          {c.sub ? <div style={{ fontWeight: 700, fontSize: 2.4 * u, textTransform: 'uppercase', marginTop: 0.8 * u }}>{c.sub}</div> : null}
        </div>
        {c.number ? <div style={{ fontWeight: 900, fontSize: 5 * u }}>{c.number}</div> : null}
      </div>
      {c.rows.map((r, i) => {
        const v = spring({ frame: f - c.from - 6 - i * 4, fps, config: { damping: 20 } });
        return (
          <div key={i} style={{ background: NAVY, color: '#fff', padding: `${1.6 * u}px ${3 * u}px`, display: 'flex', justifyContent: 'space-between',
            borderTop: i ? `${0.2 * u}px solid #2b3a66` : undefined, opacity: v }}>
            <span style={{ fontWeight: 800, fontSize: 3.6 * u, textTransform: 'uppercase' }}>{r.label}</span>
            <span style={{ fontWeight: 900, fontSize: 4.4 * u, color: GOLD }}>{r.value}</span>
          </div>);
      })}
    </div>);
};

const Captions: React.FC<{ list: Caption[]; u: number }> = ({ list, u }) => {
  const f = useCurrentFrame();
  const c = list.find((x) => f >= x.from && f < x.to);
  if (!c) return null;
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, top: '66%', textAlign: 'center', fontFamily: FONT, fontWeight: 800,
      fontSize: 4.2 * u, color: '#ffe14d', textTransform: 'lowercase', WebkitTextStroke: `${0.45 * u}px #000`, paintOrder: 'stroke' }}>{c.text}</div>);
};

export const Finish: React.FC<FinishProps> = (p) => {
  const { width } = useVideoConfig();
  const u = width / 100; // 1 unit = 1% of the width, so the kit scales with 9:16 or 16:9
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <OffthreadVideo src={staticFile(p.video)} />
      {p.scorebug ? <Bug b={p.scorebug} u={u} /> : null}
      {(p.cards || []).map((c, i) => <Card key={i} c={c} u={u} />)}
      {p.captions ? <Captions list={p.captions} u={u} /> : null}
      {p.source ? <div style={{ position: 'absolute', right: 2 * u, bottom: 1.5 * u, color: 'rgba(255,255,255,0.75)', fontFamily: FONT, fontSize: 1.7 * u }}>{p.source}</div> : null}
    </AbsoluteFill>);
};
