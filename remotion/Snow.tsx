import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";

// 2026-12-24 EP22 나르바: 화면 위로 몰아치는 눈보라 — 장면 visual.snow = true | { n, wind, fall, op, haze }
// 지도에서 서쪽(왼쪽)→동쪽(오른쪽)으로 부는 바람. frame 기반 결정론 (Math.random·Date.now 없음)
const h = (i: number, k: number) => {
  const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453;
  return x - Math.floor(x);
};
const mod = (a: number, b: number) => ((a % b) + b) % b;

export const SnowOverlay: React.FC<{ snow: any }> = ({ snow }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const o = snow === true ? {} : snow;
  const n = o.n ?? 190,
    wind = o.wind ?? 900,
    fall = o.fall ?? 300,
    op = o.op ?? 0.8;
  const t = f / fps;
  const W = 2120,
    H = 1200;
  const gust = 1 + 0.18 * Math.sin(t * 0.9);
  const layers = [0, 1, 2].map((L) => {
    let d = "";
    const k = [0.55, 0.85, 1.25][L];
    for (let i = L; i < n; i += 3) {
      const v = k * (0.8 + 0.4 * h(i, 3));
      const x = mod(h(i, 1) * W + wind * v * t, W) - 100;
      const y = mod(h(i, 2) * H + fall * v * t + 14 * Math.sin(t * 2 + i), H) - 60;
      const len = 0.022 * v;
      d += `M${x.toFixed(1)},${y.toFixed(1)}l${(-wind * len * gust).toFixed(1)},${(-fall * len).toFixed(1)}`;
    }
    return <path key={L} d={d} stroke="#ffffff" strokeWidth={[2.4, 4, 6.5][L]} strokeOpacity={[0.75, 0.85, 0.7][L] * op} strokeLinecap="round" fill="none" />;
  });
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: `rgba(225,234,244,${o.haze ?? 0.13})` }} />
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">{layers}</svg>
    </AbsoluteFill>
  );
};
