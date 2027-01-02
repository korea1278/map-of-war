import React, { useEffect, useState } from "react";
import "@fontsource/montserrat/900.css";
import { AbsoluteFill, continueRender, delayRender, getStaticFiles, Img, staticFile } from "remotion";
import "@fontsource/black-han-sans/400.css";
import "@fontsource/bebas-neue/400.css";
import { C, F, setLang } from "./theme";
import { MAPT, MapThumb } from "./MapThumb";
import { FRONT, FrontThumb, NAKTONG_FRONT } from "./FrontThumb";
import { HitThumb, HitBubble, HitFocus, HitLabel, HitTagStyle } from "./HitThumb";

/* =====================================================================================
 * ★ 썸네일 표준 v4 — '스토리텔링 꼴라주 + 3D 몬스터 타이포' (2026-11-02 사용자 지시서, EP15 낙동강·EP16 도솔산부터)
 *   레퍼런스: 별별역사(215만 조회수) 썸네일 구조. 1920×1080 픽셀 단위 그대로.
 *   [최상단] 네온 레드 인용구 배너 (top 25, 40px, 4px 검정 외곽선)
 *   [중단 좌] 핵심 인물 고대비 흑백 누끼 (left 30, bottom 350) + 입가 말풍선 + 15도 붉은 사각 직인
 *   [중단 우] 흑백 전장 지도 + 붉은 반투명 타깃 하이라이트 + 대형 군기 + 3D 골드 돌격 화살표 3개
 *   [하단 45%] 칠흑 블랙 딤 (#000 0% → #000 65% → .9 85% → 투명)
 *   [최하단] 2줄 3D 몬스터 텍스트 — Black Han Sans, Line1 96 흰색 / Line2 114 레드 #FF2222,
 *            line-height 1.02, 자간 -4px, 두 줄 비율 그대로 가장 긴 줄이 화면 폭 95%를 채우도록 자동 배율
 *   에피소드는 COLLAGE 표에 한 줄 → 한국어 A안이 이 디자인으로 렌더 (FRONT·MAPT보다 우선)
 * ===================================================================================== */
type CLL = [number, number];
type FlagKind = "kr" | "nk" | "marine" | "cn" | "uk" | "et";
export type CollageDef = {
  quote: string;
  person: { src: string; h: number; w: number; pos?: string; filter?: string };
  // tailStyle "short" (EP19 피드백): 얼굴·목을 가로지르는 긴 꼬리 대신 말풍선 좌측 하단에 15~20px 짧은 삼각 꼬리만 (뺨·귀 옆 여백 방향). tail 좌표는 무시
  bubble: { text: string; x: number; y: number; tail: [number, number]; size?: number; tailStyle?: "long" | "short" };
  stamp: { text: string; x: number; y: number; rot?: number; size?: number };
  map: {
    rasters: string[];
    view: { center: CLL; span: number };
    red: CLL[]; // 타깃(적) 영역 — 붉은 반투명
    blue?: CLL[]; // 아군 방어선 (푸른 라인)
    arrows: CLL[][]; // 3D 골드 화살표 (각 경로 마지막 점이 화살촉)
    arrowW?: number;
    flags: { kind: FlagKind; at: CLL; h: number; rot?: number }[];
    outline?: boolean; // 붉은 영역 경계선 (육지 안 전선일 때)
  };
  line1: string;
  line2: string;
  sizes?: [number, number]; // EP18: Line1·Line2 기준 크기 비율 (기본 96:114) — 공통 배율로 화면 폭 95%에 맞춤
  alt?: { quote?: string; line1?: string; line2?: string }; // EP19: 카피 시안 A2 (같은 배경·인물, 문구만 교체 — 사료 확인 수치 버전)
  dim?: string; // EP19: 하단 블랙 딤 그라데이션 덮어쓰기 (높이 압축 — 지형·인물 어깨선이 Line 1 바로 위까지 비치게)
};

const NAK_ENEMY_CLOSE: CLL[] = [[128.3, 34.0], [125.0, 34.0], [124.0, 39.5], [124.0, 44.0], [131.5, 44.0], [129.42, 38.2], [129.42, 36.42]];

export const COLLAGE: Record<string, CollageDef> = {
  // EP15 낙동강 전선 최후의 사수 (ep15-naktong)
  naktong: {
    quote: "마지막 방어선이 뚫리면 대한민국은 영원히 끝난다",
    person: { src: "ep/naktong/ai/thumb_subject.png", h: 690, w: 560, pos: "50% 0%" },
    bubble: { text: "더 이상 물러설 곳은 없다!", x: 560, y: 150, tail: [372, 332] },
    stamp: { text: "사수", x: 470, y: 560, rot: -15 },
    map: {
      rasters: ["korea", "south"],
      view: { center: [125.39, 35.87], span: 13 },
      red: [...NAKTONG_FRONT, ...NAK_ENEMY_CLOSE],
      blue: NAKTONG_FRONT,
      arrows: [
        [[126.95, 37.5], [127.45, 36.8], [128.22, 36.24]],
        [[128.6, 37.55], [128.8, 37.05], [128.72, 36.5]],
        [[126.9, 36.3], [127.45, 35.8], [128.26, 35.68]],
      ],
      arrowW: 34,
      flags: [
        { kind: "nk", at: [128.2, 37.85], h: 84, rot: -4 },
        { kind: "kr", at: [129.15, 35.95], h: 70, rot: 3 },
      ],
    },
    line1: "서울도 대전도 다 털렸는데",
    line2: "‘낙동강’ 하나로 어떻게 버텼을까?",
  },
  // EP16 도솔산 1,148m 암벽 혈전 (ep16-dosolsan)
  "ep16-dosolsan": {
    quote: "미 해병대도 포기한 악마의 암벽 요새",
    person: { src: "ep/ep16-dosolsan/ai/thumb_cut.png", h: 640, w: 860, pos: "30% 0%" },
    bubble: { text: "야간에 착검하고 올라간다!", x: 540, y: 150, tail: [332, 405] },
    stamp: { text: "탈환", x: 640, y: 590, rot: -15 },
    map: {
      rasters: ["yanggu", "dosol_zoom"],
      view: { center: [128.036, 38.2026], span: 0.36 },
      outline: true,
      red: [[127.95, 38.21], [127.98, 38.212], [128.02, 38.216], [128.05, 38.214], [128.075, 38.209], [128.095, 38.212], [128.112, 38.207], [128.128, 38.202], [128.145, 38.207], [128.165, 38.214], [128.19, 38.219], [128.24, 38.224], [128.3, 38.226], [128.3, 38.4], [127.95, 38.4]],
      blue: [[127.9, 38.195], [128.0, 38.199], [128.06, 38.196], [128.12, 38.193], [128.18, 38.197], [128.3, 38.2]],
      arrows: [
        [[128.0435, 38.188], [128.055, 38.205], [128.0716, 38.227]],
        [[128.1, 38.186], [128.1, 38.206], [128.1, 38.229]],
        [[128.156, 38.188], [128.145, 38.205], [128.128, 38.227]],
      ],
      arrowW: 38,
      flags: [{ kind: "marine", at: [128.1, 38.2385], h: 104, rot: -3 }],
    },
    line1: "미 해병대도 피 흘리며 후퇴했는데",
    line2: "한국 해병은 ‘바위산’을 어떻게 뚫었을까?",
  },
  // EP17 금성 전투 (1953) — 휴전 직전 최후의 결전 (ep17-kumsong)
  "ep17-kumsong": {
    quote: "휴전 서명 14일 전, 24만 대군이 쏟아졌다",
    person: { src: "ep/ep17-kumsong/ai/thumb_cut.png", h: 690, w: 560, pos: "50% 0%" },
    bubble: { text: "휴전 전에 땅 한 뼘이라도\n더 파고들어라!", x: 560, y: 110, tail: [336, 428], size: 42 },
    stamp: { text: "총공세", x: 450, y: 560, rot: -15 },
    map: {
      rasters: ["korea", "kumsong", "kumsong_zoom"],
      view: { center: [127.357, 38.304], span: 1.1 },
      outline: true,
      // 붉은 영역 = 빼앗긴 금성 돌출부 (7. 13 이전 전선 ~ 금성천 남쪽 휴전선 사이, 약 170㎢)
      red: [[127.38, 38.27], [127.42, 38.29], [127.47, 38.34], [127.51, 38.39], [127.56, 38.425], [127.62, 38.43], [127.68, 38.415], [127.74, 38.38], [127.8, 38.33], [127.86, 38.3],
            [127.82, 38.31], [127.77, 38.322], [127.72, 38.328], [127.68, 38.35], [127.64, 38.36], [127.6, 38.36], [127.55, 38.345], [127.5, 38.325], [127.45, 38.3]],
      blue: [[127.38, 38.27], [127.45, 38.3], [127.5, 38.325], [127.55, 38.345], [127.6, 38.36], [127.64, 38.36], [127.68, 38.35], [127.72, 38.328], [127.77, 38.322], [127.82, 38.31], [127.86, 38.3]],
      arrows: [
        [[127.47, 38.545], [127.495, 38.47], [127.515, 38.395]],
        [[127.62, 38.56], [127.62, 38.49], [127.62, 38.415]],
        [[127.77, 38.535], [127.745, 38.46], [127.72, 38.385]],
      ],
      arrowW: 36,
      flags: [{ kind: "cn", at: [127.79, 38.45], h: 110, rot: -4 }],
    },
    line1: "휴전 14일 전 24만 대군이 몰려왔는데",
    line2: "최후의 ‘금성 돌출부’는 어떻게 지켰을까?",
  },
  // EP18 군우리 전투 & 청천강 철수전 (1950) — 인디언 태형 협곡 (ep18-kunuri) · 사용자 지시서: Line 1 92px / Line 2 112px, 스탬프 15도
  "ep18-kunuri": {
    quote: "10km 외통수 협곡, 위에서 쏟아지는 불지옥을 뚫어라",
    person: { src: "ep/ep18-kunuri/ai/thumb_subject.png", h: 690, w: 560, pos: "50% 0%" },
    bubble: { text: "길이 막혔어도 뒤는 없다,\n무조건 뚫어라!", x: 560, y: 120, tail: [300, 368], size: 42 },
    stamp: { text: "결사", x: 450, y: 560, rot: -15 },
    map: {
      rasters: ["chongchon", "kunuri", "gauntlet_zoom"],
      view: { center: [125.815, 39.574], span: 0.4 },
      outline: true,
      // 붉은 영역 = 양쪽 능선 매복 화망(킬존) — 군우리–순천 도로 약 10km 구간 양옆 (개략)
      red: [[125.874, 39.645], [125.9, 39.648], [125.93, 39.645], [125.955, 39.64], [125.965, 39.6], [125.968, 39.565], [125.955, 39.548], [125.93, 39.545], [125.905, 39.55], [125.89, 39.568], [125.878, 39.6]],
      blue: [[125.889, 39.707], [125.897, 39.68], [125.906, 39.655], [125.914, 39.63], [125.921, 39.605], [125.927, 39.58], [125.932, 39.558], [125.935, 39.53], [125.936, 39.49]],
      arrows: [
        [[125.911, 39.644], [125.915, 39.631], [125.919, 39.616]],
        [[125.919, 39.615], [125.925, 39.59], [125.93, 39.566]],
        [[125.931, 39.56], [125.934, 39.537], [125.936, 39.512]],
      ],
      arrowW: 44,
      flags: [{ kind: "cn", at: [125.968, 39.615], h: 100, rot: -4 }],
    },
    line1: "10km 죽음의 협곡에 갇혔는데",
    line2: "‘인디언 태형’을 어떻게 뚫고 살았을까?",
    sizes: [92, 112],
  },
  // EP19 저격능선 & 삼각고지 (1952) — 쇼다운 작전 (ep19-sniper-ridge) · 사용자 지시서: 짧은 말풍선 꼬리 · Line 1 108px / Line 2 112px · 하단 딤 압축
  "ep19-sniper-ridge": {
    quote: "고지 형태가 통째로 바뀌었다, 28만 발 포탄의 지옥",
    person: { src: "ep/ep19-sniper-ridge/ai/thumb_cut.png", h: 690, w: 600, pos: "45% 0%" },
    bubble: { text: "수류탄을 던지며 전진하라,\n한 치도 물러설 수 없다!", x: 600, y: 110, tail: [0, 0], size: 42, tailStyle: "short" },
    stamp: { text: "사수", x: 450, y: 560, rot: -15 },
    map: {
      rasters: ["kumsong", "kumsong_zoom"],
      view: { center: [127.434, 38.3158], span: 0.2 },
      outline: true,
      // 붉은 영역 = 중공군 고지 거점 (삼각고지·저격능선 북쪽 오성산 기슭, 아군 주저항선 북쪽 — 개략)
      red: [[127.4069, 38.3121], [127.433, 38.3142], [127.459, 38.3166], [127.485, 38.3184], [127.5111, 38.3187], [127.5371, 38.3178], [127.5371, 38.3607], [127.4225, 38.3607]],
      blue: [[127.4048, 38.3101], [127.433, 38.3121], [127.459, 38.3146], [127.485, 38.3164], [127.5111, 38.3166], [127.5371, 38.3158]],
      arrows: [
        [[127.4528, 38.297], [127.4611, 38.3174], [127.4725, 38.3354]],
        [[127.4861, 38.2954], [127.4861, 38.3158], [127.4861, 38.3395]],
        [[127.5194, 38.2978], [127.5111, 38.3174], [127.5007, 38.3362]],
      ],
      arrowW: 40,
      flags: [{ kind: "cn", at: [127.5132, 38.3424], h: 96, rot: -4 }],
    },
    line1: "43일간 포탄 28만 발이 갈아버렸는데",
    line2: "‘저격능선’을 어떻게 끝까지 지켜냈을까?",
    sizes: [108, 112],
    // ALTS:ep19-sniper-ridge — A2: 사료로 확인되는 수치(중국 측 기록 포탄 190만여 발)로 바꾼 시안
    alt: { quote: "고지 형태가 통째로 바뀌었다, 190만 발 포탄의 지옥", line1: "43일간 포탄 190만 발이 갈아버렸는데" },
    dim: "linear-gradient(to top, #000000 0%, #000000 38%, rgba(0, 0, 0, 0.85) 55%, rgba(0, 0, 0, 0.4) 70%, transparent 100%)",
  },
  // EP20 임진강(설마리) 전투 (1951) — 글로스터 대대 최후 항전 (ep20-imjin-river) · 사용자 지시서: Line 1 108px 흰색 / Line 2 112px #FF2222 · 직인 '결사항전' · 짧은 말풍선 꼬리 · 하단 딤 압축
  "ep20-imjin-river": {
    quote: "앞에도 적, 뒤에도 적 — 360도 포위된 235고지",
    person: { src: "ep/ep20-imjin-river/ai/thumb_cut.png", h: 690, w: 600, pos: "45% 0%" },
    bubble: { text: "탄약이 다할 때까지,\n자리를 지켜라!", x: 600, y: 110, tail: [0, 0], size: 42, tailStyle: "short" },
    stamp: { text: "결사항전", x: 450, y: 560, rot: -15 },
    map: {
      rasters: ["imjin_w", "gloster_zoom"],
      view: { center: [126.853, 37.937], span: 0.4 },
      outline: true,
      // 붉은 영역 = 임진강 북쪽 중공군 제63군 도하 출발 지역 (개략) / 푸른 선 = 영국군 제29여단 임진강 방어선 (개략)
      red: [[126.6, 37.99], [126.851, 37.988], [126.873, 37.971], [126.89, 37.966], [126.905, 37.994], [126.924, 37.985], [126.941, 37.982], [126.953, 37.989], [126.967, 38.015], [126.981, 38.025], [126.99, 38.01], [127.008, 38.005], [127.025, 38.035], [127.15, 38.05], [127.15, 38.2], [126.6, 38.2]],
      blue: [[126.88, 37.975], [126.91, 37.982], [126.94, 37.983], [126.97, 37.99], [127.0, 38.0], [127.03, 38.01]],
      arrows: [
        [[126.925, 38.005], [126.935, 37.975], [126.945, 37.947]],
        [[126.975, 38.012], [126.966, 37.98], [126.958, 37.95]],
        [[127.03, 38.0], [126.995, 37.965], [126.968, 37.941]],
      ],
      arrowW: 40,
      flags: [
        { kind: "cn", at: [127.0, 37.995], h: 70, rot: -4 },
        { kind: "uk", at: [126.955, 37.934], h: 80, rot: -3 },
      ],
    },
    line1: "700명이 중공군 4만을 막아내다",
    line2: "임진강 결전",
    sizes: [108, 112],
    dim: "linear-gradient(to top, #000000 0%, #000000 38%, rgba(0, 0, 0, 0.85) 55%, rgba(0, 0, 0, 0.4) 70%, transparent 100%)",
  },
  // EP21 가평 전투 — 사용자 지시서: Line1 108px 흰색 / Line2 112px #FF2222, 말풍선·직인 지정 문구
  "ep21-gapyeong": {
    quote: "5배의 적 앞에서, 자기 진지 위로 포탄을 부르다",
    person: { src: "ep/ep21-gapyeong/ai/thumb_subject.png", h: 690, w: 600, pos: "45% 0%" },
    bubble: { text: "아군 진지 위로\n즉시 포격을 가하라!", x: 600, y: 110, tail: [0, 0], size: 42, tailStyle: "short" },
    stamp: { text: "결사항전", x: 450, y: 560, rot: -15 },
    map: {
      rasters: ["detail", "gapyeong_zoom"],
      view: { center: [127.455, 37.893], span: 0.3 },
      outline: true,
      // 붉은 영역 = 가평천 북쪽 중공군 제118사단 접근 지역 (개략) / 푸른 선 = 677고지–가평천–504고지 영연방 방어선 (개략)
      red: [[127.3, 37.93], [127.38, 37.915], [127.43, 37.903], [127.48, 37.905], [127.51, 37.912], [127.54, 37.915], [127.58, 37.908], [127.62, 37.915], [127.62, 38.0], [127.3, 38.0]],
      blue: [[127.478, 37.884], [127.497, 37.886], [127.522, 37.88], [127.553, 37.888], [127.572, 37.884]],
      arrows: [
        [[127.48, 37.95], [127.488, 37.92], [127.494, 37.895]],
        [[127.515, 37.955], [127.52, 37.925], [127.522, 37.895]],
        [[127.565, 37.95], [127.558, 37.92], [127.553, 37.898]],
      ],
      arrowW: 40,
      flags: [
        { kind: "cn", at: [127.583, 37.94], h: 80, rot: -4 },
        { kind: "uk", at: [127.497, 37.876], h: 80, rot: -3 },
      ],
    },
    line1: "5배의 적을 막아선 혈전",
    line2: "가평의 기적",
    sizes: [108, 112],
    dim: "linear-gradient(to top, #000000 0%, #000000 38%, rgba(0, 0, 0, 0.85) 55%, rgba(0, 0, 0, 0.4) 70%, transparent 100%)",
  },
  // EP22 포크찹 고지 전투 (1953) — 인물: 강뉴 대대원 사료 사진(미 제7사단 에티오피아 대대, 1953 · 퍼블릭 도메인) 세션 rembg 누끼
  "ep22-pork-chop-hill": {
    quote: "253번을 싸워 단 한 번도 지지 않은 부대",
    person: { src: "ep/ep22-pork-chop-hill/ai/thumb_cut.png", h: 690, w: 620, pos: "50% 0%" },
    bubble: { text: "전우의 시신을 두고는\n단 한 발짝도 물러서지 않는다!", x: 600, y: 110, tail: [0, 0], size: 40, tailStyle: "short" },
    stamp: { text: "무적강뉴", x: 450, y: 560, rot: -15 },
    map: {
      rasters: ["imjin", "porkchop_zoom"],
      view: { center: [126.93, 38.245], span: 0.38 },
      outline: true,
      // 붉은 영역 = 중공군 고지대(올드 발디·티본 북쪽, 개략) / 푸른 선 = 미 제7사단 주저항선 (개략)
      red: [[126.6, 38.25], [126.85, 38.252], [126.94, 38.25], [126.97, 38.252], [127.0, 38.248], [127.02, 38.247], [127.05, 38.25], [127.12, 38.255], [127.12, 38.34], [126.6, 38.34]],
      blue: [[126.94, 38.233], [126.97, 38.236], [126.995, 38.232], [127.015, 38.235], [127.035, 38.233], [127.06, 38.238], [127.09, 38.242]],
      arrows: [
        [[127.0, 38.29], [127.012, 38.262], [127.018, 38.245]],
        [[127.04, 38.29], [127.03, 38.262], [127.022, 38.246]],
        [[126.955, 38.3], [126.962, 38.272], [126.97, 38.252]],
      ],
      arrowW: 40,
      flags: [
        { kind: "cn", at: [127.075, 38.3], h: 72, rot: -4 },
        { kind: "et", at: [127.07, 38.238], h: 66, rot: -3 },
      ],
    },
    line1: "단 한 명의 포로도 없었다",
    line2: "포크찹 고지 혈전",
    sizes: [108, 112],
    dim: "linear-gradient(to top, #000000 0%, #000000 38%, rgba(0, 0, 0, 0.85) 55%, rgba(0, 0, 0, 0.4) 70%, transparent 100%)",
  },
  // EP23 장사상륙작전 (1950) — 인물: AI 상징 학도병(사료풍 흑백, 세션 rembg 누끼)
  "ep23-jangsari": {
    quote: "군번도 계급도 없었던 772명",
    person: { src: "ep/ep23-jangsari/ai/thumb_subject.png", h: 690, w: 620, pos: "50% 0%" },
    bubble: { text: "우리가 여기서 버텨야\n인천이 산다!", x: 600, y: 110, tail: [0, 0], size: 44, tailStyle: "short" },
    stamp: { text: "학 도 의 용", x: 450, y: 560, rot: -15 },
    map: {
      rasters: ["jangsa_sea", "jangsa_zoom_sea"],
      view: { center: [129.31, 36.27], span: 0.34 },
      outline: true,
      // 붉은 영역 = 북한군 지역(개략) / 푸른 선 = 200고지 교두보 (개략)
      red: [[129.2, 36.44], [129.36, 36.44], [129.378, 36.33], [129.352, 36.3], [129.34, 36.27], [129.355, 36.25], [129.365, 36.2], [129.2, 36.15]],
      blue: [[129.372, 36.296], [129.356, 36.292], [129.352, 36.28], [129.36, 36.268], [129.372, 36.266]],
      arrows: [
        [[129.5, 36.3], [129.43, 36.29], [129.385, 36.283]],
        [[129.5, 36.25], [129.44, 36.26], [129.385, 36.276]],
        [[129.378, 36.28], [129.368, 36.279], [129.358, 36.278]],
      ],
      arrowW: 40,
      flags: [
        { kind: "nk", at: [129.27, 36.36], h: 72, rot: -4 },
        { kind: "kr", at: [129.372, 36.3], h: 66, rot: -3 },
      ],
    },
    line1: "인천을 위해 목숨을 던진 학도병",
    line2: "장사상륙작전",
    sizes: [108, 112],
    dim: "linear-gradient(to top, #000000 0%, #000000 38%, rgba(0, 0, 0, 0.85) 55%, rgba(0, 0, 0, 0.4) 70%, transparent 100%)",
  },
};

const CW = 1920;
const CH = 1080;
const RED22 = "#FF2222";
const MONSTER = "'Black Han Sans', 'Pretendard', sans-serif";
const PRET = "'Pretendard', 'Black Han Sans', sans-serif";
const cMerc = (lat: number) => Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360));
type CRaster = { name: string; west: number; east: number; north: number; south: number };
let C_RASTERS: CRaster[] | null = null;

/** 태극기 (3:2) — 폭 w */
const FlagKR: React.FC<{ w: number }> = ({ w }) => {
  const h = (w * 2) / 3;
  const R = h / 4;
  const ang = (Math.atan2(2, 3) * 180) / Math.PI; // 대각선 각도
  const bar = R / 6; // 괘 두께 (지름의 1/12)
  const gap = bar / 2;
  const len = R; // 괘 길이
  const tri = (pattern: number[][], cx: number, cy: number, rot: number, k: string) => (
    <g key={k} transform={`translate(${cx},${cy}) rotate(${rot})`}>
      {pattern.map((seg, i) => {
        const y = (i - 1) * (bar + gap) - bar / 2;
        return seg.length === 1 ? (
          <rect key={i} x={-len / 2} y={y} width={len} height={bar} fill="#000" />
        ) : (
          <g key={i}>
            <rect x={-len / 2} y={y} width={len / 2 - gap / 2} height={bar} fill="#000" />
            <rect x={gap / 2} y={y} width={len / 2 - gap / 2} height={bar} fill="#000" />
          </g>
        );
      })}
    </g>
  );
  const d = R + R / 2 + len / 4 + R * 0.35; // 중심→괘 중심 거리
  const rad = (a: number) => (a * Math.PI) / 180;
  const pos = (a: number) => [w / 2 + Math.cos(rad(a)) * d, h / 2 + Math.sin(rad(a)) * d];
  const S = [1], B = [0, 0];
  const [p1, p2, p3, p4] = [pos(180 + ang), pos(-ang), pos(180 - ang), pos(ang)];
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
      <rect width={w} height={h} fill="#fff" />
      <g transform={`translate(${w / 2},${h / 2}) rotate(${ang})`}>
        <path d={`M ${-R} 0 A ${R} ${R} 0 0 1 ${R} 0 Z`} fill="#CD2E3A" />
        <path d={`M ${-R} 0 A ${R} ${R} 0 0 0 ${R} 0 Z`} fill="#0047A0" />
        <circle cx={-R / 2} cy={0} r={R / 2} fill="#0047A0" />
        <circle cx={R / 2} cy={0} r={R / 2} fill="#CD2E3A" />
      </g>
      {tri([S, S, S], p1[0], p1[1], 90 + ang, "geon")}
      {tri([B, S, B], p2[0], p2[1], 90 - ang, "gam")}
      {tri([S, B, S], p3[0], p3[1], 90 - ang, "ri")}
      {tri([B, B, B], p4[0], p4[1], 90 + ang, "gon")}
    </svg>
  );
};

/** 중공군(중국) 깃발 (3:2) — 붉은 바탕 + 노란 큰 별 1 + 작은 별 4 (EP17 금성) */
const FlagCN: React.FC<{ w: number }> = ({ w }) => {
  const h = (w * 2) / 3;
  const u = w / 30;
  const star = (cx: number, cy: number, r: number, rot = 0) =>
    Array.from({ length: 10 }, (_, i) => {
      const a = -Math.PI / 2 + rot + (i * Math.PI) / 5;
      const rr = i % 2 ? r * 0.382 : r;
      return `${(cx + Math.cos(a) * rr).toFixed(1)},${(cy + Math.sin(a) * rr).toFixed(1)}`;
    }).join(" ");
  const small: [number, number][] = [[10, 2], [12, 4], [12, 7], [10, 9]];
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
      <rect width={w} height={h} fill="#DE2910" />
      <polygon points={star(5 * u, 5 * u, 3 * u)} fill="#FFDE00" />
      {small.map(([x, y], i) => (
        <polygon key={i} points={star(x * u, y * u, u, Math.atan2(5 - y, 5 - x) + Math.PI / 2)} fill="#FFDE00" />
      ))}
    </svg>
  );
};

/** 인공기 (2:1) — 폭 w */
const FlagNK: React.FC<{ w: number }> = ({ w }) => {
  const h = w / 2;
  const u = h / 30;
  const cx = w * 0.36;
  const r = u * 8;
  const star = Array.from({ length: 10 }, (_, i) => {
    const a = -Math.PI / 2 + (i * Math.PI) / 5;
    const rr = i % 2 ? r * 0.82 * 0.382 : r * 0.82;
    return `${(cx + Math.cos(a) * rr).toFixed(1)},${(h / 2 + Math.sin(a) * rr).toFixed(1)}`;
  }).join(" ");
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
      <rect width={w} height={h} fill="#024FA2" />
      <rect y={u * 5} width={w} height={u * 20} fill="#fff" />
      <rect y={u * 6} width={w} height={u * 18} fill="#ED1C27" />
      <circle cx={cx} cy={h / 2} r={r} fill="#fff" />
      <polygon points={star} fill="#ED1C27" />
    </svg>
  );
};

/** 영국 국기 유니언 잭 (2:1) — EP20 임진강 글로스터 대대 */
const FlagUK: React.FC<{ w: number }> = ({ w }) => {
  const h = w / 2;
  return (
    <svg width={w} height={h} viewBox="0 0 60 30" preserveAspectRatio="none">
      <defs>
        <clipPath id="ukS"><path d="M0,0 v30 h60 v-30 z" /></clipPath>
        <clipPath id="ukT"><path d="M30,15 h30 v15 z v15 h-30 z h-30 v-15 z v-15 h30 z" /></clipPath>
      </defs>
      <g clipPath="url(#ukS)">
        <path d="M0,0 v30 h60 v-30 z" fill="#012169" />
        <path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" strokeWidth={6} />
        <path d="M0,0 L60,30 M60,0 L0,30" clipPath="url(#ukT)" stroke="#C8102E" strokeWidth={4} />
        <path d="M30,0 v30 M0,15 h60" stroke="#fff" strokeWidth={10} />
        <path d="M30,0 v30 M0,15 h60" stroke="#C8102E" strokeWidth={6} />
      </g>
    </svg>
  );
};

/** 에티오피아 삼색기 (2:1) — 초록·노랑·빨강 가로 줄 (EP22 강뉴 대대) */
const FlagET: React.FC<{ w: number }> = ({ w }) => {
  const h = w / 2;
  return (
    <svg width={w} height={h} viewBox="0 0 60 30" preserveAspectRatio="none">
      <rect width={60} height={10} fill="#078930" />
      <rect y={10} width={60} height={10} fill="#FCDD09" />
      <rect y={20} width={60} height={10} fill="#DA121A" />
    </svg>
  );
};

/** 해병대 깃발 (3:2) — 붉은 바탕 + 노란 닻·별 + '해병대' */
const FlagMarine: React.FC<{ w: number }> = ({ w }) => {
  const h = (w * 2) / 3;
  const cx = w / 2;
  const s = h / 200;
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
      <rect width={w} height={h} fill="#C8102E" />
      <rect x={6 * s} y={6 * s} width={w - 12 * s} height={h - 12 * s} fill="none" stroke="#FFD100" strokeWidth={5 * s} />
      <g transform={`translate(${cx},${78 * s}) scale(${s})`} fill="none" stroke="#FFD100" strokeWidth={10} strokeLinecap="round">
        <circle cx={0} cy={-46} r={11} />
        <line x1={0} y1={-35} x2={0} y2={46} />
        <line x1={-26} y1={-18} x2={26} y2={-18} />
        <path d="M -44 18 Q -40 52 0 50 Q 40 52 44 18" />
        <polyline points="-52,26 -44,14 -34,26" />
        <polyline points="52,26 44,14 34,26" />
      </g>
      <polygon
        transform={`translate(${cx},${32 * s}) scale(${s})`}
        points={Array.from({ length: 10 }, (_, i) => {
          const a = -Math.PI / 2 + (i * Math.PI) / 5;
          const rr = i % 2 ? 6 : 15;
          return `${(Math.cos(a) * rr).toFixed(1)},${(Math.sin(a) * rr).toFixed(1)}`;
        }).join(" ")}
        fill="#FFD100"
        opacity={0}
      />
      <text x={cx} y={176 * s} textAnchor="middle" fill="#FFD100" fontFamily={PRET} fontWeight={900} fontSize={44 * s} letterSpacing={-1}>
        해병대
      </text>
    </svg>
  );
};

/** 깃대에 걸린 대형 군기 — at 지점에 깃대 밑동, 깃발은 오른쪽으로 펄럭 */
const BigFlag: React.FC<{ kind: FlagKind; x: number; y: number; h: number; rot?: number }> = ({ kind, x, y, h, rot = 0 }) => {
  const wide = kind === "nk" || kind === "uk" || kind === "et";
  const fw = wide ? h * 2 : h * 1.5;
  const pole = h * 1.6;
  const inner = kind === "kr" ? <FlagKR w={fw} /> : kind === "nk" ? <FlagNK w={fw} /> : kind === "cn" ? <FlagCN w={fw} /> : kind === "uk" ? <FlagUK w={fw} /> : kind === "et" ? <FlagET w={fw} /> : <FlagMarine w={fw} />;
  return (
    <div style={{ position: "absolute", left: x, top: y - pole, width: fw + 20, height: pole, transform: `rotate(${rot}deg)`, transformOrigin: "0 100%", filter: "drop-shadow(0 14px 18px rgba(0,0,0,.85))" }}>
      {/* 깃대 */}
      <div style={{ position: "absolute", left: -6, top: -10, width: 12, height: pole + 10, background: "linear-gradient(90deg,#5a5a5a,#f2f2f2 45%,#6a6a6a)", border: "2px solid #000", borderRadius: 6 }} />
      <div style={{ position: "absolute", left: -11, top: -24, width: 22, height: 22, borderRadius: 11, background: "radial-gradient(circle at 35% 35%,#fff3a0,#d4a000 60%,#6b4e00)", border: "2px solid #000" }} />
      {/* 깃발 — 살짝 원근 + 펄럭이는 음영 */}
      <div style={{ position: "absolute", left: 6, top: 0, width: fw, height: wide ? fw / 2 : (fw * 2) / 3, transform: "perspective(900px) rotateY(-14deg) skewY(3deg)", transformOrigin: "0 50%", border: "3px solid #000", overflow: "hidden" }}>
        {inner}
        <div style={{ position: "absolute", inset: 0, background: "repeating-linear-gradient(90deg, rgba(0,0,0,.28) 0%, rgba(255,255,255,.12) 12%, rgba(0,0,0,.28) 25%)", mixBlendMode: "multiply" }} />
      </div>
    </div>
  );
};

/** 3D 골드 돌격 화살표 — 입체 측면(돌출) + 8px 블랙 보더 + #FFE600→#FFAA00 */
const GoldArrow: React.FC<{ pts: [number, number][]; w: number; id: string }> = ({ pts, w, id }) => {
  const [x2, y2] = pts[pts.length - 1];
  const [x1, y1] = pts[pts.length - 2];
  const len = Math.hypot(x2 - x1, y2 - y1) || 1;
  const ux = (x2 - x1) / len;
  const uy = (y2 - y1) / len;
  const hl = w * 1.9;
  const hw = w * 1.35;
  const bx = x2 - ux * hl;
  const by = y2 - uy * hl;
  const body = [...pts.slice(0, -1), [bx + ux * 4, by + uy * 4]].map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
  const head = `${x2},${y2} ${(bx - uy * hw).toFixed(1)},${(by + ux * hw).toFixed(1)} ${(bx + uy * hw).toFixed(1)},${(by - ux * hw).toFixed(1)}`;
  const ys = pts.map((p) => p[1]);
  const shape = (stroke: string, sw: number, fill: string, k?: string, dy = 0) => (
    <g key={k} transform={dy ? `translate(0,${dy})` : undefined}>
      <polyline points={body} fill="none" stroke={stroke} strokeWidth={w + sw} strokeLinecap="butt" strokeLinejoin="round" />
      <polygon points={head} fill={fill} stroke={stroke} strokeWidth={sw} strokeLinejoin="round" />
      {fill !== stroke && <polyline points={body} fill="none" stroke={fill} strokeWidth={w} strokeLinecap="butt" strokeLinejoin="round" />}
    </g>
  );
  const DEPTH = 16;
  return (
    <g>
      <defs>
        <linearGradient id={`g-${id}`} gradientUnits="userSpaceOnUse" x1={0} y1={Math.min(...ys) - w} x2={0} y2={Math.max(...ys) + w}>
          <stop offset="0" stopColor="#FFE600" />
          <stop offset="1" stopColor="#FFAA00" />
        </linearGradient>
      </defs>
      {/* 깊은 드롭섀도우 */}
      <g filter="url(#cg-shadow)" opacity={0.95}>{shape("#000", 16, "#000", "sh", DEPTH + 14)}</g>
      {/* 돌출 측면 (어두운 금색) */}
      {Array.from({ length: DEPTH }, (_, i) => shape("#000", 16, "#000", `ex-o${i}`, DEPTH - i))}
      {Array.from({ length: DEPTH }, (_, i) => shape("#7a4a00", 0, "#7a4a00", `ex-${i}`, DEPTH - i))}
      {/* 윗면 */}
      {shape("#000", 16, `url(#g-${id})`, "top")}
      {/* 하이라이트 */}
      <polyline points={body} fill="none" stroke="#FFF7B0" strokeWidth={w * 0.22} strokeLinecap="round" strokeLinejoin="round" opacity={0.75} transform={`translate(${-uy * w * 0.22},${ux * w * 0.22 * -1})`} />
    </g>
  );
};

const useMonsterMeasure = (texts: string[]): number[] => {
  const [w, setW] = useState<number[]>([]);
  const [hd] = useState(() => delayRender("collage-measure"));
  useEffect(() => {
    Promise.all([document.fonts.load(`400 100px 'Black Han Sans'`, texts.join("")), document.fonts.load(`900 40px 'Pretendard'`, "가"), document.fonts.ready])
      .then(() => {
        const ctx = document.createElement("canvas").getContext("2d")!;
        ctx.font = `400 100px ${MONSTER}`;
        setW(texts.map((t) => ctx.measureText(t).width / 100));
      })
      .catch(() => setW([]))
      .finally(() => continueRender(hd));
  }, [texts.join("|")]);
  return w;
};

export const CollageThumb: React.FC<{ d: CollageDef }> = ({ d }) => {
  const [meta, setMeta] = useState<CRaster[] | null>(C_RASTERS);
  const [h] = useState(() => (C_RASTERS ? null : delayRender("collage-rasters")));
  useEffect(() => {
    if (C_RASTERS) return;
    fetch(staticFile("geo/rasters.json"))
      .then((r) => r.json())
      .then((j) => {
        C_RASTERS = j;
        setMeta(j);
      })
      .finally(() => h !== null && continueRender(h));
  }, [h]);

  const m = d.map;
  const { center, span } = m.view;
  const ppr = CW / ((span * Math.PI) / 180);
  const X = (lon: number) => ((lon - (center[0] - span / 2)) / span) * CW;
  const Y = (lat: number) => CH / 2 - (cMerc(lat) - cMerc(center[1])) * ppr;
  const P = ([lo, la]: CLL) => `${X(lo).toFixed(1)},${Y(la).toFixed(1)}`;
  const rs = m.rasters.map((n) => meta?.find((r) => r.name === n)).filter(Boolean) as CRaster[];
  const FEATHER = "linear-gradient(to right, transparent 0, #000 8%, #000 92%, transparent 100%), linear-gradient(to bottom, transparent 0, #000 8%, #000 92%, transparent 100%)";
  const terrain = (filter: string) =>
    rs.map((r, i) => (
      <Img
        key={r.name}
        src={staticFile(`geo/thumbc/${r.name}.webp`)}
        style={{
          position: "absolute", left: X(r.west), top: Y(r.north), width: X(r.east) - X(r.west), height: Y(r.south) - Y(r.north), filter,
          WebkitMaskImage: FEATHER, WebkitMaskComposite: "source-in", maskComposite: "intersect",
        }}
      />
    ));
  const redClip = `polygon(${m.red.map(([lo, la]) => `${X(lo).toFixed(1)}px ${Y(la).toFixed(1)}px`).join(",")})`;

  // ----- 하단 몬스터 텍스트: 96:114 비율 유지, 가장 긴 줄이 화면 폭 95%를 채우도록 공통 배율 -----
  const [m1, m2] = useMonsterMeasure([d.line1, d.line2]);
  const LS = -4;
  const SW = 8;
  const width = (mm: number, text: string, size: number) => mm * size + LS * ([...text].length - 1) + SW;
  let k = 1;
  const [b1, b2] = d.sizes ?? [96, 114];
  if (m1 && m2) k = Math.min((CW * 0.95) / width(m1, d.line1, b1), (CW * 0.95) / width(m2, d.line2, b2), 1.6);
  const s1 = Math.floor(b1 * k);
  const s2 = Math.floor(b2 * k);
  const MONSTER_STYLE: React.CSSProperties = {
    fontFamily: MONSTER, fontWeight: 400, lineHeight: 1.02, letterSpacing: LS, whiteSpace: "nowrap", textAlign: "center",
    WebkitTextStroke: `${SW}px #000000`, paintOrder: "stroke fill",
    textShadow: "0px 3px 0px #000000, 0px 6px 0px #000000, 0px 9px 0px #000000, 0px 12px 0px #000000, 0px 16px 20px rgba(0, 0, 0, 1)",
  };
  // 핵심 키워드(‘…’)는 레드 줄 안에서 노랑 하이라이트 없이 그대로 — 따옴표 자체가 강조

  const ps = d.person;
  const pTop = CH - 350 - ps.h;
  const bub = d.bubble;
  const bs = bub.size ?? 46;

  return (
    <AbsoluteFill style={{ background: "#111", overflow: "hidden" }}>
      <style>{`@font-face{font-family:'Pretendard';font-weight:900;font-style:normal;src:url(${staticFile("fonts/Pretendard-Black.woff2")}) format('woff2');}`}</style>
      {/* ── 지도: 흑백 전장 지도 ── */}
      <div style={{ position: "absolute", inset: 0, filter: "contrast(1.12)" }}>{terrain("grayscale(1) brightness(0.92) contrast(1.25)")}</div>
      {/* 타깃 영역: 붉은 반투명 하이라이트 */}
      <div style={{ position: "absolute", inset: 0, clipPath: redClip, opacity: 0.9 }}>
        {/* clip-path는 독립 합성 레이어라 지형을 한 번 더 깔고 그 위에 붉은 multiply (바다는 검붉게, 육지는 붉게) */}
        {terrain("grayscale(1) brightness(1.25) contrast(1.3)")}
        <div style={{ position: "absolute", inset: 0, background: "#FF1A1A", mixBlendMode: "multiply" }} />
      </div>
      {/* 왼쪽(인물 쪽)은 지도를 눌러 인물이 튀게 */}
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,.72) 0%, rgba(0,0,0,.45) 30%, rgba(0,0,0,0) 48%)" }} />
      <svg width={CW} height={CH} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <filter id="cg-shadow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="10" /></filter>
          <filter id="cg-glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7" /></filter>
        </defs>
        {/* 붉은 영역 경계 */}
        {m.outline && <polygon points={m.red.map(P).join(" ")} fill="none" stroke="#FF2222" strokeWidth={4} strokeLinejoin="round" opacity={0.85} />}
        {/* 아군 방어선 (푸른 라인) */}
        {m.blue && (
          <g>
            <polyline points={m.blue.map(P).join(" ")} fill="none" stroke="#1E7BFF" strokeWidth={30} strokeLinejoin="round" strokeLinecap="round" opacity={0.75} filter="url(#cg-glow)" />
            <polyline points={m.blue.map(P).join(" ")} fill="none" stroke="#000" strokeWidth={17} strokeLinejoin="round" strokeLinecap="round" />
            <polyline points={m.blue.map(P).join(" ")} fill="none" stroke="#1E8BFF" strokeWidth={11} strokeLinejoin="round" strokeLinecap="round" />
            <polyline points={m.blue.map(P).join(" ")} fill="none" stroke="#BFE3FF" strokeWidth={3} strokeLinejoin="round" strokeLinecap="round" />
          </g>
        )}
        {/* 3D 골드 돌격 화살표 */}
        {m.arrows.map((a, i) => (
          <GoldArrow key={i} id={`a${i}`} w={m.arrowW ?? 40} pts={a.map(([lo, la]) => [X(lo), Y(la)] as [number, number])} />
        ))}
      </svg>
      {/* 대형 군기 */}
      {m.flags.map((f, i) => (
        <BigFlag key={i} kind={f.kind} x={X(f.at[0])} y={Y(f.at[1])} h={f.h} rot={f.rot} />
      ))}

      {/* ── 하단 45% 칠흑 블랙 딤 ── */}
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: CH * 0.45, background: d.dim ?? "linear-gradient(to top, #000000 0%, #000000 65%, rgba(0,0,0,0.9) 85%, transparent 100%)" }} />

      {/* ── 중단 좌측: 핵심 인물 고대비 흑백 누끼 ── */}
      <Img
        src={staticFile(ps.src)}
        style={{
          position: "absolute", left: 30, top: pTop, width: ps.w, height: ps.h, objectFit: "cover", objectPosition: ps.pos ?? "50% 0%",
          filter: ps.filter ?? "grayscale(1) contrast(1.45) brightness(1.08) drop-shadow(0 0 3px #fff) drop-shadow(0 0 14px rgba(0,0,0,.95))",
          WebkitMaskImage: "linear-gradient(to bottom, #000 80%, transparent 100%), linear-gradient(to right, #000 86%, transparent 100%)",
          WebkitMaskComposite: "source-in",
        }}
      />
      {/* 감정 말풍선 */}
      <div style={{ position: "absolute", left: bub.x, top: bub.y, zIndex: 3 }}>
        {bub.tailStyle !== "short" && (
          <svg width={1} height={1} style={{ position: "absolute", overflow: "visible", left: 0, top: 0 }}>
            <polygon points={`40,${bs * 1.1} 110,${bs * 1.1} ${bub.tail[0] - bub.x},${bub.tail[1] - bub.y}`} fill="#fff" stroke="#000" strokeWidth={6} strokeLinejoin="round" />
          </svg>
        )}
        <div style={{ position: "relative", background: "#fff", border: "6px solid #000", borderRadius: 40, padding: "16px 34px 14px", fontFamily: PRET, fontWeight: 900, fontSize: bs, lineHeight: 1.15, color: "#000", whiteSpace: "pre", letterSpacing: "-0.03em", boxShadow: "0 10px 0 #000, 0 16px 26px rgba(0,0,0,.7)" }}>
          {bub.text}
          {bub.tailStyle === "short" && (
            // 좌측 하단 짧은 삼각 꼬리 (약 18px 돌출, 왼쪽 아래 = 뺨·귀 옆 여백 방향). 흰 띠로 말풍선 테두리와 이음새를 지움
            <svg width={44} height={26} viewBox="0 0 44 26" style={{ position: "absolute", left: 28, top: "100%", marginTop: 2, overflow: "visible" }}>
              <polygon points="12,-6 40,-6 4,18" fill="#fff" stroke="#000" strokeWidth={6} strokeLinejoin="round" />
              <rect x={13} y={-15} width={25} height={12} fill="#fff" />
            </svg>
          )}
        </div>
      </div>
      {/* 15도 붉은 사각 직인 */}
      <div
        style={{
          position: "absolute", left: d.stamp.x, top: d.stamp.y, transform: `translate(-50%,-50%) rotate(${d.stamp.rot ?? -15}deg)`, zIndex: 4,
          background: "#D7141A", border: "7px solid #fff", outline: "6px solid #D7141A", padding: "6px 26px 4px",
          fontFamily: MONSTER, fontSize: d.stamp.size ?? 96, lineHeight: 1.05, color: "#fff", letterSpacing: 4, whiteSpace: "nowrap",
          boxShadow: "0 12px 28px rgba(0,0,0,.85)",
        }}
      >
        {d.stamp.text}
      </div>

      {/* ── 최상단 인용구 배너 ── */}
      <div style={{ position: "absolute", top: 25, left: 0, right: 0, textAlign: "center", zIndex: 5 }}>
        <span style={{ fontFamily: PRET, fontWeight: 900, fontSize: 40, color: "#FF2222", WebkitTextStroke: "4px #000", paintOrder: "stroke fill", textShadow: "0 3px 0 #000, 0 6px 14px rgba(0,0,0,.95)", letterSpacing: "-0.02em", whiteSpace: "nowrap" }}>
          “{d.quote}”
        </span>
      </div>

      {/* ── 최하단 2줄 3D 몬스터 텍스트 ── */}
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 25, display: "flex", flexDirection: "column", alignItems: "center", zIndex: 6 }}>
        <div style={{ ...MONSTER_STYLE, fontSize: s1, color: "#FFFFFF" }}>{d.line1}</div>
        <div style={{ ...MONSTER_STYLE, fontSize: s2, color: RED22 }}>{d.line2}</div>
      </div>
    </AbsoluteFill>
  );
};


const big = (size: number, color: string, stroke = "#000", sw = 10): React.CSSProperties => ({
  fontFamily: F.head,
  fontSize: size,
  lineHeight: 1.02,
  color,
  WebkitTextStroke: `${sw}px ${stroke}`,
  paintOrder: "stroke fill",
  textShadow: "0 8px 24px rgba(0,0,0,.65)",
  whiteSpace: "nowrap",
});

const Tag: React.FC<{ text: string; bg?: string; fg?: string; size?: number }> = ({ text, bg = C.yellow, fg = "#111", size = 44 }) => (
  <div style={{ display: "inline-block", background: bg, color: fg, fontFamily: F.head, fontSize: size, padding: "6px 22px 2px", boxShadow: "0 6px 18px rgba(0,0,0,.5)" }}>{text}</div>
);

/** A안: 숫자 대결 — "1개 사단이 3개 사단을 무너뜨렸다" */
const ThumbA: React.FC<{ ep: string }> = ({ ep }) => (
  <AbsoluteFill style={{ background: "#0b0b0c", overflow: "hidden" }}>
    <Img src={staticFile(`ep/${ep}/ai/rok_counter.jpg`)} style={{ position: "absolute", left: -160, top: -40, height: 800, filter: "contrast(1.1) saturate(1.1)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0) 30%, rgba(8,8,10,.92) 58%, #08080a 100%)" }} />
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 25% 60%, rgba(0,0,0,0) 40%, rgba(0,0,0,.55) 100%)" }} />
    <div style={{ position: "absolute", right: 46, top: 52, textAlign: "right" }}>
      <Tag text="1951 용문산 전투" />
      <div style={{ ...big(108, "#fff"), marginTop: 26 }}>1개 사단이</div>
      <div style={{ ...big(150, C.red, "#fff", 12), marginTop: 6 }}>3개 사단을</div>
      <div style={{ ...big(108, C.yellow), marginTop: 6 }}>무너뜨렸다</div>
    </div>
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 14, background: C.red }} />
  </AbsoluteFill>
);

/** B안: 호수 미스터리 — "破虜湖 / 오랑캐를 깨뜨린 호수" */
const ThumbB: React.FC<{ ep: string }> = ({ ep }) => (
  <AbsoluteFill style={{ background: "#0b0b0c", overflow: "hidden" }}>
    <Img src={staticFile(`ep/${ep}/photos/s43_photo_0.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(.85) contrast(1.15) brightness(.62)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.15) 0%, rgba(0,0,0,.2) 45%, rgba(0,0,0,.85) 100%)" }} />
    <Img
      src={staticFile(`ep/${ep}/photos/s40_photo_0.jpg`)}
      style={{ position: "absolute", right: 40, top: 40, width: 360, height: 250, objectFit: "cover", border: "8px solid #fff", transform: "rotate(3deg)", filter: "grayscale(1) contrast(1.15)", boxShadow: "0 14px 34px rgba(0,0,0,.6)" }}
    />
    <div style={{ position: "absolute", left: 52, top: 60 }}>
      <div style={{ display: "flex", gap: 14 }}>
        {["破", "虜", "湖"].map((h, i) => (
          <div
            key={h}
            style={{
              width: 190,
              height: 190,
              background: i === 1 ? C.red : "#f3f1ea",
              color: i === 1 ? "#fff" : "#111",
              fontFamily: "'Noto Serif CJK KR','Noto Serif CJK SC', serif",
              fontWeight: 900,
              fontSize: 150,
              lineHeight: "190px",
              textAlign: "center",
              boxShadow: "0 12px 30px rgba(0,0,0,.6)",
            }}
          >
            {h}
          </div>
        ))}
      </div>
    </div>
    <div style={{ position: "absolute", left: 52, bottom: 50 }}>
      <div style={{ ...big(76, "#fff") }}>이 호수 이름이 왜</div>
      <div style={{ ...big(112, C.yellow), marginTop: 8 }}>'오랑캐를 깨뜨린'</div>
      <div style={{ ...big(76, "#fff"), marginTop: 8 }}>호수일까?</div>
    </div>
  </AbsoluteFill>
);

/** 영문 A안: "1 DIVISION vs 3 — AND IT WON" */
const ThumbA_EN: React.FC<{ ep: string }> = ({ ep }) => (
  <AbsoluteFill style={{ background: "#0b0b0c", overflow: "hidden" }}>
    <Img src={staticFile(`ep/${ep}/ai/rok_counter.jpg`)} style={{ position: "absolute", left: -160, top: -40, height: 800, filter: "contrast(1.1) saturate(1.1)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0) 30%, rgba(8,8,10,.92) 56%, #08080a 100%)" }} />
    <div style={{ position: "absolute", right: 50, top: 46, textAlign: "right" }}>
      <Tag text="KOREA · MAY 1951" />
      <div style={{ ...big(120, "#fff", "#000", 8), marginTop: 22, letterSpacing: 1 }}>1 DIVISION</div>
      <div style={{ ...big(190, C.red, "#fff", 10), marginTop: -6 }}>VS 3</div>
      <div style={{ ...big(104, C.yellow, "#000", 8), marginTop: -4 }}>AND IT WON</div>
    </div>
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 14, background: C.red }} />
  </AbsoluteFill>
);

/** 영문 B안: 破虜湖 — "THE LAKE THAT DEFEATED THE INVADERS" */
const ThumbB_EN: React.FC<{ ep: string }> = ({ ep }) => (
  <AbsoluteFill style={{ background: "#0b0b0c", overflow: "hidden" }}>
    <Img src={staticFile(`ep/${ep}/photos/s43_photo_0.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(.85) contrast(1.15) brightness(.62)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.15) 0%, rgba(0,0,0,.2) 40%, rgba(0,0,0,.88) 100%)" }} />
    <Img
      src={staticFile(`ep/${ep}/photos/s40_photo_0.jpg`)}
      style={{ position: "absolute", right: 40, top: 40, width: 360, height: 250, objectFit: "cover", border: "8px solid #fff", transform: "rotate(3deg)", filter: "grayscale(1) contrast(1.15)", boxShadow: "0 14px 34px rgba(0,0,0,.6)" }}
    />
    <div style={{ position: "absolute", left: 52, top: 56, display: "flex", gap: 14 }}>
      {["破", "虜", "湖"].map((h, i) => (
        <div key={h} style={{ width: 170, height: 170, background: i === 1 ? C.red : "#f3f1ea", color: i === 1 ? "#fff" : "#111", fontFamily: "'Noto Serif CJK KR','Noto Serif CJK SC', serif", fontWeight: 900, fontSize: 134, lineHeight: "170px", textAlign: "center", boxShadow: "0 12px 30px rgba(0,0,0,.6)" }}>
          {h}
        </div>
      ))}
    </div>
    <div style={{ position: "absolute", left: 52, bottom: 46 }}>
      <div style={{ ...big(84, "#fff", "#000", 7) }}>THE LAKE THAT</div>
      <div style={{ ...big(118, C.yellow, "#000", 8), marginTop: -2 }}>DEFEATED</div>
      <div style={{ ...big(84, "#fff", "#000", 7), marginTop: -2 }}>THE INVADERS</div>
    </div>
    <div style={{ position: "absolute", right: 50, bottom: 56 }}>
      <Tag text="KOREAN WAR · 1951" bg={C.red} fg="#fff" size={40} />
    </div>
  </AbsoluteFill>
);


/** EP02 다부동 — A안: 백선엽 "내가 물러서면 나를 쏴라" */
const DabuA: React.FC<{ ep: string; en?: boolean }> = ({ ep, en }) => (
  <AbsoluteFill style={{ background: "#0b0b0c", overflow: "hidden" }}>
    <Img src={staticFile(`ep/${ep}/ai/rok_paik.jpg`)} style={{ position: "absolute", left: -140, top: -40, height: 800, filter: "contrast(1.1) saturate(1.05)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0) 28%, rgba(8,8,10,.9) 55%, #08080a 100%)" }} />
    <div style={{ position: "absolute", right: 46, top: 50, textAlign: "right" }}>
      <Tag text={en ? "DABU-DONG · AUG 1950" : "1950 다부동 전투"} />
      {en ? (
        <>
          <div style={{ ...big(112, "#fff", "#000", 8), marginTop: 24 }}>"IF I RETREAT,</div>
          <div style={{ ...big(176, C.red, "#fff", 10), marginTop: -4 }}>SHOOT</div>
          <div style={{ ...big(112, C.yellow, "#000", 8), marginTop: -4 }}>ME."</div>
        </>
      ) : (
        <>
          <div style={{ ...big(104, "#fff"), marginTop: 26 }}>"내가 물러서면</div>
          <div style={{ ...big(170, C.red, "#fff", 12), marginTop: 6 }}>나를 쏴라"</div>
          <div style={{ ...big(76, C.yellow), marginTop: 18 }}>대구까지 남은 20km</div>
        </>
      )}
    </div>
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 14, background: C.red }} />
  </AbsoluteFill>
);

/** EP02 다부동 — B안: 볼링장 전차전 */
const DabuB: React.FC<{ ep: string; en?: boolean }> = ({ ep, en }) => (
  <AbsoluteFill style={{ background: "#0b0b0c", overflow: "hidden" }}>
    <Img src={staticFile(`ep/${ep}/ai/us_tank.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 30%", filter: "contrast(1.15) brightness(1.25) saturate(1.1)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.35) 0%, rgba(0,0,0,0) 35%, rgba(0,0,0,.85) 100%)" }} />
    <div style={{ position: "absolute", left: 52, top: 46 }}>
      <Tag text={en ? "KOREAN WAR · 1950" : "6·25 낙동강 최후 방어선"} bg={C.red} fg="#fff" />
    </div>
    <div style={{ position: "absolute", left: 52, bottom: 48 }}>
      {en ? (
        <>
          <div style={{ ...big(84, "#fff", "#000", 7) }}>NIGHT TANK BATTLE IN</div>
          <div style={{ ...big(124, C.yellow, "#000", 9), marginTop: -2 }}>"THE BOWLING ALLEY"</div>
        </>
      ) : (
        <>
          <div style={{ ...big(84, "#fff") }}>계곡이 함정이 된 밤</div>
          <div style={{ ...big(156, C.yellow), marginTop: 6 }}>'볼링장' 전차전</div>
        </>
      )}
    </div>
  </AbsoluteFill>
);

/** EP03 백마고지 — A안: 숫자 "주인이 24번 바뀐 고지" */
const BaengmaA: React.FC<{ ep: string; en?: boolean }> = ({ ep, en }) => {
  const a = ep.replace(/_en$/, "");
  return (
    <AbsoluteFill style={{ background: "#0b0b0c", overflow: "hidden" }}>
      <Img src={staticFile(`ep/${a}/ai/human_wave.jpg`)} style={{ position: "absolute", left: -170, top: -40, height: 800, filter: "contrast(1.1) brightness(1.3) saturate(1.1)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0) 26%, rgba(8,8,10,.9) 54%, #08080a 100%)" }} />
      <div style={{ position: "absolute", right: 46, top: 46, textAlign: "right" }}>
        <Tag text={en ? "WHITE HORSE HILL · 1952" : "1952 백마고지 전투"} />
        {en ? (
          <>
            <div style={{ ...big(92, "#fff", "#000", 7), marginTop: 22 }}>ONE HILL CHANGED</div>
            <div style={{ ...big(92, "#fff", "#000", 7), marginTop: 0 }}>HANDS</div>
            <div style={{ ...big(200, C.red, "#fff", 10), marginTop: -8 }}>24 TIMES</div>
          </>
        ) : (
          <>
            <div style={{ ...big(96, "#fff"), marginTop: 22 }}>고지의 주인이</div>
            <div style={{ ...big(230, C.red, "#fff", 12), marginTop: -6 }}>24번</div>
            <div style={{ ...big(96, C.yellow), marginTop: -6 }}>바뀌었다</div>
          </>
        )}
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 14, background: C.red }} />
    </AbsoluteFill>
  );
};

/** EP03 백마고지 — B안: 미스터리 "白馬 — 28만 발이 산을 흰 말로" */
const BaengmaB: React.FC<{ ep: string; en?: boolean }> = ({ ep, en }) => {
  const a = ep.replace(/_en$/, "");
  return (
    <AbsoluteFill style={{ background: "#0b0b0c", overflow: "hidden" }}>
      <Img src={staticFile(`ep/${a}/ai/hill_dawn.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 40%", filter: "contrast(1.1) brightness(1.15)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.25) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,.88) 100%)" }} />
      <div style={{ position: "absolute", left: 52, top: 48, display: "flex", gap: 14 }}>
        {["白", "馬"].map((h, i) => (
          <div key={h} style={{ width: 180, height: 180, background: i === 1 ? C.red : "#f3f1ea", color: i === 1 ? "#fff" : "#111", fontFamily: "'Noto Serif CJK KR','Noto Serif CJK SC', serif", fontWeight: 900, fontSize: 140, lineHeight: "180px", textAlign: "center", boxShadow: "0 12px 30px rgba(0,0,0,.6)" }}>
            {h}
          </div>
        ))}
      </div>
      <div style={{ position: "absolute", right: 46, top: 60 }}>
        <Tag text={en ? "KOREAN WAR · OCT 1952" : "6·25 철원 395고지"} bg={C.red} fg="#fff" size={40} />
      </div>
      <div style={{ position: "absolute", left: 52, bottom: 46 }}>
        {en ? (
          <>
            <div style={{ ...big(120, C.yellow, "#000", 8) }}>280,000 SHELLS</div>
            <div style={{ ...big(78, "#fff", "#000", 7), marginTop: 0 }}>TURNED A HILL INTO A WHITE HORSE</div>
          </>
        ) : (
          <>
            <div style={{ ...big(82, "#fff") }}>포탄 28만 발이</div>
            <div style={{ ...big(116, C.yellow), marginTop: 6 }}>산을 흰 말로 만들었다</div>
          </>
        )}
      </div>
    </AbsoluteFill>
  );
};

/** '격전의 지도' CTR 규칙 썸네일 (EP04~): 실사풍 전용 그림 + 한글 5~7자 1~2줄, 좌측 상단, 우측 하단 비움 */
const ctrText = (size: number, color: string): React.CSSProperties => ({
  fontFamily: "'Black Han Sans', sans-serif",
  fontSize: size,
  lineHeight: 1.0,
  color,
  WebkitTextStroke: "18px #000",
  paintOrder: "stroke fill",
  textShadow: "0 10px 30px rgba(0,0,0,.75)",
  whiteSpace: "nowrap",
  letterSpacing: -2,
});
const CtrThumb: React.FC<{ img: string; lines: [string, string?]; pos?: string; en?: boolean; right?: boolean }> = ({ img, lines, pos = "50% 40%", en, right }) => (
  <AbsoluteFill style={{ background: "#05070c", overflow: "hidden" }}>
    <Img src={staticFile(img)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos, filter: "contrast(1.18) saturate(1.3) brightness(1.08)" }} />
    {/* 좌상단 글자 가독성 + 우하단(재생시간 박스) 쪽은 어둡게 */}
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at ${right ? "82%" : "18%"} 18%, rgba(0,0,0,.55) 0%, rgba(0,0,0,0) 45%), linear-gradient(315deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,0) 30%)` }} />
    <div style={{ position: "absolute", ...(right ? { right: 44, textAlign: "right" as const } : { left: 44 }), top: 34 }}>
      <div style={{ ...ctrText(en ? 150 : 178, C.yellow), ...(en ? { fontFamily: "'Oswald', sans-serif", WebkitTextStroke: "14px #000", letterSpacing: 0 } : {}) }}>{lines[0]}</div>
      {lines[1] && <div style={{ ...ctrText(en ? 150 : 178, "#fff"), marginTop: 6, ...(en ? { fontFamily: "'Oswald', sans-serif", WebkitTextStroke: "14px #000", letterSpacing: 0 } : {}) }}>{lines[1]}</div>}
    </div>
  </AbsoluteFill>
);

/* ===== '격전의 지도' 레퍼런스 디자인 시스템 (3단 텍스트 계층) — 한국어판 A안 ===== */
type Seg = [string, "w" | "s" | "r"];
const SEG_COLOR = { w: "#ffffff", s: "#8fd6ff", r: "#ff2a2a" };
/** 좌우 분할 레이아웃: 오른쪽 = 선명한 그림(인물 얼굴 가리지 않음), 왼쪽 = 같은 그림을 흐리게 어둡게 깐 연기 패널 위에 글자 */
type SplitDef = { imgX: string; midSize: number; keys: { text: string; style: "stone" | "yellow"; size: number }[] };
type RefDef = { ep: string; mid: Seg[][]; key: string; keyStyle: "red" | "stone" | "yellow" | "ice"; pos?: string; keySize?: number; split?: SplitDef };
/** 영문판(EN) — 압축 영문 공식: 'Battle of' 제외, 지명 + 숫자/핵심 단어만, Bebas Neue */
const REF_EN: Record<string, RefDef> = {
  yongmunsan: { ep: "01", mid: [[["1 REGIMENT", "s"], [" DESTROYED", "w"]], [["3 DIVISIONS", "r"]]], key: "YONGMUNSAN", keyStyle: "yellow" },
  dabudong: { ep: "02", mid: [[["STAND OR DIE:", "r"]], [["55 DAYS OF HELL", "s"]]], key: "TABU-DONG", keyStyle: "stone" },
  baengma: { ep: "03", mid: [[["LOST AND RETAKEN", "w"]], [["24 TIMES", "r"]]], key: "WHITE HORSE", keyStyle: "stone" },
  jipyeong: { ep: "04", mid: [[["360° SURROUNDED", "r"]], [["BY ", "w"], ["4 DIVISIONS", "s"]]], key: "CHIPYONG-NI", keyStyle: "yellow" },
  chuncheon: { ep: "05", mid: [[["THE ONLY VICTORY", "w"]], [["ON DAY 1", "r"]]], key: "CHUNCHEON", keyStyle: "yellow" },
  jangjin: { ep: "06", mid: [[["-40°F FREEZE:", "s"]], [["BREAKING ", "w"], ["120,000 ENEMY", "r"]]], key: "CHOSIN RESERVOIR", keyStyle: "ice" },
  betty: { ep: "07", mid: [[["34 MEN", "r"], [" VS", "w"]], [["A BATTALION", "s"]]], key: "OUTPOST BETTY", keyStyle: "stone" },
  yeongcheon: { ep: "08", mid: [[["THE LAST LINE:", "r"]], [["SAVING THE", "w"]], [["PUSAN PERIMETER", "s"]]], key: "BATTLE OF YEONGCHEON", keyStyle: "stone",
    split: { imgX: "22%", midSize: 78, keys: [{ text: "BATTLE OF", style: "stone", size: 100 }, { text: "YEONGCHEON", style: "yellow", size: 160 }] } },
  bloodyridge: { ep: "09", mid: [[["THE MEATGRINDER:", "r"]], [["3 WEEKS OF HELL", "s"]]], key: "BLOODY RIDGE", keyStyle: "stone",
    split: { imgX: "22%", midSize: 78, keys: [{ text: "BATTLE OF", style: "stone", size: 100 }, { text: "BLOODY RIDGE", style: "yellow", size: 136 }] } },
};
const REF: Record<string, RefDef> = {
  yongmunsan: { ep: "01", mid: [[["중공군 ", "w"], ["3개 사단", "r"], [" 격멸,", "w"]], [["1개 연대의 기적", "s"]]], key: "용문산 전투", keyStyle: "yellow" },
  dabudong: { ep: "02", mid: [[["대구 함락 직전", "r"], [",", "w"]], [["55일간의 결사항전", "s"]]], key: "다부동 전투", keyStyle: "stone" },
  baengma: { ep: "03", mid: [[["주인이 ", "w"], ["24번", "r"], [" 바뀐", "w"]], [["지옥의 능선", "s"]]], key: "백마고지", keyStyle: "stone" },
  jipyeong: { ep: "04", mid: [[["중공군 4개 사단", "r"], [" 완전 포위,", "w"]], [["퇴로는 없다", "s"]]], key: "지평리 전투", keyStyle: "yellow" },
  chuncheon: { ep: "05", mid: [[["개전 첫날 유일한 승리", "r"], [",", "w"]], [["3일간의 기적", "s"]]], key: "춘천 전투", keyStyle: "yellow" },
  jangjin: { ep: "06", mid: [[["영하 40도", "s"], [" 고립,", "w"]], [["12만 포위망", "r"], ["을 찢다", "w"]]], key: "장진호 전투", keyStyle: "stone" },
  betty: { ep: "07", mid: [[["소대원 ", "w"], ["34명", "r"], [" vs ", "w"], ["중공군 대대", "r"]], [["휴전 12일 전의 혈전", "s"]]], key: "베티고지 전투", keyStyle: "yellow" },
  yeongcheon: { ep: "08", mid: [[["영천이 ", "w"], ["뚫리면", "r"], [",", "w"]], [["부산이 ", "s"], ["끝장난다", "r"]]], key: "영천 대역전", keyStyle: "yellow",
    split: { imgX: "22%", midSize: 72, keys: [{ text: "영천", style: "stone", size: 128 }, { text: "대역전", style: "yellow", size: 205 }] } },
  bloodyridge: { ep: "09", mid: [[["능선이 피로 물든,", "r"]], [["3주간의 고지 지옥", "s"]]], key: "피의 능선", keyStyle: "yellow",
    split: { imgX: "22%", midSize: 72, keys: [{ text: "피의", style: "stone", size: 128 }, { text: "능선", style: "yellow", size: 205 }] } },
};
const CrackDefs: React.FC = () => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <defs>
      {/* 갈라진 돌 질감: 거친 노이즈로 글자 면을 부분적으로 깎아 균열·얼룩을 만든다 */}
      <filter id="crack" x="-5%" y="-5%" width="110%" height="110%" colorInterpolationFilters="sRGB">
        {/* 가는 균열선: turbulence 값이 0에 가까운 주름만 투명하게 */}
        <feTurbulence type="turbulence" baseFrequency="0.018 0.03" numOctaves={2} seed={7} result="t" />
        <feColorMatrix in="t" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  14 0 0 0 -0.35" result="veins" />
        {/* 잔 점박이 마모 */}
        <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={3} result="g" />
        <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  9 0 0 0 -2.2" result="speck" />
        <feComposite in="veins" in2="speck" operator="in" result="mask" />
        <feComposite in="SourceGraphic" in2="mask" operator="in" result="cut" />
        {/* 돌 표면 얼룩 */}
        <feTurbulence type="fractalNoise" baseFrequency="0.12" numOctaves={3} seed={11} result="shade" />
        <feColorMatrix in="shade" type="matrix" values="0.3 0 0 0 0.7  0.3 0 0 0 0.7  0.3 0 0 0 0.7  0 0 0 0 1" result="shadeC" />
        <feBlend in="cut" in2="shadeC" mode="multiply" result="sh" />
        <feComposite in="sh" in2="cut" operator="in" />
      </filter>
    </defs>
  </svg>
);
const KeyWord: React.FC<{ text: string; style: "red" | "stone" | "yellow" | "ice"; size: number; en?: boolean; soft?: boolean }> = ({ text, style, size, en, soft }) => {
  const base: React.CSSProperties = { fontFamily: en ? "'Bebas Neue', 'Oswald', sans-serif" : "'Black Han Sans', sans-serif", fontSize: size, lineHeight: 1, whiteSpace: "nowrap", letterSpacing: en ? 1 : -3 };
  const parts = style === "yellow" ? (en ? text.replace("-", " -").split(" ") : text.split(" ")) : [text];
  const fill = (i: number) => (style === "red" ? "#e3161d" : style === "stone" ? "#ffffff" : style === "ice" ? "#cdeeff" : i === 0 ? "#ffd000" : "#ffffff");
  return (
    <div style={{ position: "relative", display: "inline-block" }}>
      {/* 1층: 두꺼운 검은 외곽선 + 그림자 (균열 사이로 비치는 바탕) */}
      <div style={{ ...base, color: "#0a0a0a", WebkitTextStroke: "22px #000", paintOrder: "stroke fill", textShadow: "0 12px 34px rgba(0,0,0,.9), 0 0 3px #000" }}>
        {parts.map((p, i) => (
          <span key={i}>{i && !p.startsWith("-") ? " " : ""}{p}</span>
        ))}
      </div>
      {/* (soft) 균열 틈을 검정 대신 흐린 같은 색으로 채워 가독성 유지 */}
      {soft && (
        <div style={{ ...base, position: "absolute", left: 0, top: 0, opacity: 0.62 }}>
          {parts.map((p, i) => (
            <span key={i} style={{ color: fill(i) }}>{i && !p.startsWith("-") ? " " : ""}{p}</span>
          ))}
        </div>
      )}
      {/* 2층: 색 면 + 크랙/스톤 질감 */}
      <div style={{ ...base, position: "absolute", left: 0, top: 0, filter: "url(#crack)" }}>
        {parts.map((p, i) => (
          <span key={i} style={{ color: fill(i) }}>{i && !p.startsWith("-") ? " " : ""}{p}</span>
        ))}
      </div>
    </div>
  );
};
const RefThumb: React.FC<{ ep: string; en?: boolean }> = ({ ep, en }) => {
  const a = ep.replace(/_en$/, "");
  const d = (en ? REF_EN : REF)[a];
  const keySize = d.keySize || (en ? Math.min(230, Math.floor(900 / (d.key.length * 0.46))) : d.key.length <= 4 ? 200 : 168);
  const head = en ? "'Bebas Neue', 'Oswald', sans-serif" : "'Black Han Sans', sans-serif";
  return (
    <AbsoluteFill style={{ background: "#050505", overflow: "hidden" }}>
      <CrackDefs />
      <Img src={staticFile(`ep/${a}/ai/thumb_ref.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: d.pos || "50% 45%", filter: "brightness(1.2) contrast(1.2) saturate(1.2)" }} />
      {/* 순흑 제거: 포연·안개 톤으로 암부를 들어올림 (screen) */}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(120,128,140,.30) 0%, rgba(95,100,110,.22) 55%, rgba(80,84,92,.18) 100%)", mixBlendMode: "screen" }} />
      {/* 가벼운 비네트 + 글자 쪽만 살짝 어둡게 (블랙 크러시 없이) */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 40% 45%, rgba(0,0,0,0) 45%, rgba(10,12,16,.32) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(10,12,16,.42) 0%, rgba(10,12,16,.12) 45%, rgba(0,0,0,0) 70%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(315deg, rgba(10,12,16,.3) 0%, rgba(0,0,0,0) 26%)" }} />
      <div style={{ position: "absolute", left: 40, top: 30, right: 360 }}>
        {/* 상단: 회색 박스 태그 */}
        <div style={{ display: "inline-block", background: "rgba(225,225,225,.92)", color: "#111", fontFamily: head, fontSize: en ? 40 : 34, padding: "6px 18px 2px", border: "3px solid #fff", boxShadow: "0 6px 16px rgba(0,0,0,.6)", letterSpacing: 1 }}>
          {en ? `MAP OF WAR EP ${d.ep}` : `격전의 지도 EP ${d.ep}`}
        </div>
        {/* 중단: 2색 분할 위기 카피 */}
        <div style={{ marginTop: 18 }}>
          {d.mid.map((line, i) => (
            <div key={i} style={{ fontFamily: head, fontSize: en ? 84 : 66, lineHeight: en ? 1.0 : 1.12, letterSpacing: en ? 1 : 0, whiteSpace: "nowrap", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", textShadow: "0 6px 18px rgba(0,0,0,.85)" }}>
              {line.map(([t, c], j) => (
                <span key={j} style={{ color: SEG_COLOR[c] }}>{t}</span>
              ))}
            </div>
          ))}
        </div>
      </div>
      {/* 하단: 초대형 메인 키워드 (좌측, 우하단 25% 비움) */}
      <div style={{ position: "absolute", left: 30, bottom: 34 }}>
        <KeyWord text={d.key} style={d.keyStyle} size={keySize} en={en} />
      </div>
    </AbsoluteFill>
  );
};

const SplitThumb: React.FC<{ a: string; d: RefDef; en?: boolean }> = ({ a, d, en }) => {
  const sp = d.split!;
  const src = staticFile(`ep/${a}/ai/thumb_ref.jpg`);
  const head = en ? "'Bebas Neue', 'Oswald', sans-serif" : "'Black Han Sans', sans-serif";
  const PANEL = 540; // 왼쪽 글자 패널 폭
  return (
    <AbsoluteFill style={{ background: "#1b1d22", overflow: "hidden" }}>
      <CrackDefs />
      {/* 왼쪽: 같은 그림을 크게 흐리고 어둡게 → 순흑이 아닌 포연 질감 */}
      <Img src={src} style={{ position: "absolute", left: -80, top: -60, width: 1440, height: 840, objectFit: "cover", filter: "blur(22px) brightness(.42) contrast(1.1) saturate(1.1)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 15% 85%, rgba(200,60,30,.22) 0%, rgba(0,0,0,0) 45%)" }} />
      {/* 오른쪽: 선명한 그림, 왼쪽 가장자리만 부드럽게 녹임 */}
      <div style={{ position: "absolute", left: PANEL - 120, top: 0, width: 1280 - PANEL + 120, height: 720, WebkitMaskImage: "linear-gradient(90deg, transparent 0px, #000 170px)", maskImage: "linear-gradient(90deg, transparent 0px, #000 170px)" }}>
        <Img src={src} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `${sp.imgX} 50%`, filter: "brightness(1.2) contrast(1.2) saturate(1.25)" }} />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(120,128,140,.16) 0%, rgba(80,84,92,.10) 100%)", mixBlendMode: "screen" }} />
      </div>
      {/* 왼쪽 글자 */}
      <div style={{ position: "absolute", left: 40, top: 28, width: PANEL - 30 }}>
        <div style={{ display: "inline-block", background: "rgba(225,225,225,.94)", color: "#111", fontFamily: head, fontSize: en ? 38 : 32, padding: "6px 16px 2px", border: "3px solid #fff", boxShadow: "0 6px 16px rgba(0,0,0,.6)", letterSpacing: 1 }}>
          {en ? `MAP OF WAR EP ${d.ep}` : `격전의 지도 EP ${d.ep}`}
        </div>
        <div style={{ marginTop: 14 }}>
          {d.mid.map((line, i) => (
            <div key={i} style={{ fontFamily: head, fontSize: sp.midSize, lineHeight: en ? 0.98 : 1.14, letterSpacing: en ? 1 : -1, whiteSpace: "nowrap", WebkitTextStroke: "10px #000", paintOrder: "stroke fill", textShadow: "0 6px 18px rgba(0,0,0,.85)" }}>
              {line.map(([t, c], j) => (
                <span key={j} style={{ color: SEG_COLOR[c] }}>{t}</span>
              ))}
            </div>
          ))}
        </div>
      </div>
      <div style={{ position: "absolute", left: 30, bottom: 26, display: "flex", flexDirection: "column", alignItems: "flex-start", gap: en ? 0 : 2 }}>
        {sp.keys.map((k, i) => (
          <KeyWord key={i} text={k.text} style={k.style} size={k.size} en={en} soft />
        ))}
      </div>
    </AbsoluteFill>
  );
};

/* =====================================================================================
 * ★★★ 썸네일 표준 v5 — '파로호 공식' (2026-11-08 사용자 지시서, 채널 최고 성과 파로호 전투 분석)
 *   앞으로 만드는 롱폼 에피소드는 PAROHO_STD 표에 한 줄 → 한국어 A안이 이 디자인으로 렌더 (COLLAGE·FRONT·MAPT보다 우선)
 *   [좌 55%] 고대비 흑백 3D 작전 지도 + 붉은 타깃 링 + 기동 진격 화살표   [우 45%] 인물 흑백 누끼 + 선명한 외곽선
 *   [좌상단] 네온 레드 증언 따옴표 56~64px   [하단] 텍스트 뒤에만 깔리는 블랙 그라데이션
 *   [최하단] 좌측 정렬 2줄 — Line1 흰색 / Line2 레드 #FF2222. 중요한 줄(emphasis, 기본 2)이 폭을 꽉 채우고 다른 줄도 86% 안에서 최대한 채움 (2026-11-08 사용자 수정)
 *   ⚠️ 오른쪽 200px은 유튜브 재생시간 배지 자리: 글자가 x 1720을 절대 넘지 않게 실측 폭으로 축소, 그래도 너무 작아지면 Line2를 두 줄로
 * ===================================================================================== */
export type ThumbTarget = { x: number; y: number; r?: number; label?: string }; // 캔버스 픽셀 좌표(1920×1080)
export type ThumbPlace = { x: number; y: number; label: string }; // 캔버스 픽셀 좌표, 점은 (x,y) 이름표는 그 위
export type ThumbArrow = { pts: [number, number][]; color?: "red" | "ally" } // red = 적, ally = 아군(노랑 — 강·호수 파랑과 겹치지 않게); // 마지막 점이 화살촉

export interface ThumbnailProps {
  quote: string; // 예: "호수 전체가 시체로 뒤덮였다" (따옴표는 자동으로 붙음)
  titleLine1: string; // 예: "사흘 밤낮 60km를 쫓아가"
  titleLine2: string; // 예: "3만 대군이 몰살당한 이유"
  mapImage: string; // 좌측 3D 전술 지도 이미지 경로 (public 기준, 예: geo/paroho_zoom.webp)
  characterCutout: string; // 우측 사료 인물 누끼 이미지 경로 (public 기준)
  stampText?: string; // 선택: 직인 도장 문구 (예: "결 사항 전")
  emphasis?: 1 | 2; // 더 중요해서 크게 키울 줄 (기본 2 = 결과·호기심 줄)
  // ↓ 지시서 인터페이스에 없는 선택 항목: 타깃 링·화살표 좌표와 지도·인물 구도는 에피소드마다 달라 값이 필요함
  targets?: ThumbTarget[];
  places?: ThumbPlace[]; // 호수·강·산 등 지형지물 이름표
  arrows?: ThumbArrow[];
  mapCrop?: { cx: number; cy: number; zoom: number }; // 이미지 안에서 화면 중앙에 올 지점(0~1)과 확대 배율
  characterPos?: string; // 인물 object-position (기본 "50% 0%")
  stampPos?: { x: number; y: number }; // 도장 중심 좌표 (기본 지도 왼쪽 아래)
}

// 표의 열쇠 = 에피소드 id. "paroho:sample"은 지시서 예시 검수용이라 실제 EP13 썸네일에는 영향 없음
export const PAROHO_STD: Record<string, ThumbnailProps> = {
  // EP23 장사상륙작전 — 지도 좌표는 개략, 인물은 AI 상징 학도병(사료풍)
  "ep23-jangsari": {
    quote: "우리가 여기서 버텨야 인천이 산다!",
    titleLine1: "인천을 위해 목숨을 던진 학도병",
    titleLine2: "장사상륙작전",
    mapImage: "geo/jangsa_sea.webp",
    characterCutout: "ep/ep23-jangsari/ai/thumb_subject.png",
    stampText: "학 도 의 용",
    mapCrop: { cx: 0.6127, cy: 0.638, zoom: 1.6 },
    targets: [{ x: 550, y: 393, r: 72 }],
    places: [{ x: 655, y: 345, label: "문산호" }, { x: 640, y: 195, label: "7번 국도" }, { x: 900, y: 250, label: "동해" }, { x: 400, y: 395, label: "200고지" }],
    arrows: [
      { pts: [[250, 215], [370, 275], [492, 345]], color: "red" },
      { pts: [[960, 345], [800, 350], [680, 355]], color: "ally" },
    ],
    characterPos: "50% 0%",
    stampPos: { x: 860, y: 560 },
  },
  // EP24 현리 전투 — 지도 좌표는 개략, 인물은 AI 상징 국군 병사(사료풍)
  "ep24-hyeonri": {
    quote: "퇴로가 끊겼다, 전 군단은 산으로 분산하라",
    titleLine1: "하룻밤 만에 군단 전체가 증발해버린",
    titleLine2: "현리 오마치고개의 비극",
    mapImage: "geo/hyeonri_zoom.webp",
    characterCutout: "ep/ep24-hyeonri/ai/thumb_subject.png",
    mapCrop: { cx: 0.6766, cy: 0.4347, zoom: 1.1 },
    targets: [{ x: 480, y: 520, r: 80, label: "오마치고개" }],
    places: [{ x: 734, y: 195, label: "현리" }],
    arrows: [
      { pts: [[120, 200], [290, 350], [425, 470]], color: "red" },
      { pts: [[720, 230], [630, 360], [545, 465]], color: "ally" },
    ],
    characterPos: "50% 0%",
  },
  // EP25 수도고지·지형능선 — 지시서 카피 그대로 ('7번'은 사료 미확인 · 사용자 지시로 유지). 좌표는 capital_zoom 위 미군 그리드(수도고지 CT 905493 · 지형능선 CT 878498), 공세 축선은 개략
  "ep25-capitalhill": {
    quote: "진지를 뺏기면 우리 사단은 갈 곳이 없다",
    titleLine1: "7번 빼앗기고 7번 되찾아낸",
    titleLine2: "수도고지 피의 사투",
    mapImage: "geo/capital_zoom.webp",
    characterCutout: "ep/ep25-capitalhill/ai/thumb_cut.png",
    mapCrop: { cx: 0.6792, cy: 0.3874, zoom: 1.2 },
    targets: [
      { x: 640, y: 480, r: 84, label: "수도고지" },
      { x: 279, y: 421, r: 62, label: "지형능선" },
    ],
    places: [{ x: 936, y: 598, label: "북한강" }],
    arrows: [
      { pts: [[560, 150], [600, 300], [628, 385]], color: "red" },
      { pts: [[960, 170], [820, 300], [705, 420]], color: "red" },
      { pts: [[250, 180], [268, 290], [276, 345]], color: "red" },
      { pts: [[612, 760], [628, 660], [638, 575]], color: "ally" },
    ],
    characterPos: "50% 0%",
  },
  // EP26 승호리 철교 — 지시서 카피 그대로 (미군 약 500소티 · 한국 공군 14소티: 국방부 군사편찬연구소). 철교 위치는 개략
  "ep26-seungho": {
    quote: "미군도 포기한 다리, 우리가 깨부순다",
    titleLine1: "미군 500번 실패한 철교를",
    titleLine2: "한국 공군이 박살 낸 방법",
    mapImage: "geo/seungho_zoom.webp",
    characterCutout: "ep/ep26-seungho/ai/thumb_cut.png",
    mapCrop: { cx: 0.5, cy: 0.517, zoom: 1.15 },
    targets: [{ x: 528, y: 520, r: 90, label: "승호리 철교" }],
    places: [{ x: 300, y: 700, label: "남강" }],
    arrows: [
      { pts: [[960, 140], [780, 300], [600, 470]], color: "ally" },
      { pts: [[1010, 400], [820, 460], [625, 510]], color: "ally" },
    ],
    stampText: "1,500피트",
    stampPos: { x: 300, y: 250 },
    characterPos: "50% 0%",
  },
  // EP27 통영상륙작전 — 사용자 지시서 카피 그대로 (따옴표의 '1개 연대'는 사료 미확인 · 전달 때 고지). 지도 = 통영반도 목(원문고개) 근접 z14, 좌표 개략
  "ep27-tongyeong": {
    quote: "원문고개를 막아라, 적 1개 연대를 가둔다",
    titleLine1: "한국 최초의 단독 상륙작전",
    titleLine2: "귀신 잡는 해병의 탄생",
    mapImage: "geo/tongyeong_zoom_sea.webp",
    characterCutout: "ep/ep27-tongyeong/ai/thumb_cut.png",
    mapCrop: { cx: 0.685, cy: 0.5134, zoom: 1.0 },
    targets: [
      { x: 380, y: 300, r: 92, label: "원문고개" },
      { x: 497, y: 489, r: 58, label: "망일봉" },
    ],
    places: [{ x: 905, y: 335, label: "견내량" }, { x: 470, y: 618, label: "통영" }],
    arrows: [
      { pts: [[990, 190], [820, 262], [690, 318], [500, 304]], color: "ally" },
      { pts: [[690, 340], [600, 410], [535, 455]], color: "ally" },
      { pts: [[70, 190], [180, 245], [275, 285]], color: "red" },
    ],
    stampText: "퇴로 차단",
    stampPos: { x: 820, y: 470 },
    characterPos: "50% 0%",
  },
  // EP28 포항 안강·기계 & 형산강 — 사용자 지시서 카피 그대로 (따옴표 '10시간'은 기록상 11시간 · 전달 때 고지). 지도 = 포항 시가지·형산강 하구 z14, 포항여중 위치 개략
  "ep28-pohang": {
    quote: "우리가 10시간을 버텨야 부산이 산다",
    titleLine1: "부산 턱밑까지 밀려온 적을 막아선",
    titleLine2: "학도병 71명과 포항 결전",
    mapImage: "geo/pohang_zoom_sea.webp",
    characterCutout: "ep/ep28-pohang/ai/thumb_cut.png",
    mapCrop: { cx: 0.7166, cy: 0.5088, zoom: 0.8 },
    targets: [{ x: 470, y: 230, r: 82 }],
    places: [{ x: 470, y: 405, label: "포항여중" }, { x: 760, y: 560, label: "형산강" }, { x: 900, y: 235, label: "영일만" }],
    arrows: [
      { pts: [[150, 360], [280, 310], [392, 262]], color: "red" },
      { pts: [[110, 80], [270, 160], [395, 210]], color: "red" },
      { pts: [[520, 320], [555, 440], [585, 550]], color: "ally" },
    ],
    stampText: "11시간 사수",
    stampPos: { x: 800, y: 400 },
    characterPos: "50% 0%",
  },
  "paroho:sample": {
    quote: "호수 전체가 시체로 뒤덮였다",
    titleLine1: "사흘 밤낮 60km를 쫓아가",
    titleLine2: "3만 대군이 몰살당한 이유",
    mapImage: "geo/paroho_zoom.webp",
    characterCutout: "ep/paroho/ai/thumb_subject.png",
    mapCrop: { cx: 0.4853, cy: 0.5428, zoom: 1.465 },
    targets: [{ x: 560, y: 355, r: 76, label: "화천댐" }],
    places: [{ x: 840, y: 375, label: "파로호" }],
    arrows: [
      { pts: [[860, 690], [760, 600], [600, 385]], color: "red" },
      { pts: [[175, 690], [178, 450]], color: "ally" },
      { pts: [[470, 690], [512, 505]], color: "ally" },
    ],
  },
};

const P5 = {
  red: "#FF2222", ally: "#FFD400", water: "#1E8FFF", font: "'Pretendard', 'Black Han Sans', sans-serif",
  left: 60, safeRight: 200, bottom: 34, mapW: 1056,
  maxMain: 190, ratio: 0.86, maxBlock: 400, minLine: 84, // 강조 줄 상한 / 다른 줄은 강조 줄의 86%까지 / 글자 묶음 높이 상한(얼굴 보호) / 이보다 작아지면 두 줄로 나눔
  stroke: 10, quoteMax: 64, quoteMin: 40,
};
const P5_TEXT_W = CW - P5.left - P5.safeRight - P5.stroke;

const splitMiddle = (t: string): string[] => {
  const sp = [...t.matchAll(/ /g)].map((m) => m.index as number);
  if (!sp.length) return [t];
  const i = sp.reduce((a, b) => (Math.abs(b - t.length / 2) < Math.abs(a - t.length / 2) ? b : a));
  return [t.slice(0, i), t.slice(i + 1)];
};

// 글꼴 실측 폭 (100px 기준, 자간 -0.02em 반영) — 측정 끝날 때까지 렌더를 멈춤
// 지형지물: water.json의 호수·강을 지도 이미지와 같은 좌표로 또렷한 파랑으로 칠함 (mapImage 파일명이 rasters.json에 있을 때)
type P5Water = { r: CRaster & { w: number; h: number }; lakes: number[][][]; rivers: number[][][] };
const useP5Water = (mapImage: string) => {
  const [data, setData] = useState<P5Water | null>(null);
  const [hd] = useState(() => delayRender("p5-water"));
  useEffect(() => {
    const stem = mapImage.split("/").pop()!.replace(/\.[a-z]+$/i, "");
    Promise.all([fetch(staticFile("geo/rasters.json")).then((x) => x.json()), fetch(staticFile("geo/water.json")).then((x) => x.json())])
      .then(([rs, w]) => {
        const r = rs.find((x: any) => x.name === stem);
        if (!r) return;
        const inside = (q: number[]) => q[0] > r.west && q[0] < r.east && q[1] > r.south && q[1] < r.north;
        setData({
          r,
          lakes: (w.lakes as number[][][]).filter((ring) => ring.some(inside)),
          rivers: (w.rivers as { lines: number[][][] }[]).flatMap((x) => x.lines).filter((l) => l.some(inside)),
        });
      })
      .catch(() => setData(null))
      .finally(() => continueRender(hd));
  }, [mapImage]);
  return data;
};

const useP5Measure = (texts: string[], opt?: { load: string; font: string }) => {
  const [fn, setFn] = useState<((t: string) => number) | null>(null);
  const [hd] = useState(() => delayRender("p5-measure"));
  useEffect(() => {
    document.fonts.load(`900 100px '${opt?.load ?? "Pretendard"}'`, texts.join(""))
      .then(() => document.fonts.ready)
      .then(() => {
        const ctx = document.createElement("canvas").getContext("2d")!;
        ctx.font = `900 100px ${opt?.font ?? P5.font}`;
        setFn(() => (t: string) => (ctx.measureText(t).width - 2 * Math.max(0, [...t].length - 1)) / 100);
      })
      .finally(() => continueRender(hd));
  }, [texts.join("|")]);
  return fn;
};

const P5Target: React.FC<{ t: ThumbTarget }> = ({ t }) => {
  const r = t.r ?? 76;
  const tick = r * 0.28;
  const ticks: [number, number, number, number][] = [
    [-r - tick * 1.5, 0, -r + tick, 0], [r - tick, 0, r + tick * 1.5, 0], [0, -r - tick * 1.5, 0, -r + tick], [0, r - tick, 0, r + tick * 1.5],
  ];
  return (
    <g transform={`translate(${t.x} ${t.y})`}>
      <circle r={r} fill="rgba(255,34,34,.28)" stroke="#000" strokeWidth={14} opacity={0.55} />
      <circle r={r} fill="none" stroke={P5.red} strokeWidth={9} />
      <circle r={r * 1.3} fill="none" stroke={P5.red} strokeWidth={4} strokeDasharray="20 14" />
      {ticks.map(([a, b, c, d], i) => <line key={i} x1={a} y1={b} x2={c} y2={d} stroke={P5.red} strokeWidth={7} />)}
      <circle r={9} fill="#fff" stroke={P5.red} strokeWidth={5} />
    </g>
  );
};

const P5Arrow: React.FC<{ a: ThumbArrow }> = ({ a }) => {
  const c = a.color === "ally" ? P5.ally : P5.red;
  const n = a.pts.length;
  const [x1, y1] = a.pts[n - 2];
  const [x2, y2] = a.pts[n - 1];
  const ang = Math.atan2(y2 - y1, x2 - x1);
  const L = 58, W = 32;
  const bx = x2 - Math.cos(ang) * L, by = y2 - Math.sin(ang) * L;
  const nx = -Math.sin(ang) * W, ny = Math.cos(ang) * W;
  const shaft = [...a.pts.slice(0, -1), [bx, by]].map((p) => p.join(",")).join(" ");
  const head = `${x2},${y2} ${bx + nx},${by + ny} ${bx - nx},${by - ny}`;
  return (
    <g>
      <polyline points={shaft} fill="none" stroke="#000" strokeOpacity={0.95} strokeWidth={22} strokeLinejoin="round" />
      <polygon points={head} fill="#000" fillOpacity={0.95} stroke="#000" strokeOpacity={0.95} strokeWidth={10} strokeLinejoin="round" />
      <polyline points={shaft} fill="none" stroke={c} strokeWidth={12} strokeLinejoin="round" />
      <polygon points={head} fill={c} />
    </g>
  );
};

export const ParohoThumb: React.FC<{ d: ThumbnailProps }> = ({ d }) => {
  const quoteText = /^["“]/.test(d.quote) ? d.quote : `“${d.quote}”`;
  const measure = useP5Measure([quoteText, d.titleLine1, d.titleLine2]);
  const water = useP5Water(d.mapImage);

  // ── 크기 규칙: 강조 줄은 안전 폭(x 1720까지)을 꽉 채우고, 다른 줄도 강조 줄의 86% 안에서 최대한 폭을 채운다 ──
  const main = d.emphasis ?? 2;
  const fitW = (t: string) => (measure ? P5_TEXT_W / measure(t) : 100);
  let line2 = [d.titleLine2];
  if (fitW(d.titleLine2) < P5.minLine) line2 = splitMiddle(d.titleLine2);
  const w1 = fitW(d.titleLine1);
  const w2 = Math.min(...line2.map(fitW));
  let sMain = Math.min(P5.maxMain, main === 1 ? w1 : w2);
  let sSub = Math.min(main === 1 ? w2 : w1, sMain * P5.ratio);
  const rows = (main === 1 ? [sMain, ...line2.map(() => sSub)] : [sSub, ...line2.map(() => sMain)]).reduce((a, v) => a + v * 1.12, 0);
  const shrink = Math.min(1, P5.maxBlock / rows);
  sMain *= shrink;
  sSub *= shrink;
  const s1 = Math.floor(main === 1 ? sMain : sSub);
  const s2 = Math.floor(main === 1 ? sSub : sMain);
  const blockH = s1 * 1.12 + s2 * 1.12 * line2.length;
  const dimH = Math.round(blockH + P5.bottom + 110); // 텍스트 뒤에만 깔리는 컴팩트 그라데이션

  const qs = measure ? Math.max(P5.quoteMin, Math.min(P5.quoteMax, Math.floor((P5.mapW - P5.left - 8) / measure(quoteText)))) : P5.quoteMax;
  const crop = d.mapCrop ?? { cx: 0.5, cy: 0.5, zoom: 1 };
  const mapW = CW * crop.zoom;
  const mapL = CW / 2 - crop.cx * mapW;
  const mapT = CH / 2 - crop.cy * mapW;
  const merc = (la: number) => Math.log(Math.tan(Math.PI / 4 + (la * Math.PI) / 360));
  const wxy = (q: number[]) => {
    const r = water!.r;
    const fy = (merc(r.north) - merc(q[1])) / (merc(r.north) - merc(r.south));
    return `${(mapL + ((q[0] - r.west) / (r.east - r.west)) * mapW).toFixed(1)},${(mapT + fy * mapW * (r.h / r.w)).toFixed(1)}`;
  };
  const stamp = d.stampPos ?? { x: 860, y: CH - dimH - 70 };
  const titleStyle: React.CSSProperties = {
    fontFamily: P5.font, fontWeight: 900, lineHeight: 1.12, letterSpacing: "-0.02em", whiteSpace: "nowrap",
    WebkitTextStroke: `${P5.stroke}px #000`, paintOrder: "stroke fill", textShadow: "0 5px 0 #000, 0 10px 16px rgba(0,0,0,.95)",
  };

  return (
    <AbsoluteFill style={{ background: "#0a0a0a", overflow: "hidden" }}>
      <style>{`@font-face{font-family:'Pretendard';font-weight:900;font-style:normal;src:url(${staticFile("fonts/Pretendard-Black.woff2")}) format('woff2');}`}</style>
      {/* 지도: 끊김 없이 전체에 깔되 전황은 좌측 55%에, 우측은 눌러서 인물을 분리 */}
      <Img
        src={staticFile(d.mapImage)}
        style={{ position: "absolute", width: mapW, height: "auto", left: mapL, top: mapT, filter: "grayscale(1) brightness(0.58) contrast(1.7)" }}
      />
      {water && (
        <svg width={CW} height={CH} style={{ position: "absolute", inset: 0 }}>
          {water.rivers.map((l, i) => <polyline key={`c${i}`} points={l.map(wxy).join(" ")} fill="none" stroke="#04152e" strokeWidth={13} strokeLinejoin="round" strokeLinecap="round" />)}
          {water.lakes.map((ring, i) => <polygon key={`d${i}`} points={ring.map(wxy).join(" ")} fill="#04152e" stroke="#04152e" strokeWidth={7} strokeLinejoin="round" />)}
          {water.rivers.map((l, i) => <polyline key={`r${i}`} points={l.map(wxy).join(" ")} fill="none" stroke={P5.water} strokeWidth={7} strokeLinejoin="round" strokeLinecap="round" />)}
          {water.lakes.map((ring, i) => <polygon key={`l${i}`} points={ring.map(wxy).join(" ")} fill={P5.water} />)}
        </svg>
      )}
      <AbsoluteFill style={{ background: `linear-gradient(to right, transparent ${((P5.mapW - 120) / CW) * 100}%, rgba(0,0,0,.5) ${((P5.mapW + 180) / CW) * 100}%)` }} />
      <svg width={CW} height={CH} style={{ position: "absolute", inset: 0 }}>
        {(d.arrows ?? []).map((a, i) => <P5Arrow key={i} a={a} />)}
        {(d.targets ?? []).map((t, i) => <P5Target key={i} t={t} />)}
      </svg>
      {(d.targets ?? []).filter((t) => t.label).map((t, i) => (
        <div key={i} style={{ position: "absolute", left: t.x, top: t.y - (t.r ?? 76) * 1.3 - 78, transform: "translateX(-50%)", background: "#000", border: "3px solid #fff", borderRadius: 6, padding: "4px 18px", color: "#fff", fontFamily: P5.font, fontWeight: 900, fontSize: 46, whiteSpace: "nowrap" }}>{t.label}</div>
      ))}

      {(d.places ?? []).map((t, i) => (
        <React.Fragment key={i}>
          <div style={{ position: "absolute", left: t.x - 11, top: t.y - 11, width: 22, height: 22, borderRadius: 11, background: "#fff", border: "5px solid #000" }} />
          <div style={{ position: "absolute", left: t.x, top: t.y - 82, transform: "translateX(-50%)", background: "#000", border: "3px solid #fff", borderRadius: 6, padding: "4px 18px", color: "#fff", fontFamily: P5.font, fontWeight: 900, fontSize: 46, whiteSpace: "nowrap" }}>{t.label}</div>
        </React.Fragment>
      ))}

      {/* 우측 45%: 인물 흑백 누끼 + 흰 림 외곽선 */}
      <Img
        src={staticFile(d.characterCutout)}
        style={{
          position: "absolute", left: P5.mapW - 60, top: 0, width: CW - P5.mapW + 60, height: CH, objectFit: "cover", objectPosition: d.characterPos ?? "50% 0%",
          filter: "grayscale(1) contrast(1.3) drop-shadow(0 0 1.5px #fff) drop-shadow(0 0 1.5px #fff) drop-shadow(0 0 22px rgba(0,0,0,.9))",
          WebkitMaskImage: "linear-gradient(to right, transparent 0, #000 13%)",
        }}
      />

      {/* 하단 블랙 그라데이션 — 텍스트 뒤쪽만 */}
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: dimH, background: "linear-gradient(to bottom, rgba(0,0,0,0) 0%, rgba(0,0,0,.82) 30%, #000 58%, #000 100%)" }} />

      {d.stampText && (
        <div style={{ position: "absolute", left: stamp.x, top: stamp.y, transform: "translate(-50%,-50%) rotate(-8deg)", border: `7px solid ${P5.red}`, outline: `3px solid ${P5.red}`, outlineOffset: 5, padding: "4px 24px", color: P5.red, background: "rgba(0,0,0,.55)", fontFamily: P5.font, fontWeight: 900, fontSize: 68, whiteSpace: "nowrap" }}>{d.stampText}</div>
      )}

      {/* 좌상단 증언 따옴표 */}
      <div style={{ position: "absolute", left: P5.left, top: 40, fontFamily: P5.font, fontWeight: 900, fontSize: qs, lineHeight: 1.15, letterSpacing: "-0.02em", color: P5.red, whiteSpace: "nowrap", WebkitTextStroke: "8px #000", paintOrder: "stroke fill", textShadow: "0 4px 10px rgba(0,0,0,.95)" }}>{quoteText}</div>

      {/* 하단 2단 카피 — 오른쪽 200px 비움 */}
      <div style={{ position: "absolute", left: P5.left, right: P5.safeRight, bottom: P5.bottom }}>
        <div style={{ ...titleStyle, fontSize: s1, color: "#FFFFFF" }}>{d.titleLine1}</div>
        {line2.map((t, i) => <div key={i} style={{ ...titleStyle, fontSize: s2, color: P5.red }}>{t}</div>)}
      </div>
    </AbsoluteFill>
  );
};


/* =====================================================================================
 * ★★★★★ 썸네일 표준 v3 = 레퍼런스 '베트콩 시점' 공식 (2026-11-18 사용자 지시 · war-docu·map-of-war 공통 · 이후 모든 신규 롱폼 한국어 A안)
 *   (PAROHO_V2 표 이름·필드는 그대로 두고 디자인만 교체 — 기존 등록분도 이 디자인으로 렌더)
 *   ① 배경: 에피소드 대본 핵심 장면의 사료 사진(또는 재연 그림) Full-Bleed **컬러**(map-of-war는 2026-11-19 사용자 지시로 흑백 → 컬러, gray 기본 false · war-docu는 흑백 유지) — 장면 사진 `ep/<ep>/photos/sNNN_photo_0.jpg` 그대로 지정 가능
 *   ② 최상단 가운데: 검은 라운드 박스 한 줄 `top` — “ ” 안 문구는 노랑 강조 (예: “베트콩 시점”에서 보는 한국군의 전투력)
 *   ③ 사진 위 흰 라벨 + 휘어진 흰 화살표 `note` {text, x, y(라벨 중심), to:[x,y](가리킬 곳)} (예: 당시 파병된 한국군)
 *   ④ 하단: 사진이 솔리드 블랙 바닥판으로 녹아들고 그 위 2줄 카피 — Line 1 흰색 / Line 2 빨강 #FF2B2B (조금 더 크게)
 *      글자 크기: 실측 글꼴 폭으로 좌우 56px 여백 안(1808px)을 꽉 채움, Line 2 상한 210px, Line 1은 Line 2의 94% 이하
 *      줄당 9~13자 권장 — 120px 밑으로 내려가면 카피를 줄일 것
 *   ⑤ 오른쪽 아래 재생시간 배지 여백 없음 (2026-11-18 사용자: 시간 표시는 넣지 않음 → 글자를 가로 끝까지)
 *   카피 공식: top = “[적·상대] 시점”에서 본 [주인공]의 [무엇] / Line 1 = [강한 상대·불리한 전제] / Line 2 = [의외의 결과] + "~한 이유"
 * ===================================================================================== */
export interface ThumbV2Props {
  bg: string; // public 기준 배경 경로 (Full-Bleed) — 사료 사진 권장
  bgPos?: string; // object-position (기본 "50% 40%")
  bgFilter?: string; // 직접 지정하면 gray보다 우선
  colorize?: boolean; // 2026-11-24: false면 흑백 배경 사진의 DDColor 컬러 복원을 하지 않음 (pipeline/colorize.py)
  gray?: boolean; // map-of-war 기본 false (컬러 · 2026-11-19 사용자 지시). true면 흑백
  line1: string; // 위 줄 (흰색)
  line2: string; // 아래 줄 (빨강)
  color2?: string; // 기본 #FF2B2B
  top?: string; // 최상단 검은 박스 한 줄 — “ ” 안은 노랑
  note?: ThumbNote; // 사진 설명 라벨 + 화살표
  badge?: string; // (이전 v2) 좌상단 붉은 배지 — 새 공식에서는 쓰지 않음
  targets?: ThumbTarget[];
  arrows?: ThumbArrow[];
  // ★ v4 '조회수 레퍼런스' 공식 (2026-11-24~ · remotion/HitThumb.tsx) — tag가 있으면 v4 디자인으로 렌더 (top·badge는 무시)
  tag?: string; // 왼쪽 위 태그 박스 (대본에 맞게 창작, "장소 | 연월" 등)
  tagStyle?: HitTagStyle; // red · cream · black · yellow · white
  box2?: boolean | string; // 2줄째를 빨간(또는 지정색) 박스 위 흰 글자로
  align?: "left" | "center" | "right";
  size?: number; // 글자 크기 직접 지정
  bubble?: HitBubble; // 말풍선
  // ★ v5 'TV 우선' (2026-11-26 · docs/THUMB_STANDARD_V5.md) — tv: true면 글자를 위쪽 절반에
  tv?: boolean;
  focus?: HitFocus; // 주인공 스포트라이트 {x,y,rx,ry,dim}
  cut?: string; // 주인공 누끼 PNG (pipeline/thumb_cut.py가 배경과 같은 크기로 만듦) — "ep/<ep>/thumbcut/<이름>.png"
  label?: HitLabel; // 주인공 이름표 {text,x,y,style}
  why?: { q: string; e: string }; // (렌더 안 함) 이 썸네일이 시청자에게 던지는 질문(q)과 감정(e) — 기획 기록
  alts?: Partial<ThumbV2Props>[]; // v5: 문구 시안 여러 개 → A2, A3, … (줄 끝 // ALTS:<ep> n=<개수>)
  alt?: { line1: string; line2: string; color2?: string; top?: string; note?: ThumbNote; tag?: string; tagStyle?: HitTagStyle; box2?: boolean | string; align?: "left" | "center" | "right"; bubble?: HitBubble; size?: number }; // A2 카피 시안
}
export type ThumbNote = { text: string; x: number; y: number; to: [number, number]; size?: number };
export const PAROHO_V2: Record<string, ThumbV2Props> = {
  // 새 에피소드마다 대본 핵심 장면 사진(사료 사진이 있으면 `ep/<ep>/photos/sNNN_photo_0.jpg`, 없으면 재연 그림 thumb_bg)과
  // 카피(top·line1·line2·note)를 이 표에 한 줄 추가 → Actions mode=thumb가 thumbnails/<ep>_ko_A.png·_ko_A2.png 렌더
  // EP01 마라톤 (기원전 490): 고대라 사료 사진이 없어 재연 그림(thumb_bg)을 컬러로. 헤로도토스: 아테네군에 기병·궁수 없음
  "ep01-marathon": {
    bg: "ep/ep01-marathon/ai/thumb_bg.jpg",
    bgPos: "50% 45%",
    bgFilter: "contrast(1.12) saturate(1.1) brightness(1.15)", // 컬러 (2026-11-19 흑백 → 컬러) · 재연 그림이 어두워 밝기 보정
    top: "“페르시아 시점”에서 본 아테네군의 돌격",
    line1: "기병도 궁수도 없던 아테네가",
    line2: "제국을 바다로 쫓아낸 이유",
    note: { text: "아테네 중장보병", x: 1200, y: 290, to: [1010, 395] },
    alt: { line1: "달려서 덮쳤다", line2: "제국이 도망쳤다" }, // ALTS:ep01-marathon
  },
  // EP02 살라미스 (기원전 480): 고대라 사료 사진 대신 재연 그림(thumb_bg) 컬러. 헤로도토스 378척 vs 현대 추정 600~1,000척, 손실 약 40 대 200(디오도로스)
  "ep02-salamis": {
    bg: "ep/ep02-salamis/ai/thumb_bg.jpg",
    bgPos: "50% 45%",
    bgFilter: "contrast(1.12) saturate(1.1) brightness(1.15)", // 컬러
    top: "“페르시아 시점”에서 본 그리스 함대의 덫",
    line1: "아테네를 불태운 대함대가",
    line2: "좁은 해협에서 무너진 이유",
    note: { text: "뒤엉킨 페르시아 함대", x: 1340, y: 250, to: [1180, 400] },
    alt: { line1: "좁은 해협으로", line2: "대함대를 꾀었다" }, // ALTS:ep02-salamis
  },
  // EP03 가우가멜라 (기원전 331): 재연 그림(thumb_bg) 컬러 — 왼쪽 알렉산드로스 기병, 오른쪽 안개 속 다리우스의 황금 전차
  "ep03-gaugamela": {
    bg: "ep/ep03-gaugamela/ai/thumb_bg.jpg",
    bgPos: "50% 4%", // 알렉산드로스 얼굴이 위 검은 박스에 가리지 않게 위쪽까지 보이게
    bgFilter: "contrast(1.1) saturate(1.1) brightness(1.05)", // 컬러
    top: "“페르시아 시점”에서 본 알렉산드로스의 돌격",
    line1: "직접 고른 전장에서",
    line2: "대왕이 먼저 도망친 이유",
    note: { text: "다리우스의 황금 전차", x: 1460, y: 190, to: [1500, 380] },
    alt: { line1: "단 한 번의 돌격", line2: "대왕이 도망쳤다" }, // ALTS:ep03-gaugamela
  },
  // EP04 칸나이 (기원전 216): 재연 그림(thumb_bg) 컬러 — 로마군 등 뒤에서 본, 초승달처럼 휘어 들어가는 카르타고 전열과 양옆·뒤로 닫히는 포위
  "ep04-cannae": {
    bg: "ep/ep04-cannae/ai/thumb_bg.jpg",
    bgPos: "50% 40%",
    bgFilter: "contrast(1.1) saturate(1.1) brightness(1.08)", // 컬러
    // v4 '조회수 레퍼런스' 공식 (2026-11-24) — 태그·강조색은 대본에서 (약 8만 6천 vs 약 5만, 하루, 일부러 얇게 세운 가운데)
    tag: "칸나이 | 기원전 216",
    tagStyle: "cream",
    line1: "[2배 가까운] 로마군이",
    line2: "하루 만에 {갇힌} 이유",
    note: { text: "일부러 밀려난 가운데", x: 1420, y: 250, to: [1300, 400] },
    alt: { tag: "한니발의 덫", tagStyle: "black", line1: "일부러 {밀려} 주고", line2: "통째로 포위했다", box2: true }, // ALTS:ep04-cannae
  },
  // EP05 알레시아 (기원전 52): 재연 그림(thumb_bg) 컬러 — 언덕 위 도시를 두른 두 겹 로마 벽과 바깥 언덕에서 몰려오는 구원군
  // v5 'TV 우선' (2026-11-26) — 글자는 위쪽 46% 안, 주인공(두 겹 벽)은 가운데~아래. 숫자는 카이사르 기록(성 안 8만 · 구원군 보병 약 25만)
  "ep05-alesia": {
    // 2026-11-28 사용자 지시: 배경을 밝은 낮·선명한 색으로 (예전 어두운 주황 그림은 무슨 장면인지 안 보임) — 주변 어둡게(focus) 없음
    bg: "ep/ep05-alesia/ai/thumb_bg3.jpg",
    bgPos: "50% 60%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러
    tv: true,
    tag: "알레시아 | 기원전 52",
    tagStyle: "red",
    line1: "안에 [8만] 밖에 [25만]",
    line2: "그래도 {이긴} 이유",
    label: { text: "두 겹의 로마 벽", x: 1340, y: 640, style: "yellow" },
    why: { q: "안팎으로 둘러싸인 쪽이 어떻게 이겼나?", e: "의아함 · 긴장" },
    alts: [
      { tag: "카이사르의 벽", tagStyle: "black", line1: "포위하다가", line2: "{포위당했다}", box2: true }, // 단정 반전형
      { bg: "ep/ep05-alesia/ai/thumb_bg.jpg", tag: "16km + 21km", tagStyle: "cream", line1: "[두 겹] 벽 사이에", line2: "스스로 갇힌 로마군" }, // 미스터리형 · 위에서 본 두 겹 벽
      { bg: "ep/ep05-alesia/ai/thumb_bg2.jpg", tag: "기원전 52 | 갈리아", tagStyle: "yellow", line1: "[5배]의 적에게", line2: "둘러싸인 카이사르" }, // 숫자 대비형 · 몰려오는 대군 시점
    ],
  }, // ALTS:ep05-alesia n=3
  // EP06 카레 (기원전 53): 재연 그림(thumb_bg) 컬러 — 사막 한가운데 붉은 방패의 로마군 네모 대형을 둘러싸고 도는 파르티아 기마 궁수, 화살 비, 화살을 실은 낙타
  // v5 'TV 우선' — 글자는 위쪽 46% 안, 주인공(네모 대형 + 둘레의 기병)은 가운데~아래. 숫자는 research.md (로마군 약 4만 [1][2] · 파르티아 기병 1만 [1][4])
  "ep06-carrhae": {
    bg: "ep/ep06-carrhae/ai/thumb_bg.jpg",
    bgPos: "50% 60%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러 · 밝은 낮 (2026-11-28 표준)
    tv: true,
    tag: "카레 | 기원전 53",
    tagStyle: "red",
    line1: "[4만] 대군이 [1만]에게",
    line2: "칼 한 번 {못 휘두른} 이유",
    label: { text: "로마군 네모 대형", x: 960, y: 650, style: "yellow" },
    why: { q: "네 배나 많은 군대가 왜 싸워 보지도 못했나?", e: "의아함 · 답답함" },
    alts: [
      { tag: "끝나지 않은 화살", tagStyle: "black", line1: "화살이 안 끝났다", line2: "{군단이 녹았다}", box2: true }, // 단정 반전형
      { bg: "ep/ep06-carrhae/ai/thumb_bg2.jpg", tag: "화살을 실은 낙타", tagStyle: "cream", line1: "로마군이 [몰랐던]", line2: "낙타의 비밀", label: undefined }, // 미스터리형 · 뒤로 쏘는 기마 궁수와 낙타
      { bg: "ep/ep06-carrhae/ai/thumb_bg3.jpg", tag: "기원전 53 | 메소포타미아", tagStyle: "yellow", line1: "[로마 최고 부자]의 군단", line2: "기병 1만에 {무너지다}", label: undefined }, // 숫자 대비형 · 위에서 본 포위 고리
    ],
  }, // ALTS:ep06-carrhae n=3
  // EP07 적벽 (208): 재연 그림(thumb_bg) 컬러 — 밝은 낮 장강 위에서 서로 묶인 조조의 함대에 돛을 단 불배 열 척이 바람을 타고 달려드는 장면
  // v5 'TV 우선' — 글자는 위쪽 46% 안, 주인공(묶인 함대 + 불배)은 가운데~아래. 숫자는 research.md (조조 주장 80만 [1] · 연합 약 5만 [1] · 화공선 10척 [2])
  "ep07-redcliffs": {
    bg: "ep/ep07-redcliffs/ai/thumb_bg.jpg",
    bgPos: "50% 62%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러 · 밝은 낮 (2026-11-28 표준)
    tv: true,
    tag: "적벽 | 208",
    tagStyle: "red",
    line1: "[80만] 대군이 {배 10척}에",
    line2: "하룻밤 새 무너진 이유", // 2026-12-02 사용자: "배 10척에 / 하룻밤에" 조사 '에'가 연달아 어색 → // 2026-12-01 사용자: 맞서는 두 숫자가 같은 색이면 안 좋아 보임 → 조조 쪽 빨강 · 연합 쪽 노랑, 2줄째는 흰색
    label: { text: "묶여 있던 조조의 함대", x: 960, y: 690, style: "yellow" },
    why: { q: "열여섯 배 대군이 왜 배 열 척에 무너졌나?", e: "의아함 · 통쾌함" },
    alts: [
      { tag: "바람이 바뀌었다", tagStyle: "black", line1: "항복하러 온 배가", line2: "{불배였다}", box2: true }, // 단정 반전형
      { bg: "ep/ep07-redcliffs/ai/thumb_bg2.jpg", tag: "묶인 함대", tagStyle: "cream", line1: "조조가 [배를 묶은]", line2: "진짜 이유", label: undefined }, // 미스터리형 · 불배 정면
      { bg: "ep/ep07-redcliffs/ai/thumb_bg3.jpg", tag: "208 | 장강", tagStyle: "yellow", line1: "{5만}이 [80만]을", line2: "불태운 하룻밤", label: undefined }, // 숫자 대비형 · 위에서 본 장강
    ],
  }, // ALTS:ep07-redcliffs n=3
  // EP08 비수 (383): 재연 그림(thumb_bg) 컬러 — 밝은 낮 위에서 본 좁은 강, 왼쪽 기슭 붉은 깃발의 거대한 대군이 등을 돌려 무너지고 오른쪽의 작은 푸른 군대가 강을 건너 돌격
  // v5 'TV 우선' — 글자는 위쪽 46% 안, 주인공(무너지는 대군 + 건너오는 소수)은 가운데~아래. 숫자는 research.md (『진서』 87만 [1] · 동진 북부병 8만 [1])
  // 2026-12-01 표준: 맞서는 두 숫자는 다른 색 — 강한 쪽(전진 87만) 빨강 · 약한 쪽(동진 8만) 노랑, 2줄째는 흰색
  "ep08-feishui": {
    bg: "ep/ep08-feishui/ai/thumb_bg.jpg",
    bgPos: "50% 62%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러 · 밝은 낮 (2026-11-28 표준)
    tv: true,
    tag: "비수 | 383",
    tagStyle: "red",
    line1: "[87만] 대군이 {8만}에게",
    line2: "싸우기도 전에 무너진 이유",
    label: { text: "등을 돌린 전진 대군", x: 960, y: 700, style: "yellow" },
    why: { q: "열 배 대군이 왜 제대로 싸워 보지도 못하고 무너졌나?", e: "의아함 · 통쾌함" },
    alts: [
      { tag: "한 발 물러섰다", tagStyle: "black", line1: "조금만 물러났을 뿐인데", line2: "{100만이 무너졌다}", box2: true }, // 단정 반전형
      { bg: "ep/ep08-feishui/ai/thumb_bg2.jpg", tag: "진나라 군대가 졌다", tagStyle: "cream", line1: "대열 뒤에서 [외친]", line2: "그 사람의 정체", label: undefined }, // 미스터리형 · 강을 건너는 기병
      { bg: "ep/ep08-feishui/ai/thumb_bg3.jpg", tag: "383 | 회수", tagStyle: "yellow", line1: "[적의 부탁]을 들어준", line2: "황제의 최후", label: undefined }, // 인물 감정형 · 무너지는 대군을 보는 황제
    ],
  }, // ALTS:ep08-feishui n=3
  // EP09 살수 (612): 재연 그림(thumb_bg) 컬러 — 밝은 낮 위에서 본 넓은 강, 붉은 깃발의 거대한 대군이 강 한가운데 반쯤 건넌 채 갇히고 푸른 깃발의 고구려군이 뒤를 들이침
  // v5 'TV 우선' — 글자는 위쪽 46% 안, 주인공(강에 갇힌 대군 + 뒤를 치는 고구려군)은 가운데~아래. 숫자는 research.md (『삼국사기』 30만 5천 · 2,700 [2][3])
  // 2026-12-01 표준: 맞서는 두 숫자는 다른 색 — 강한 쪽(30만 5천) 빨강 · 약한 쪽(2,700명) 노랑, 2줄째는 흰색 · 2026-12-02 두 줄 어감 확인(조사 겹침 없음)
  "ep09-salsu": {
    bg: "ep/ep09-salsu/ai/thumb_bg.jpg",
    bgPos: "50% 62%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러 · 밝은 낮 (2026-11-28 표준)
    tv: true,
    tag: "살수 | 612",
    tagStyle: "red",
    line1: "[30만 5천] 중 {2,700명}만",
    line2: "살아 돌아온 이유",
    label: { text: "강 한가운데 갇힌 수나라 대군", x: 960, y: 700, style: "yellow" },
    why: { q: "30만 대군이 어떻게 100명 중 1명도 못 돌아갔나?", e: "의아함 · 통쾌함" },
    alts: [
      { tag: "일곱 번 이겼다", tagStyle: "black", line1: "일곱 번 다 이기고", line2: "{30만이 사라졌다}", box2: true }, // 단정 반전형
      { bg: "ep/ep09-salsu/ai/thumb_bg3.jpg", tag: "적진에 들어간 장수", tagStyle: "cream", line1: "항복하러 [적진에] 간", line2: "총사령관의 정체", label: undefined }, // 미스터리형 · 언덕 위 장수와 대군
      { bg: "ep/ep09-salsu/ai/thumb_bg2.jpg", tag: "612 | 청천강", tagStyle: "yellow", line1: "강을 [반쯤] 건넜을 때", line2: "무슨 일이 벌어졌나", label: undefined }, // 질문형 · 강으로 내달리는 고구려 기병
    ],
  }, // ALTS:ep09-salsu n=3
  // EP10 야르무크 (636): 재연 그림(thumb_bg) 컬러 — 밝은 낮 위에서 본 황금빛 고원, 붉은 깃발의 동로마 대군이 깊은 협곡 끝에 몰리고 푸른 깃발의 아랍 기병이 뒤로 돌아 들어옴 · 협곡 위 돌다리
  // v5 'TV 우선' — 글자는 위쪽 46% 안, 주인공(협곡 끝에 몰린 대군 + 돌다리)은 가운데~아래. 병력 숫자는 출처끼리 크게 달라(research.md) 썸네일에 쓰지 않음
  // 2026-12-02 두 줄 어감 확인(조사 겹침 없음)
  "ep10-yarmouk": {
    bg: "ep/ep10-yarmouk/ai/thumb_bg.jpg",
    bgPos: "50% 62%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러 · 밝은 낮 (2026-11-28 표준)
    tv: true,
    tag: "야르무크 | 636",
    tagStyle: "red",
    line1: "나흘을 [밀어붙인] 제국이",
    line2: "협곡 끝에 갇힌 이유",
    label: { text: "협곡 끝에 몰린 동로마 대군", x: 960, y: 700, style: "yellow" },
    why: { q: "이기고 있던 제국 군대가 왜 퇴로 없는 협곡 끝에 섰나?", e: "의아함 · 통쾌함" },
    alts: [
      { tag: "퇴로를 끊었다", tagStyle: "black", line1: "다리 하나를 빼앗자", line2: "{제국이 무너졌다}", box2: true }, // 단정 반전형
      { bg: "ep/ep10-yarmouk/ai/thumb_bg2.jpg", tag: "아인 다카르 다리", tagStyle: "cream", line1: "그날 밤 [다리 위]에", line2: "누가 서 있었나", label: undefined }, // 미스터리형 · 협곡 위 돌다리의 기병
      { bg: "ep/ep10-yarmouk/ai/thumb_bg3.jpg", tag: "636 | 시리아", tagStyle: "yellow", line1: "황제가 [작별]을 고한", line2: "엿새간의 싸움", label: undefined }, // 인물 감정형 · 측면을 치는 아랍 기병
    ],
  }, // ALTS:ep10-yarmouk n=3
  "ep11-manzikert": {
    bg: "ep/ep11-manzikert/ai/thumb_bg.jpg",
    bgPos: "50% 62%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러 · 밝은 낮 (2026-11-28 표준)
    tv: true,
    tag: "만지케르트 | 1071",
    tagStyle: "red",
    line1: "하루 종일 [도망치던] 군대가",
    line2: "황제를 {사로잡은} 이유",
    label: { text: "포위된 동로마 황제", x: 960, y: 700, style: "yellow" },
    why: { q: "물러나기만 하던 쪽이 어떻게 황제를 사로잡았나?", e: "의아함" },
    alts: [
      { tag: "800년 만의 일", tagStyle: "black", line1: "로마 황제가 [산 채로]", line2: "{붙잡혔다}", box2: true }, // 단정 반전형 · 숫자
      { bg: "ep/ep11-manzikert/ai/thumb_bg2.jpg", tag: "만지케르트 | 1071", tagStyle: "cream", line1: "평화를 [거절한] 황제", line2: "그날 밤 {포로}가 되다", label: undefined }, // 인물 감정형
      { bg: "ep/ep11-manzikert/ai/thumb_bg.jpg", bgPos: "70% 70%", tag: "등 뒤의 배신", tagStyle: "yellow", line1: "황제의 [등 뒤]를 맡은", line2: "예비대는 어디 있었나", label: undefined }, // 미스터리형
    ],
  }, // ALTS:ep11-manzikert n=3
  "ep12-stirlingbridge": {
    bg: "ep/ep12-stirlingbridge/ai/thumb_bg.jpg",
    bgPos: "50% 62%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러 · 밝은 낮 (2026-11-28 표준)
    tv: true,
    tag: "스털링 다리 | 1297",
    tagStyle: "red",
    line1: "[9천] 대군이 다리 하나에",
    line2: "{무너진} 이유",
    label: { text: "기병 2기 너비의 나무다리", x: 960, y: 700, style: "yellow" },
    why: { q: "두 배 가까운 대군이 왜 좁은 다리 하나에서 무너졌나?", e: "의아함" },
    alts: [
      { tag: "반만 건너게 했다", tagStyle: "black", line1: "절반만 [건너오게] 두고", line2: "{다리 끝을 막았다}", box2: true }, // 단정 반전형
      { bg: "ep/ep12-stirlingbridge/ai/thumb_bg2.jpg", tag: "1297 | 스코틀랜드", tagStyle: "cream", line1: "[몇 시간]을 기다린", line2: "반란군의 {계산}", label: undefined }, // 인물 감정형
      { bg: "ep/ep12-stirlingbridge/ai/thumb_bg3.jpg", tag: "충고를 무시한 대가", tagStyle: "yellow", line1: "[여울]로 가자는 말을", line2: "왜 {무시했나}", label: undefined }, // 미스터리형
    ],
  }, // ALTS:ep12-stirlingbridge n=3
  "ep13-courtrai": {
    bg: "ep/ep13-courtrai/ai/thumb_bg.jpg",
    bgPos: "50% 62%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러 · 밝은 낮 (2026-11-28 표준)
    tv: true,
    tag: "쿠르트레 | 1302",
    tagStyle: "red",
    line1: "[유럽 최강] 기사단이",
    line2: "{베 짜던} 시민에게 진 이유",
    label: { text: "진흙 개울에 멈춘 프랑스 기사", x: 960, y: 700, style: "yellow" },
    why: { q: "유럽 최강 기사단이 왜 직조공·푸줏간 주인들에게 졌나?", e: "의아함" },
    alts: [
      { tag: "황금 박차 전투", tagStyle: "black", line1: "기사를 [진흙에]", line2: "{묻어 버렸다}", box2: true }, // 단정 반전형
      { bg: "ep/ep13-courtrai/ai/thumb_bg2.jpg", tag: "1302 | 플랑드르", tagStyle: "cream", line1: "이기던 [자기 편]을", line2: "밟고 {돌격}한 기사들", label: undefined }, // 인물 감정형
      { bg: "ep/ep13-courtrai/ai/thumb_bg3.jpg", tag: "하루 만에 | 박차 500쌍", tagStyle: "yellow", line1: "교회에 걸린 [박차 500쌍]", line2: "{주인들}은 어디 갔나", label: undefined }, // 미스터리형
    ],
  }, // ALTS:ep13-courtrai n=3
  "ep14-bannockburn": {
    bg: "ep/ep14-bannockburn/ai/thumb_bg.jpg",
    bgPos: "50% 62%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러 · 밝은 낮 (2026-11-28 표준)
    tv: true,
    tag: "배넉번 | 1314",
    tagStyle: "red",
    line1: "[2배 넘는] 대군이",
    line2: "{늪에 갇힌} 이유",
    label: { text: "늪으로 밀려나는 잉글랜드 기사", x: 960, y: 700, style: "yellow" },
    why: { q: "두 배가 넘는 대군이 왜 싸워 보기도 전에 늪에 갇혔나?", e: "의아함" },
    alts: [
      { tag: "배넉번 전투", tagStyle: "black", line1: "무릎 꿇은 적에게", line2: "{무너진} 잉글랜드 왕", box2: true }, // 단정 반전형
      { bg: "ep/ep14-bannockburn/ai/thumb_bg2.jpg", tag: "기병 2,000 대 500", tagStyle: "cream", line1: "[기병 2천]이", line2: "{창병}에게 막힌 이유", label: undefined }, // 숫자 대비형
      { bg: "ep/ep14-bannockburn/ai/thumb_bg3.jpg", tag: "도끼 한 자루", tagStyle: "yellow", line1: "갑옷도 없이 [기사]에게", line2: "{마주 달린} 왕", label: undefined }, // 인물 감정형
    ],
  }, // ALTS:ep14-bannockburn n=3
  "ep15-morgarten": {
    bg: "ep/ep15-morgarten/ai/thumb_bg2.jpg", // 2026-12-14 thumb_bg는 흰 십자 깃발(오늘날 스위스·덴마크 국기처럼 보임)이 가득해 쓰지 않음
    bgPos: "50% 58%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러 · 밝은 낮 (2026-11-28 표준)
    tv: true,
    tag: "모르가르텐 | 1315",
    tagStyle: "red",
    line1: "[호수와 비탈] 사이에",
    line2: "{갇혀 버린} 기사단",
    label: { text: "호숫가 좁은 길에 갇힌 합스부르크 기사단", x: 960, y: 700, style: "yellow" },
    why: { q: "유럽 명문가의 기사단이 어떻게 산골 농민에게 호숫가에 갇혔나?", e: "의아함" },
    alts: [
      { bg: "ep/ep15-morgarten/ai/thumb_bg3.jpg", tag: "모르가르텐 전투", tagStyle: "black", line1: "들어갈 길만 묻고", line2: "{나올 길}은 몰랐다", box2: true, label: undefined }, // 단정 반전형
      { bg: "ep/ep15-morgarten/ai/thumb_bg2.jpg", bgPos: "50% 30%", tag: "기사단 대 농민 1,500", tagStyle: "cream", line1: "[합스부르크] 기사단이", line2: "{농민}에게 갇힌 이유", label: undefined }, // 숫자·대비형
      { bg: "ep/ep15-morgarten/ai/thumb_bg3.jpg", tag: "어릿광대의 경고", tagStyle: "yellow", line1: "출발 전 [어릿광대]가", line2: "{던진 한마디}", label: undefined }, // 미스터리형
    ],
  }, // ALTS:ep15-morgarten n=3
  "ep16-crecy": {
    bg: "ep/ep16-crecy/ai/thumb_bg.jpg",
    bgPos: "50% 58%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러 · 밝은 낮 (2026-11-28 표준)
    tv: true,
    tag: "크레시 | 1346",
    tagStyle: "red",
    line1: "[기사의 시대]에",
    line2: "{평민 궁수}에게 진 이유",
    label: { text: "언덕 위 장궁병과 비탈을 오르는 프랑스 기사", x: 960, y: 700, style: "yellow" },
    why: { q: "유럽 최강 프랑스 기사들이 왜 평민 궁수들에게 무너졌나?", e: "의아함" },
    alts: [
      { bg: "ep/ep16-crecy/ai/thumb_bg2.jpg", bgPos: "50% 40%", tag: "크레시 전투", tagStyle: "black", line1: "15번 돌격하고도", line2: "{멈추지 못했다}", box2: true, label: undefined }, // 단정 반전형
      { bg: "ep/ep16-crecy/ai/thumb_bg.jpg", bgPos: "50% 30%", tag: "귀족 1,542 대 40", tagStyle: "cream", line1: "[귀족 1,542명] 쓰러질 때", line2: "{잉글랜드는 40명}", label: undefined }, // 숫자 대비형
      { bg: "ep/ep16-crecy/ai/thumb_bg3.jpg", tag: "장님 왕의 돌격", tagStyle: "yellow", line1: "앞을 못 보는 [왕]이", line2: "{말을 묶고} 달렸다", label: undefined }, // 인물 감정형
    ],
  }, // ALTS:ep16-crecy n=3
  "ep17-agincourt": {
    bg: "ep/ep17-agincourt/ai/thumb_bg.jpg",
    bgPos: "50% 58%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)", // 컬러 · 밝은 낮 (2026-11-28 표준)
    tv: true,
    tag: "아쟁쿠르 | 1415",
    tagStyle: "red",
    line1: "{굶주린 군대}가",
    line2: "[기사단]을 이긴 이유",
    label: { text: "두 숲 사이 진흙밭에 갇힌 프랑스 귀족들", x: 960, y: 700, style: "yellow" },
    why: { q: "굶고 병든 군대가 어떻게 강철 갑옷의 기사단을 이겼나?", e: "의아함" },
    alts: [
      { bg: "ep/ep17-agincourt/ai/thumb_bg2.jpg", bgPos: "50% 40%", tag: "아쟁쿠르 전투", tagStyle: "black", line1: "강철 갑옷을 막은 건", line2: "{진흙과 말뚝}", box2: true, label: undefined }, // 단정 반전형
      { bg: "ep/ep17-agincourt/ai/thumb_bg.jpg", bgPos: "50% 30%", tag: "3시간의 진흙밭", tagStyle: "cream", line1: "[6천 명]이 쓰러질 때", line2: "{확인된 건 112명}", label: undefined }, // 숫자 대비형
      { bg: "ep/ep17-agincourt/ai/thumb_bg3.jpg", bgPos: "50% 30%", bgFilter: "saturate(1.15) contrast(1.04) brightness(1.32)", tag: "헨리 5세의 명령", tagStyle: "yellow", line1: "이긴 줄 안 순간", line2: "[왕이 내린] {명령}", label: undefined }, // 미스터리·인물 감정형
    ],
  }, // ALTS:ep17-agincourt n=3
  // EP18 베오그라드 포위전 (2026-12-17) — v5 'TV 우선' · 컬러 · 밝은 낮
  "ep18-belgrade": {
    bg: "ep/ep18-belgrade/ai/thumb_bg.jpg",
    bgPos: "50% 62%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.04)",
    tv: true,
    tag: "베오그라드 | 1456",
    tagStyle: "red",
    line1: "[대포 300문]으로도",
    line2: "{못 넘은 성}의 비밀",
    why: { q: "대포 300문을 끌고 온 술탄은 왜 성 하나를 못 넘었나?", e: "의아함" },
    alts: [
      { bg: "ep/ep18-belgrade/ai/thumb_bg3.jpg", bgPos: "50% 55%", tag: "명령 없는 돌격", tagStyle: "cream", line1: "[정복자]를 쫓아낸 건", line2: "{몽둥이 든 농민들}", box2: true }, // 단정 반전형
      { bg: "ep/ep18-belgrade/ai/thumb_bg2.jpg", bgPos: "50% 60%", tag: "메흐메트 2세", tagStyle: "yellow", line1: "[콘스탄티노플]은 뚫었는데", line2: "{이 성}은 왜 못 넘었나" }, // 질문형
      { bg: "ep/ep18-belgrade/ai/thumb_bg.jpg", bgPos: "50% 62%", tag: "1456년 여름", tagStyle: "cream", line1: "왕은 [달아났고]", line2: "농민이 {성을 지켰다}" }, // 인물·감정형
    ],
  }, // ALTS:ep18-belgrade n=3
  // EP19 오케하자마 전투 (2026-12-18) — v5 'TV 우선' · 컬러 · 밝게
  "ep19-okehazama": {
    bg: "ep/ep19-okehazama/ai/thumb_bg.jpg",
    bgPos: "50% 62%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.08)",
    tv: true,
    tag: "오케하자마 | 1560",
    tagStyle: "red",
    line1: "[2만 5천] 대군을",
    line2: "{2천 명}이 무너뜨린 날",
    why: { q: "2천 명이 어떻게 열 배가 넘는 대군의 대장을 쓰러뜨렸나?", e: "의아함 · 통쾌함" },
    alts: [
      { bg: "ep/ep19-okehazama/ai/thumb_bg3.jpg", bgPos: "50% 60%", tag: "폭우 속의 돌격", tagStyle: "black", line1: "성을 버리고", line2: "{폭풍 속으로} 달렸다", box2: true }, // 단정 반전형
      { bg: "ep/ep19-okehazama/ai/thumb_bg2.jpg", bgPos: "50% 58%", tag: "오다 노부나가", tagStyle: "yellow", line1: "[열 배]의 적 앞에서", line2: "왜 {성을 나섰나}" }, // 질문형
      { bg: "ep/ep19-okehazama/ai/thumb_bg.jpg", bgPos: "50% 62%", tag: "교과서의 기습", tagStyle: "cream", line1: "뒤로 돌아간 기습은", line2: "{없었다}?" }, // 미스터리형
    ],
  }, // ALTS:ep19-okehazama n=3
  // EP20 명량해전 (2026-12-19) — v5 'TV 우선' · 컬러 · 밝게 · 맞서는 숫자 빨강(133척)/노랑(13척)
  "ep20-myeongnyang": {
    bg: "ep/ep20-myeongnyang/ai/thumb_bg3.jpg",
    bgPos: "50% 62%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.08)",
    tv: true,
    tag: "울돌목 | 1597",
    tagStyle: "red",
    line1: "[133척]이 몰려온 바다",
    line2: "{13척}이 버텨 낸 이유",
    why: { q: "배 13척이 어떻게 10배가 넘는 함대를 막았나?", e: "의아함 · 통쾌함" },
    alts: [
      { bg: "ep/ep20-myeongnyang/ai/thumb_bg2.jpg", bgPos: "50% 58%", tag: "명량의 대장선", tagStyle: "black", line1: "모두 물러난 바다", line2: "{홀로 남은} 한 척", box2: true }, // 단정 반전형
      { bg: "ep/ep20-myeongnyang/ai/thumb_bg2.jpg", bgPos: "50% 72%", tag: "이순신", tagStyle: "yellow", line1: "왜 하필 가장 [좁고 거친]", line2: "바다를 {골랐을까}" }, // 질문형
      { bg: "ep/ep20-myeongnyang/ai/thumb_bg3.jpg", bgPos: "50% 45%", tag: "명량의 전설", tagStyle: "cream", line1: "울돌목의 쇠사슬은", line2: "{없었다}?" }, // 미스터리형
      // 2026-12-21 사용자 요청: 3번(질문형) 문구 + 조선 수군 장수 재연 그림 4장 (A5~A8)
      { bg: "ep/ep20-myeongnyang/ai/thumb_yi1.jpg", bgPos: "50% 60%", tag: "이순신", tagStyle: "yellow", line1: "왜 하필 가장 [좁고 거친]", line2: "바다를 {골랐을까}" },
      { bg: "ep/ep20-myeongnyang/ai/thumb_yi2.jpg", bgPos: "50% 0%", tag: "명량 | 1597", tagStyle: "red", line1: "왜 하필 가장 [좁고 거친]", line2: "바다를 {골랐을까}" },
      { bg: "ep/ep20-myeongnyang/ai/thumb_yi3.jpg", bgPos: "50% 60%", bgFilter: "brightness(1.25) saturate(1.12) contrast(1.05)", tag: "이순신의 선택", tagStyle: "black", line1: "왜 하필 가장 [좁고 거친]", line2: "바다를 {골랐을까}" },
      { bg: "ep/ep20-myeongnyang/ai/thumb_yi4.jpg", bgPos: "50% 0%", tag: "13척의 장수", tagStyle: "cream", size: 150, line1: "왜 하필 가장 [좁고 거친]", line2: "바다를 {골랐을까}" },
    ],
  }, // ALTS:ep20-myeongnyang n=7
  // EP21 빈 전투 (2026-12-21) — v5 'TV 우선' · 컬러 · 밝게 · 맞서는 말 빨강(10만 대군)/노랑(날개)
  "ep21-vienna": {
    bg: "ep/ep21-vienna/ai/thumb_bg.jpg",
    bgPos: "50% 62%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.08)",
    tv: true,
    tag: "빈 | 1683",
    tagStyle: "red",
    line1: "[10만] 대군의 등 뒤로",
    line2: "{날개}가 내려왔다",
    why: { q: "포위된 빈을 구한 건 왜 성벽이 아니라 등 뒤의 기병이었나?", e: "통쾌함 · 놀람" },
    alts: [
      { bg: "ep/ep21-vienna/ai/thumb_bg3.jpg", bgPos: "50% 55%", tag: "칼렌베르크의 저녁", tagStyle: "black", line1: "황제가 버린 도시", line2: "{언덕}이 구했다", box2: true }, // 단정 반전형
      { bg: "ep/ep21-vienna/ai/thumb_bg.jpg", bgPos: "50% 82%", bgFilter: "saturate(1.12) contrast(1.06) brightness(1.08)", tag: "빈 전투", tagStyle: "yellow", line1: "왜 [성벽]이 아니라", line2: "{언덕}이 빈을 구했나" }, // 질문형
      { bg: "ep/ep21-vienna/ai/thumb_bg2.jpg", bgPos: "50% 55%", bgFilter: "saturate(1.2) contrast(1.08) brightness(1.3)", tag: "날개 기병의 전설", tagStyle: "cream", line1: "그 날개는 정말", line2: "{울었을까}?" }, // 미스터리형
    ],
  }, // ALTS:ep21-vienna n=3
  "ep22-narva": {
    bg: "ep/ep22-narva/ai/thumb_bg3.jpg",
    bgPos: "50% 70%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.06)",
    tv: true,
    tag: "나르바 | 1700",
    tagStyle: "red",
    line1: "[3만 5천] 대군 앞에",
    line2: "{18살} 왕이 섰다",
    why: { q: "18살 왕은 세 배의 적을 어떻게 상대했나?", e: "놀람 · 긴장" },
    alts: [
      { bg: "ep/ep22-narva/ai/bayonet_charge.jpg", bgPos: "50% 60%", bgFilter: "saturate(1.55) contrast(1.12) brightness(1.18)", tag: "18살 왕의 선택", tagStyle: "black", line1: "눈보라를 등지고", line2: "돌격했다", box2: true }, // 단정 반전형
      { bg: "ep/ep22-narva/ai/shapes_in_snow.jpg", bgPos: "50% 100%", bgFilter: "saturate(1.7) contrast(1.12) brightness(1.1)", tag: "나르바 전투", tagStyle: "yellow", line1: "왜 [눈]이", line2: "{그치기 전에} 쳤을까" }, // 질문형
      { bg: "ep/ep22-narva/ai/thumb_bg2.jpg", bgPos: "50% 60%", bgFilter: "saturate(1.12) contrast(1.06) brightness(1.06)", tag: "나르바의 함정", tagStyle: "cream", line1: "[7km] 방어선이", line2: "{30분} 만에 뚫렸다" }, // 숫자·미스터리형
    ],
  }, // ALTS:ep22-narva n=3
  "ep23-leuthen": {
    bg: "ep/ep23-leuthen/ai/thumb_bg.jpg",
    bgPos: "50% 70%",
    bgFilter: "saturate(1.12) contrast(1.06) brightness(1.06)",
    tv: true,
    tag: "로이텐 | 1757",
    tagStyle: "red",
    line1: "[3만 대군]이",
    line2: "들판에서 사라졌다",
    why: { q: "적이 보는 앞에서 3만 명이 어디로 사라졌나?", e: "의문 · 놀람" },
    alts: [
      { bg: "ep/ep23-leuthen/ai/thumb_bg3_flip.jpg", bgPos: "50% 35%", tag: "우리 친구들이 떠나는군", tagStyle: "black", line1: "적이 도망쳤다고", line2: "믿은 순간", box2: true }, // 단정 반전형
      { bg: "ep/ep23-leuthen/ai/thumb_bg_ridge.jpg", bgPos: "50% 50%", bgFilter: "saturate(1.3) contrast(1.05) brightness(1.12)", tag: "로이텐 전투", tagStyle: "yellow", line1: "그 [많은 군대]는", line2: "{어디로} 갔을까" }, // 질문형
      { bg: "ep/ep23-leuthen/ai/thumb_bg2_left.jpg", bgPos: "50% 50%", align: "right", tag: "프리드리히의 덫", tagStyle: "cream", line1: "[두 배]의 적을", line2: "{언덕}으로 속였다" }, // 숫자 대비형
    ],
  }, // ALTS:ep23-leuthen n=3
  "ep24-trenton": {
    bg: "ep/ep24-trenton/ai/thumb_leutze.jpg",
    bgPos: "50% 50%",
    bgFilter: "saturate(1.35) contrast(1.08) brightness(1.18)",
    tv: true,
    tag: "트렌턴 | 1776.12",
    tagStyle: "red",
    line1: "[엿새 뒤] 사라질 군대",
    line2: "{얼음 강}을 건넜다",
    why: { q: "곧 사라질 군대가 왜 얼음 강을 건넜나?", e: "의문 · 절박함" },
    alts: [
      { bg: "ep/ep24-trenton/ai/thumb_note.jpg", bgPos: "50% 0%", bgFilter: "saturate(1.15) contrast(1.05) brightness(1.3)", tag: "크리스마스 밤의 경고", tagStyle: "black", line1: "주머니 속 쪽지를", line2: "읽지 않았다", box2: true }, // 단정 반전형
      { bg: "ep/ep24-trenton/ai/thumb_general.jpg", bgPos: "50% 0%", bgFilter: "saturate(1.15) contrast(1.05) brightness(1.3)", tag: "워싱턴의 도박", tagStyle: "yellow", line1: "왜 [최악의 밤]에", line2: "{강을} 건넜을까" }, // 질문형
      { bg: "ep/ep24-trenton/photos/s141_photo_0.jpg", bgPos: "50% 0%", bgFilter: "saturate(1.35) contrast(1.02) brightness(1.2)", tag: "트렌턴 전투", tagStyle: "cream", line1: "단 [45분] 만에", line2: "{900명}이 붙잡혔다" }, // 숫자 대비형
    ],
  }, // ALTS:ep24-trenton n=3
  "ep25-austerlitz": {
    bg: "ep/ep25-austerlitz/ai/thumb_sky.jpg",
    bgPos: "50% 100%",
    bgFilter: "saturate(1.2) contrast(1.05) brightness(1.1)",
    tv: true,
    tag: "나폴레옹 | 1805.12",
    tagStyle: "red",
    line1: "[가장 중요한] 언덕을",
    line2: "왜 {버렸을까}",
    why: { q: "황제는 왜 가장 중요한 언덕을 버렸나?", e: "의문" },
    alts: [
      { bg: "ep/ep25-austerlitz/photos/s163_photo_0.jpg", bgPos: "50% 62%", bgFilter: "saturate(1.3) contrast(1.05) brightness(1.55)", tag: "겁먹은 척한 황제", tagStyle: "black", line1: "언덕을 내주고", line2: "전쟁을 이겼다", box2: true }, // 단정 반전형
      { bg: "ep/ep25-austerlitz/ai/thumb_bg2.jpg", bgPos: "50% 70%", bgFilter: "saturate(1.2) contrast(1.05) brightness(1.1)", tag: "안개 속의 덫", tagStyle: "cream", line1: "[15분]만 더 기다려라", line2: "{1만 6천 명}이 숨었다" }, // 숫자 대비형
      { bg: "ep/ep25-austerlitz/ai/thumb_bg3.jpg", bgPos: "50% 70%", bgFilter: "saturate(1.2) contrast(1.05) brightness(1.1)", tag: "얼음 호수의 전설", tagStyle: "yellow", line1: "[2만 명]이 빠졌다?", line2: "{물을 빼} 보니" }, // 미스터리형
    ],
  }, // ALTS:ep25-austerlitz n=3
  "ep26-chancellorsville": {
    bg: "ep/ep26-chancellorsville/ai/thumb_deer.jpg",
    bgPos: "50% 100%",
    bgFilter: "saturate(1.15) contrast(1.05) brightness(1.08)",
    tv: true,
    tag: "남북전쟁 | 1863.5",
    tagStyle: "red",
    line1: "[사슴 떼]가 먼저",
    line2: "{숲을} 뛰쳐나왔다",
    why: { q: "사슴은 무엇을 피해 숲에서 뛰쳐나왔나?", e: "의문 · 소름" },
    alts: [
      { bg: "ep/ep26-chancellorsville/ai/thumb_lee.jpg", bgPos: "50% 100%", bgFilter: "saturate(1.15) contrast(1.05) brightness(1.08)", tag: "리 장군의 도박", tagStyle: "black", line1: "두 배의 적 앞에서", line2: "군대를 쪼갰다", box2: true }, // 단정 반전형
      { bg: "ep/ep26-chancellorsville/ai/thumb_bg3.jpg", bgPos: "50% 100%", bgFilter: "saturate(1.15) contrast(1.05) brightness(1.08)", tag: "챈슬러즈빌 전투", tagStyle: "cream", line1: "[13만] 대군은 왜", line2: "{6만}에게 졌을까" }, // 숫자 대비형
      { bg: "ep/ep26-chancellorsville/ai/thumb_jackson.jpg", bgPos: "50% 100%", bgFilter: "saturate(1.15) contrast(1.05) brightness(1.08)", tag: "이긴 날 밤의 비극", tagStyle: "yellow", line1: "이긴 [장군]을 쏜 것은", line2: "{아군}이었다" }, // 인물 감정형
    ],
  }, // ALTS:ep26-chancellorsville n=3
};

const V2_EN_FONT = "'Montserrat', 'Anton', sans-serif"; // 영문판 글꼴 (참고용)
const V3 = { side: 56, bottom: 30, max2: 210, max1: 200, min: 110, ratio1: 0.94, gap: 0.02, red: "#FF2B2B", yellow: "#FFD83A" };
const V3TopLine: React.FC<{ text: string; size: number; font: string }> = ({ text, size, font }) => {
  // “…” 구간(따옴표 포함)은 노랑, 나머지는 흰색
  const parts = text.split(/(“[^”]*”|"[^"]*")/).filter(Boolean);
  return (
    <div style={{ position: "absolute", top: 26, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
      <div style={{ background: "rgba(0,0,0,.9)", borderRadius: 16, padding: `${Math.round(size * 0.2)}px ${Math.round(size * 0.55)}px ${Math.round(size * 0.26)}px`, fontFamily: font, fontWeight: 900, fontSize: size, lineHeight: 1.1, letterSpacing: "-0.02em", whiteSpace: "nowrap", color: "#fff", boxShadow: "0 6px 20px rgba(0,0,0,.5)" }}>
        {parts.map((p, i) => <span key={i} style={{ color: /^[“"]/.test(p) ? V3.yellow : "#fff" }}>{p}</span>)}
      </div>
    </div>
  );
};
const V3Note: React.FC<{ n: ThumbNote; font: string; w: number }> = ({ n, font, w }) => {
  const size = n.size ?? 48;
  const bw = w * size + size * 0.9;
  const bh = size * 1.5;
  // 라벨 가장자리(가리킬 곳 쪽)에서 출발하는 휘어진 화살표
  const [tx, ty] = n.to;
  const sx = Math.max(n.x - bw / 2 + 20, Math.min(n.x + bw / 2 - 20, tx));
  const sy = ty > n.y ? n.y + bh / 2 + 8 : n.y - bh / 2 - 8;
  const dx = tx - sx, dy = ty - sy;
  const cx = sx + dx * 0.15 + (dy > 0 ? -1 : 1) * Math.abs(dy) * 0.5 * Math.sign(dx || 1);
  const cy = sy + dy * 0.85;
  const ang = Math.atan2(ty - cy, tx - cx);
  const L = 30;
  const head = `M ${tx} ${ty} L ${tx - L * Math.cos(ang - 0.5)} ${ty - L * Math.sin(ang - 0.5)} M ${tx} ${ty} L ${tx - L * Math.cos(ang + 0.5)} ${ty - L * Math.sin(ang + 0.5)}`;
  const path = `M ${sx} ${sy} Q ${cx} ${cy} ${tx} ${ty}`;
  return (
    <>
      <svg width={CW} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[["#000", 13, 0.55], ["#fff", 7, 1]].map(([c, sw, op], i) => (
          <g key={i} fill="none" stroke={c as string} strokeWidth={sw as number} strokeLinecap="round" strokeLinejoin="round" opacity={op as number}>
            <path d={path} />
            <path d={head} />
          </g>
        ))}
      </svg>
      <div style={{ position: "absolute", left: n.x - bw / 2, top: n.y - bh / 2, width: bw, height: bh, background: "#fff", borderRadius: 14, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: font, fontWeight: 900, fontSize: size, color: "#111", letterSpacing: "-0.02em", whiteSpace: "nowrap", boxShadow: "0 6px 18px rgba(0,0,0,.55)" }}>{n.text}</div>
    </>
  );
};
/** 2026-11-24: 흑백 배경 사진의 DDColor 컬러 복원본(pipeline/colorize.py → ep/<ep>/thumbcolor/…)이 있으면 그것을 씀 (gray: true면 원본) */
const v2Bg = (d: ThumbV2Props): string => {
  if (d.gray === true) return d.bg;
  const parts = d.bg.split("/");
  const cp = [...parts.slice(0, 2), "thumbcolor", parts.slice(2).join("_").replace(/\.[^.]+$/, "") + ".jpg"].join("/");
  try {
    return getStaticFiles().some((f) => f.name === cp) ? cp : d.bg;
  } catch {
    return d.bg;
  }
};
export const ParohoV2Thumb: React.FC<{ d: ThumbV2Props; en?: boolean }> = ({ d, en }) => {
  // v4 '조회수 레퍼런스' 공식: tag가 있으면 새 디자인 (d는 컴포지션마다 고정이라 훅 순서 문제 없음)
  if (d.tag) return <HitThumb d={{ bg: v2Bg(d), bgPos: d.bgPos, filter: d.bgFilter || (d.gray === true ? "grayscale(1) contrast(1.18) brightness(0.96)" : "contrast(1.12) saturate(1.05)"), line1: d.line1, line2: d.line2, tag: d.tag, tagStyle: d.tagStyle, box2: d.box2, align: d.align, size: d.size, bubble: d.bubble, note: d.note, en, tv: d.tv, focus: d.focus, cut: d.cut, label: d.label }} />;
  const font = en ? V2_EN_FONT : P5.font;
  const measure = useP5Measure([d.line1, d.line2, d.top || "", d.note?.text || "", d.alt?.line1 || ""], en ? { load: "Montserrat", font: V2_EN_FONT } : undefined);
  const W = CW - V3.side * 2;
  const fit = (t: string, cap: number) => (measure ? Math.max(V3.min, Math.min(cap, Math.floor(W / Math.max(0.5, measure(t))))) : 180);
  const s2 = fit(d.line2, V3.max2);
  const s1 = Math.min(fit(d.line1, V3.max1), Math.round(s2 * V3.ratio1));
  const topSize = d.top && measure ? Math.max(44, Math.min(66, Math.floor(1640 / measure(d.top)))) : 60;
  const c2 = d.color2 || V3.red;
  const gap = Math.round(s2 * V3.gap);
  // 글자 묶음 높이 → 블랙 바닥판(Line 1 중간부터 솔리드), 그 위로 사진이 녹아듦
  const lh = 1.12;
  const blockH = s1 * lh + gap + s2 * lh;
  const textTop = 1080 - V3.bottom - blockH;
  const solidTop = textTop + s1 * 0.5;
  const fadeTop = textTop - 260;
  const filter = d.bgFilter || (d.gray === true ? "grayscale(1) contrast(1.18) brightness(0.96)" : "contrast(1.12) saturate(1.05)"); // map-of-war 기본 컬러 (2026-11-19)
  const line = (t: string, size: number, color: string, stroke: boolean): React.ReactNode => (
    <div
      style={{
        fontFamily: font, fontWeight: 900, fontSize: size, lineHeight: lh, letterSpacing: "-0.02em", color, whiteSpace: "nowrap",
        ...(stroke ? { WebkitTextStroke: `${Math.round(size * 0.05)}px #000`, paintOrder: "stroke fill" } : {}),
        textShadow: `0 ${Math.round(size * 0.04)}px ${Math.round(size * 0.08)}px rgba(0,0,0,.95)`,
      }}
    >
      {t}
    </div>
  );
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <style>{`@font-face{font-family:'Pretendard';font-weight:900;font-style:normal;src:url(${staticFile("fonts/Pretendard-Black.woff2")}) format('woff2');}`}</style>
      <Img src={staticFile(v2Bg(d))} style={{ position: "absolute", left: 0, top: 0, width: "100%", height: solidTop + 40, objectFit: "cover", objectPosition: d.bgPos || "50% 40%", filter }} />
      {/* 가장자리 비네트 (상단 박스 가독성) */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.45) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(0,0,0,.35) 0px, rgba(0,0,0,0) 170px)" }} />
      {/* 하단 솔리드 블랙 바닥판 + 위쪽 페이드 */}
      <div style={{ position: "absolute", left: 0, right: 0, top: fadeTop, height: solidTop - fadeTop, background: "linear-gradient(to bottom, rgba(0,0,0,0) 0%, rgba(0,0,0,.55) 45%, rgba(0,0,0,.92) 85%, #000 100%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: solidTop, bottom: 0, background: "#000" }} />
      <svg width={CW} height={1080} style={{ position: "absolute", inset: 0 }}>
        {(d.targets || []).map((t, i) => <P5Target key={i} t={t} />)}
        {(d.arrows || []).map((a, i) => <P5Arrow key={i} a={a} />)}
      </svg>
      {d.note && <V3Note n={d.note} font={font} w={measure ? measure(d.note.text) : d.note.text.length * 0.9} />}
      {d.top && <V3TopLine text={d.top} size={topSize} font={font} />}
      {d.badge && !d.top && (
        <div style={{ position: "absolute", left: 50, top: 44, padding: "10px 26px 12px", background: "#C9242C", border: "5px solid #fff", fontFamily: font, fontWeight: 900, fontSize: 54, color: "#fff", boxShadow: "0 8px 24px rgba(0,0,0,.6)" }}>{d.badge}</div>
      )}
      <div style={{ position: "absolute", left: V3.side, top: textTop, display: "flex", flexDirection: "column", gap }}>
        {line(d.line1, s1, "#FFFFFF", true)}
        {line(d.line2, s2, c2, false)}
      </div>
    </AbsoluteFill>
  );
};

export const Thumbnail: React.FC<{ ep: string; variant: string; lang?: string }> = ({ ep, variant, lang }) => {
  setLang(lang);
  const refKey = ep.replace(/_en$/, "");
  const refD = (lang === "en" ? REF_EN : REF)[refKey];
  // ★★★★ 썸네일 표준 v2 (2026-11-18~, 고정 인물 폐기·Full-Bleed·대형 2줄): PAROHO_V2 표에 있는 에피소드
  //    map-of-war는 영문 전용 → 언어 제한 없이 적용, en이면 Montserrat Black
  if (variant === "A" && PAROHO_V2[refKey]) return <ParohoV2Thumb d={PAROHO_V2[refKey]} en={lang === "en"} />;
  // v5: alts 배열 → A2, A3, … (예전 alt 하나짜리는 A2)
  const v2n = /^A(\d+)$/.exec(variant);
  if (v2n && PAROHO_V2[refKey]?.alts?.[Number(v2n[1]) - 2]) return <ParohoV2Thumb d={{ ...PAROHO_V2[refKey], ...PAROHO_V2[refKey].alts![Number(v2n[1]) - 2] } as ThumbV2Props} en={lang === "en"} />;
  if (variant === "A2" && PAROHO_V2[refKey]?.alt) return <ParohoV2Thumb d={{ ...PAROHO_V2[refKey], ...PAROHO_V2[refKey].alt! }} en={lang === "en"} />;
  // ★★★ 썸네일 표준 v5 (파로호 공식, 2026-11-08~): PAROHO_STD 표에 있는 에피소드는 한국어 A안을 이 디자인으로
  if (variant === "A" && lang !== "en" && PAROHO_STD[refKey]) return <ParohoThumb d={PAROHO_STD[refKey]} />;
  // ★★ 썸네일 표준 v4 (스토리텔링 꼴라주 + 3D 몬스터 타이포, 2026-11-02~): COLLAGE 표에 있는 에피소드는 한국어 A안을 이 디자인으로
  if (variant === "A" && lang !== "en" && COLLAGE[refKey]) return <CollageThumb d={COLLAGE[refKey]} />;
  if (variant === "A2" && lang !== "en" && COLLAGE[refKey]?.alt) return <CollageThumb d={{ ...COLLAGE[refKey], ...COLLAGE[refKey].alt }} />;
  // ★ 썸네일 표준 v3 ('선 넘는 지도' 스타일, 2026-11-02~): FRONT 표에 있는 에피소드는 한국어 A안을 이 디자인으로
  if (variant === "A" && lang !== "en" && FRONT[refKey]) return <FrontThumb d={FRONT[refKey]} />;
  // 공통 썸네일 표준(MAPT, 1920×1080)이 있는 에피소드는 A안을 이 표준으로
  if (variant === "A" && MAPT[refKey]) return <MapThumb a={refKey} d={MAPT[refKey]} en={lang === "en"} />;
  // EP16: 카피 시안 2·3 (같은 배경·인물, 한국어 문구만 교체)
  if ((variant === "A2" || variant === "A3") && MAPT[refKey]?.alts) {
    const d = MAPT[refKey];
    const alt = d.alts![variant === "A2" ? 0 : 1];
    if (alt) return <MapThumb a={refKey} d={{ ...d, ko: alt }} en={false} />;
  }
  if (variant === "A" && refD?.split) return <SplitThumb a={refKey} d={refD} en={lang === "en"} />;
  if (variant === "A" && (lang === "en" ? REF_EN : REF)[refKey]) return <RefThumb ep={ep} en={lang === "en"} />;
  if (ep.startsWith("jipyeong")) {
    const a = ep.replace(/_en$/, "");
    const en = lang === "en";
    return variant === "A" ? (
      <CtrThumb img={`ep/${a}/ai/thumb_a.jpg`} lines={en ? ["NO WAY", "OUT"] : ["퇴로는", "없었다"]} pos="35% 35%" en={en} right />
    ) : (
      <CtrThumb img={`ep/${a}/ai/thumb_b.jpg`} lines={en ? ["SURROUNDED", "ON ALL SIDES"] : ["사방이", "적이었다"]} en={en} />
    );
  }
  if (ep.startsWith("baengma")) return variant === "A" ? <BaengmaA ep={ep} en={lang === "en"} /> : <BaengmaB ep={ep} en={lang === "en"} />;
  if (ep.startsWith("dabudong")) return variant === "A" ? <DabuA ep={ep} en={lang === "en"} /> : <DabuB ep={ep} en={lang === "en"} />;
  if (lang === "en") return variant === "A" ? <ThumbA_EN ep={ep} /> : <ThumbB_EN ep={ep} />;
  return variant === "A" ? <ThumbA ep={ep} /> : <ThumbB ep={ep} />;
};
