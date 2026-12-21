# EP20 (한국어 《격전의 세계사》) 명량해전 (1597) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식 + DocuKit + 승현 eleven_v3 · 롱폼·후킹·말투 표준 · 자막 영구 규칙(sub_max 18 · sub_ideal 14)
# 막 번호: Act 1 = 콜드 오프닝, Act 2~7 = 본편
# 전장: 진도와 해남(화원반도) 사이 울돌목(명량수도) — 물길은 uldol_zoom_sea 지형 래스터를 보고 그림, 양군 배 위치·진형은 모식
# 색: 조선 수군 파랑 · 일본 수군 빨강

SUBS_EP = [
    ("천오백구십칠년 음력 구월 십육일", "1597년 음력 9월 16일"), ("천오백구십칠년", "1597년"),
    ("백삼십삼 대 열셋", "133 대 13"), ("몇 척 대 열셋", "몇 척 대 13"), ("백삼십삼 척", "133척"), ("백삼십삼", "133"),
    ("열 척에 두 척", "10척에 2척"), ("이백여 척", "200여 척"), ("쉰다섯 척", "55척"), ("백여 척", "100여 척"), ("서른한 척", "31척"),
    ("열세 척", "13척"), ("열두 척", "12척"), ("세 척", "3척"), ("두 척", "2척"),
    ("사월 초하루", "4월 1일"), ("칠월 십육일", "7월 16일"), ("팔월 삼일", "8월 3일"), ("팔월 십팔일", "8월 18일"), ("팔월 말", "8월 말"),
    ("구월 초", "9월 초"), ("구월 칠일", "9월 7일"), ("구월 십사일", "9월 14일"), ("구월 십오일", "9월 15일"), ("구월 십육일", "9월 16일"), ("이월", "2월"),
    ("백이십 명", "120명"), ("삼백 미터", "300m"), ("구십 센티미터", "90cm"), ("오 년 전", "5년 전"), ("이백 년", "200년"), ("십팔세기", "18세기"),
]
import collections
import json
import math
import re
import pathlib

HERE = pathlib.Path(__file__).parent
EP = HERE.name
raw = (HERE / "script.md").read_text(encoding="utf-8")
ACTS = []
for a in raw.split("\n## ")[1:]:
    body = [l for l in a.split("\n")[1:] if l and not l.startswith((">", "#"))]
    ACTS.append([s for l in body for s in re.split(r"(?<=[.?])\s+", l.strip()) if s])

SUBS = SUBS_EP


def L(say):
    t = say
    for a, b in SUBS:
        t = t.replace(a, b)
    return {"t": t, "say": say} if t != say else say


S = []
CUR = {"act": 0, "i": 0}
NUM = {"n": 0}
PINS = {}


def take(n):
    a = ACTS[CUR["act"]]
    out = a[CUR["i"]:CUR["i"] + n]
    assert len(out) == n, (CUR, n, len(a))
    CUR["i"] += n
    return [L(x) for x in out]


def next_act():
    assert CUR["i"] == len(ACTS[CUR["act"]]), ("남은 문장", CUR, ACTS[CUR["act"]][CUR["i"]:])
    CUR["act"] += 1
    CUR["i"] = 0


def nid():
    return f"s{NUM['n'] + 1:03d}"


def sc(n, visual, **kw):
    i = nid()
    NUM["n"] += 1
    d = {"id": i, "act": CUR["act"] + 1, "lines": take(n), "visual": visual}
    d.update(kw)
    S.append(d)


def m(fr, to=None, items=None, **kw):
    v = {"type": "map", "from": fr, "to": to or fr, "items": items or []}
    v.update(kw)
    if "counters" in v:
        v.setdefault("counterTop", 340)  # 범례(4줄)와 겹치지 않게
    return v


def ai(img, kb="in", lower=None, **kw):
    v = {"type": "ai", "img": img, "kb": kb}
    if lower:
        v["lower"] = lower
    v.update(kw)
    return v


def doc(head, rows, stamp, org, note="요지"):
    return {"type": "document", "org": org, "head": head, "rows": rows, "stamp": stamp, "note": note}


def text(big, style="yellow", sub=None):
    v = {"type": "text", "big": big, "style": style}
    if sub:
        v.update(sub=sub, subAt=0.4)
    return v


def black(a, b=None):
    v = {"type": "black", "text": a}
    if b:
        v.update(accent=b, accentAt=0.5)
    return v


def punch(t, sub=None, color=None):
    v = {"type": "punch", "text": t}
    if sub:
        v["sub"] = sub
    if color:
        v["color"] = color
    return v


def cmp(lt, lb, rt, rb, lc="blue", rc="red"):
    return {"type": "compare", "left": {"title": lt, "big": lb, "icon": "none", "color": lc}, "right": {"title": rt, "big": rb, "icon": "none", "color": rc, "at": 0.6}}


def ranks(profile, vs=None, title=None, labels=None, **kw):
    """정면 전열 대열 (Hook.tsx PhalanxTroops) — profile: 열마다 대열 깊이 · gr = 앞쪽(파랑) · pe = 상대(빨강)"""
    v = {"type": "troops", "side": "gr", "profile": profile}
    if vs:
        v["vs"] = {"side": "pe", "profile": vs}
    if title:
        v["title"] = title
    if labels:
        v["labels"] = labels
    v.update(kw)
    return v


def globe(fr, to, route, pins, on=None, dur=4, **kw):
    v = {"type": "globe", "from": fr, "to": to, "route": route, "pins": pins, "dur": dur}
    if on:
        v["on"] = on
    v.update(kw)
    return v


def cnt(to, unit, label, on=None, at=None, frm=0, fmt=None, dur=1.6):
    d = {"from": frm, "to": to, "unit": unit, "label": label, "dur": dur}
    if fmt:
        d["fmt"] = fmt
    if on:
        d["on"] = on
    else:
        d["at"] = at if at is not None else 0.3
    return d




def pin(key):
    sid = nid()
    PINS[f"{sid}-photo#0"] = PH[key][0]
    return f"{sid}-photo"


def ph(key, pos=None, marks=None, **kw):
    v = {"type": "photo", "kb": "in", "q": pin(key), "tag": f"{PH[key][2][0]} · {PH[key][2][1]}"}
    if pos:
        v["pos"] = pos
    if marks:
        v["marks"] = marks
    v.update(kw)
    return v


def plabel(key):
    return PH[key][1]


def mk(t, x, y, on=None, color="yellow", at=None):
    d = {"text": t, "x": x, "y": y, "color": color}
    if on:
        d["on"] = on
    else:
        d["at"] = at or 0
    return d


DRAMA = "재연 일러스트"

LOCK = lambda p, at=0.3, text=None, on=None: dict({"k": "lock", "p": p, "text": text if text is not None else P[p][2]}, **({"on": on} if on else {"at": at}))
badge = lambda p, t, c="#111", at=0.3, dy=-70, on=None: dict({"k": "badge", "p": p, "text": t, "color": c, "dy": dy}, **({"on": on} if on else {"at": at}))
arr = lambda path, color, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": color, "width": w}, **({"on": on} if on else {"at": at}))
red_a = lambda path, at=0.3, w=1.0, on=None: arr(path, "red", at, w, on)
blue_a = lambda path, at=0.3, w=1.0, on=None: arr(path, "blue", at, w, on)
dash_r = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "red", "dash": True}, **({"on": on} if on else {"at": at}))
dash_b = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "blue", "dash": True}, **({"on": on} if on else {"at": at}))
mark = lambda p, color="red", at=0, text=None, on=None: dict({"k": "marker", "p": p, "color": color}, **({"text": text} if text else {}), **({"on": on} if on else {"at": at}))
unit = lambda p, t, color="red", at=0.1, pulse=False, on=None: dict({"k": "unit", "p": p, "text": t, "color": color}, **({"on": on} if on else {"at": at}), **({"pulse": True} if pulse else {}))
clash = lambda p, at=0.3, size=1.0, on=None: dict({"k": "clash", "p": p, "period": 0.9, "size": size}, **({"on": on} if on else {"at": at}))
line = lambda path, at=0.1, color="#ffd400", on=None: dict({"k": "line", "path": path, "color": color, "glow": True}, **({"on": on} if on else {"at": at}))
zone = lambda path, text=None, at=0, on=None, color="#d8b46a": dict({"k": "zone", "path": path, "color": color}, **({"text": text} if text else {}), **({"on": on} if on else {"at": at}))
ring = lambda p, kmr, text=None, color="#ffd400", at=0.2, on=None: dict({"k": "ring", "p": p, "km": kmr, "color": color}, **({"text": text} if text else {}), **({"on": on} if on else {"at": at}))
swarm = lambda path, color, n=90, dur=2.0, on=None, at=0.3: dict({"k": "swarm", "path": path, "color": color, "n": n, "dur": dur}, **({"on": on} if on else {"at": at}))
SW = lambda at=0: [{"id": "whoosh", "at": at}]
PING = lambda at=0.6: [{"id": "ping", "at": at}]
FAR = lambda at=0: [{"id": "artillery_far", "at": at, "db": -32}]
HUD = lambda big, sub=None, sub2=None, at=0.0, color=None, on=None: dict({"big": big, "count": False}, **({"sub": sub} if sub else {}), **({"sub2": sub2} if sub2 else {}),
                                                                         **({"on": on} if on else {"at": at}), **({"color": color} if color else {}))
CLIP = lambda source, t, on=None, at=0.3, pos=None, rec=True: dict({"source": source, "text": t, "recreated": rec}, **({"on": on} if on else {"at": at}), **({"pos": pos} if pos else {}))

def weapon(units, shots=None, title=None, sub=None, count=None, bg="sky"):
    v = {"type": "weapon", "bg": bg, "units": units}
    if shots:
        v["shots"] = shots
    if title:
        v["title"] = title
    if sub:
        v["sub"] = sub
    if count:
        v["count"] = count
    return v

# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-19)
PH = {
    "atake": ("File:Atakebune3.jpg", "구키 요시타카의 수군 · 아타케부네 병풍 · 16세기 말 · 오사카성 천수각", ("일본 수군의 배", "16세기 말 병풍")),
    "panok": ("File:Panokseon.jpg", "판옥선 · 옛 그림", ("조선의 판옥선", "옛 그림")),
    "bridge": ("File:Jindo Bridge.jpg", "오늘날의 울돌목과 진도대교 · 2008년", ("오늘날의 울돌목", "진도대교 · 2008년")),
}

# ===== 좌표 (경도, 위도) — 수군 진영·배 위치는 개략 =====
P = {
    "hanyang": [126.98, 37.57, "한양"], "asan": [127.00, 36.79, "아산"], "busan": [129.04, 35.10, "부산"], "angolpo": [128.79, 35.11, "안골포"],
    "okpo": [128.69, 34.89, "옥포"], "hansan": [128.48, 34.77, "한산도"], "chilcheon": [128.605, 34.985, "칠천량"], "geoje": [128.62, 34.88, "거제도"],
    "chogye": [128.23, 35.56, "초계 · 권율의 진"], "jinju": [128.08, 35.18, "진주"], "boseong": [127.08, 34.77, "보성"], "suncheon": [127.49, 34.95, "순천"],
    "hoeryeong": [126.955, 34.463, "회령포"], "ijin": [126.66, 34.405, "이진"], "eoran": [126.51, 34.355, "어란포"],
    "byeokpa": [126.352, 34.535, "벽파진"], "usuyeong": [126.296, 34.590, "우수영"], "uldol": [126.3085, 34.5705, "울돌목"],
    "gogeum": [126.80, 34.385, "고금도"], "noryang": [127.87, 34.94, "노량"], "gogunsan": [126.42, 35.82, "고군산도"], "hangang": [126.55, 37.72, "한강 어귀"],
    "tsushima": [129.32, 34.40, "쓰시마"], "jindo_i": [126.25, 34.45, "진도"], "haenam": [126.55, 34.58, "해남"],
}
V = {
    "korea": {"center": [127.6, 36.1], "span": 9.0}, "south": {"center": [127.7, 34.9], "span": 4.0}, "geoje": {"center": [128.55, 34.95], "span": 0.62},
    "sw": {"center": [126.65, 34.48], "span": 1.05}, "jindo": {"center": [126.40, 34.515], "span": 0.6}, "strait": {"center": [126.316, 34.5745], "span": 0.135},
}
LAND = {"home": ["410", "408"], "foreign": ["392", "156"]}

KR_C = "#1f5fbf"
JP_C = "#c9242c"
FLOW_C = "#9fd0ff"

# --- 울돌목 물길 (uldol_zoom_sea 래스터를 보고 맞춤) : 남동쪽 입구(벽파진 쪽) → 가장 좁은 목 → 북서쪽 출구(우수영 앞바다) ---
SE_IN = [126.3321, 34.5533]
NARROW = [126.3084, 34.5706]
NW_OUT = [126.2969, 34.5794]
FLOW_IN = [[126.3407, 34.5544], [126.3235, 34.5526], [126.3141, 34.554], [126.3126, 34.5586], [126.3132, 34.5628], [126.3107, 34.5671], [126.3084, 34.5706], [126.3029, 34.5756], [126.2978, 34.5794]]   # uldol_zoom_sea 물길 픽셀에서 읽음
FLOW_OUT = [p for p in reversed(FLOW_IN)]
WIDTH = [[126.3074, 34.5712], [126.3096, 34.5700]]   # 가장 좁은 목 (약 300m)
KR_LINE = [[126.2832, 34.5855], [126.2854, 34.5862], [126.2875, 34.5869], [126.2896, 34.5862], [126.2918, 34.5855], [126.2815, 34.584], [126.2798, 34.5862],
           [126.2866, 34.5847], [126.2888, 34.584], [126.2845, 34.5837], [126.2909, 34.5837], [126.2931, 34.5847]]  # 우수영 앞바다 12척 (래스터 물 위 확인)
FLAG = [[126.2952, 34.5833]]   # 대장선
JP_Q = [[126.3622, 34.5572], [126.3536, 34.5565], [126.3459, 34.5551], [126.339, 34.5544], [126.3321, 34.5533], [126.3253, 34.5526], [126.3184, 34.5526],
        [126.3141, 34.5536], [126.3126, 34.5565], [126.3128, 34.5593], [126.3132, 34.5621], [126.3098, 34.5681], [126.3708, 34.5586], [126.3660, 34.5560]]
JP_FRONT = [[126.2995, 34.577], [126.2978, 34.5784], [126.3017, 34.5752], [126.2957, 34.5794], [126.3038, 34.5734], [126.2939, 34.5805], [126.3051, 34.572]]
ANWI = [126.2965, 34.5806]

# --- 넓은 지도 경로 ---
JP_INVADE = [[129.32, 34.40], [129.20, 34.80], [129.05, 35.05]]
SEA_WEST = [[129.0, 35.0], [128.4, 34.70], [127.6, 34.45], [126.9, 34.25], [126.35, 34.28], [126.05, 34.55], [126.15, 35.10], [126.35, 35.80], [126.40, 36.60], [126.50, 37.40]]
HANSAN_BLOCK = [[128.48, 34.77], [128.25, 34.70]]
ARREST = [[128.48, 34.77], [128.0, 35.3], [127.4, 36.4], [126.98, 37.50]]
RELEASE = [[126.98, 37.57], [127.3, 36.6], [127.8, 35.9], [128.23, 35.56]]
WONGYUN = [[128.48, 34.77], [128.75, 34.95], [128.98, 35.05]]
WONBACK = [[128.98, 35.05], [128.80, 35.02], [128.63, 34.99]]
CHIL_JP = [[[128.70, 35.05], [128.625, 34.99]], [[128.68, 34.93], [128.615, 34.975]], [[128.55, 35.03], [128.598, 34.99]]]
BAESEOL = [[128.60, 34.98], [128.45, 34.85], [128.20, 34.80]]
REGATHER = [[128.08, 35.18], [127.70, 35.05], [127.49, 34.95], [127.08, 34.77], [126.955, 34.463]]
HR_ROUTE = [[126.955, 34.463], [126.80, 34.43], [126.66, 34.405], [126.51, 34.355], [126.42, 34.42], [126.352, 34.535]]
JP_COAST = [[128.6, 34.95], [127.9, 34.70], [127.3, 34.48], [126.85, 34.30], [126.55, 34.33]]
WEST_UP = [[126.30, 34.60], [126.20, 35.10], [126.35, 35.80], [126.45, 36.60], [126.55, 37.65]]
RAID = [[126.51, 34.355], [126.44, 34.44], [126.37, 34.52]]
TO_USU = [[126.352, 34.535], [126.33, 34.555], [126.309, 34.570], [126.296, 34.588]]
NORTH_RUN = [[126.29, 34.60], [126.15, 34.85], [126.20, 35.30], [126.42, 35.80]]
JP_BACK_E = [[126.55, 34.33], [127.2, 34.45], [127.49, 34.90]]
WEST_COAST = [[126.05, 34.45], [125.95, 35.2], [126.30, 35.95], [126.25, 36.6], [126.45, 37.4], [126.75, 37.35], [126.65, 36.55], [126.55, 35.95], [126.35, 35.15], [126.30, 34.65]]

SHIPS = lambda pts, color, at=0, on=None, rot=-90, size=0.7, **kw: dict({"k": "ships", "pts": pts, "color": color, "rot": rot, "size": size}, **({"on": on} if on else {"at": at}), **kw)
KRF = lambda at=0, on=None, n=12, **kw: SHIPS(KR_LINE[:n], KR_C, at, on, rot=-40, **kw)
FLAGS = lambda at=0, on=None, **kw: SHIPS(FLAG, KR_C, at, on, rot=-40, size=0.95, **kw)
JPQ = lambda at=0, on=None, n=14, **kw: SHIPS(JP_Q[:n], JP_C, at, on, rot=145, **kw)
JPF = lambda at=0, on=None, n=7, **kw: SHIPS(JP_FRONT[:n], JP_C, at, on, rot=145, **kw)
FLOW = lambda at=0, on=None, rev=False: line(FLOW_OUT if rev else FLOW_IN, at, FLOW_C, on)

LEG = [{"icon": "ally", "text": "조선 수군", "color": KR_C}, {"icon": "enemy", "text": "일본 수군", "color": JP_C}]
LEG_S = LEG + [{"icon": "line", "text": "물살 방향", "color": FLOW_C}, {"icon": "line", "text": "배 위치·진형은 개략", "color": "#4a4038"}]


def mv(view, base, leg, scale, dem=False, tilt=0):
    def f(n, items, flight=None, vil=True, **kw):
        vis = {k: kw.pop(k) for k in ("counters", "tone", "stamp", "hud", "flightDur") if k in kw}
        if flight:
            vis["flight"] = flight
        sc(n, m(flight[0] if flight else view, view, (base() if vil else []) + items, tilt=tilt, **({"demSea": True} if dem else {}), **vis), legend=leg, scale=scale, **kw)
    return f


KOREA = mv("korea", lambda: [], LEG, "200 km")
SOUTH = mv("south", lambda: [], LEG, "50 km")
GEOJE = mv("geoje", lambda: [], LEG, "10 km", True, 6)
SWV = mv("sw", lambda: [], LEG, "20 km", True, 4)
JINDO = mv("jindo", lambda: [], LEG, "10 km", True, 6)
STRAIT = mv("strait", lambda: [], LEG_S, "1 km", True, 8)
A = lambda n, img, title, sub=None, date=None, vis=None, **kw: sc(n, ai(img, lower={**({"date": date} if date else {}), "title": title, **({"sub": sub} if sub else {})}, **(vis or {})), label="재연 일러스트", **kw)
PHO = lambda n, key, text=None, on=None, pos="50% 40%", vis=None, my=0.12, **kw: sc(n, ph(key, pos=pos, marks=[mk(text, 0.5, my, on)] if text else None, **(vis or {})), label=plabel(key), **kw)
GAL = lambda x, color, w=380, at=0.1, label=None, sub=None, **kw: dict({"kind": "galley", "x": x, "y": 0.62, "w": w, "color": color, "at": at}, **({"label": label} if label else {}), **({"sub": sub} if sub else {}), **kw)
QUESTION = "배 13척으로 133척 앞에 선 이순신은\n왜 하필 가장 좁고\n거친 바다를 골랐을까"
MID = []

# ===== 제1막 · 콜드 오프닝 =====
STRAIT(2, [FLOW(on="물살이"), badge("uldol", "울돌목", "#111", on="물살이", dy=-60)], flight=["korea", "sw", "strait"], flightDur=5.0, hud=True, date="1597. 9. 16 (음력)", clock="아침",
       hook={"hud": [HUD("1597년 음력 9월 16일", "진도 · 울돌목", "아침", on="진도")]}, sfx=SW(0) + PING(2.6), src=[1, 2])
A(2, "uldol_roar", "바다가 우는 목", "울돌목의 물살", src=[2])
STRAIT(2, [FLOW(0), JPQ(on="밀려옵니다"), KRF(on="열세", n=12), FLAGS(on="열세")],
       hook={"hud": [HUD("13척 vs 133척", "조선 수군 vs 일본 수군", on="열세")]}, src=[1, 3])
A(2, "prison", "반년 전의 죄인", "의금부 옥", src=[2, 3])
GEOJE(1, [clash("chilcheon", 0.1, 1.2), badge("chilcheon", "칠천량 · 수군 궤멸", JP_C, on="가라앉았죠", dy=-70)], tone="night", hook={"hud": [HUD("두 달 전", "칠천량 · 수군 궤멸", on="가라앉았죠")]}, src=[2, 3])
sc(1, weapon([GAL(0.30 + 0.16 * i, KR_C, 300, 0.05 * i, move={"to": [0.05 + 0.1 * i, 0.62], "dur": 3.0}) for i in range(4)] + [GAL(0.86, KR_C, 360, 0.0, label="대장선")], title="싸움이 시작되자", sub="뒤로 물러난 배들"), src=[2])
sc(2, black("쇠사슬로 적선을 뒤집었다?", "물러난 건 133척"), hook={"neg": {"text": "쇠사슬로 적선을 뒤집었다", "on": "쇠사슬을", "xOn": "물러난"}}, src=[2, 4])
SOUTH(1, [LOCK("uldol", 0, "울돌목"), LOCK("chilcheon", 0, "칠천량")], hook={"question": {"text": QUESTION, "at": 0.02}}, src=[3])
sc(1, {"type": "titlecard", "title": "열세 척이 남았다", "sub": "명량해전 · 1597년", "at": 0, "q": pin("panok")}, flash=True)
next_act()

# ===== 제2막 · 하룻밤에 사라진 함대 =====
KOREA(1, [], pauseBefore=0.5, chapter={"num": "제2막", "title": "하룻밤에 사라진 함대"}, date="1597", clock="", sfx=SW(0))
KOREA(2, [dash_r(JP_INVADE, on="바다를"), LOCK("busan", on="바다를")], src=[3])
KOREA(1, [LOCK("busan", 0), badge("busan", "정유재란", JP_C, on="정유재란", dy=70)], src=[3])
A(2, "admiral_back", "그 자리에 없던 이름", "조선 수군", src=[3])
SOUTH(3, [LOCK("okpo", on="옥포와"), LOCK("hansan", on="한산도"), dash_r(SEA_WEST[:4], on="바닷길로"), badge([127.6, 34.45], "막힌 바닷길", KR_C, on="나르지", dy=60)], src=[3])
KOREA(2, [LOCK("hanyang", on="한양으로"), dash_b(ARREST, on="한양으로"), badge("hanyang", "체포 · 한양으로", "#111", on="붙잡혀", dy=-70)], date="1597. 2", src=[3])
SOUTH(1, [LOCK("busan", 0), badge("busan", "흘러온 정보 · 덫?", "#111", on="정보가", dy=70)], src=[3])
SOUTH(2, [LOCK("busan", 0), ring("busan", 30, "덫?", JP_C, on="함대를")])
A(1, "court", "조정의 눈", "겁을 먹었다?")
KOREA(2, [LOCK("hanyang", 0), dash_b(RELEASE, on="풀려납니다"), badge("chogye", "백의종군", "#111", on="백의종군", dy=70)], date="1597. 4. 1", src=[3])
A(3, "mourning_walk", "어머니의 부고", "백의종군의 길", src=[3])
SOUTH(2, [LOCK("hansan", on="원균", text="한산도 · 원균의 수군"), dash_b(WONGYUN, on="재촉했죠")], date="1597. 6~7", src=[3])
SOUTH(2, [blue_a(WONGYUN, on="나아갑니다"), blue_a(WONBACK, on="물러섰는데요")], src=[3])
GEOJE(2, [LOCK("chilcheon", on="칠천량에서")] + [red_a(p, on="사방에서", w=1.1) for p in CHIL_JP] + [clash("chilcheon", on="잃습니다", size=1.3)], tone="night", date="1597. 7. 16", clock="새벽", sfx=FAR(0.3), src=[1, 3])
A(2, "chilcheon_fire", "칠천량의 새벽", "사라진 함대", src=[3])
GEOJE(2, [LOCK("chilcheon", 0), dash_b(BAESEOL, on="빠져나간"), badge([128.45, 34.85], "경상우수사 배설", KR_C, on="배설입니다", dy=-60)], tone="night", src=[1])
GEOJE(3, [SHIPS([[128.58, 34.96], [128.565, 34.955], [128.55, 34.95], [128.535, 34.945], [128.52, 34.94], [128.505, 34.935]], KR_C, on="달아났죠", rot=200, size=0.6, sailOn="달아났죠", dx=-0.25, dy=-0.1),
          badge([128.45, 34.93], "살아남은 판옥선", KR_C, on="살아남았습니다", dy=-60)], src=[1])
next_act()

# ===== 제3막 · 신에게는 아직 열두 척이 =====
KOREA(1, [LOCK("hanyang", 0.1)], pauseBefore=0.5, chapter={"num": "제3막", "title": "신에게는 아직 열두 척이"}, date="1597. 8", clock="", sfx=SW(0))
A(1, "royal_order", "다시 찾은 장수", "교서")
sc(2, doc("교서", ["이순신을 다시", "삼도수군통제사로"], "임명", "1597년 8월 3일 · 요지"), date="1597. 8. 3", src=[3])
SOUTH(2, [LOCK("jinju", 0.1, "진주 · 임명 소식")], counters=[cnt(120, "명", "처음 따라나선 군사 · 남짓", on="백이십")], src=[5])
SOUTH(3, [dash_b(REGATHER, on="내륙을"), LOCK("hoeryeong", on="회령포에"), LOCK("boseong", on="보성에서는")], date="1597. 8. 18", src=[3])
SWV(2, [LOCK("hoeryeong", 0), SHIPS([[126.95, 34.445], [126.94, 34.44], [126.93, 34.435], [126.96, 34.44], [126.945, 34.43], [126.935, 34.425],
                                     [126.955, 34.43], [126.925, 34.43], [126.965, 34.45], [126.92, 34.44], [126.94, 34.45], [126.93, 34.445]], KR_C, on="판옥선들이", rot=200, size=0.55)],
    counters=[cnt(12, "척", "남은 판옥선", on="열두")], src=[2])
sc(2, punch("열두 척", "칠천량 이전 함대의 한 줌"), src=[2])
KOREA(2, [LOCK("hanyang", 0), badge("hanyang", "배를 버리고 육지에서?", "#111", on="명령이", dy=-75)], src=[2])
A(2, "court_debate", "계산이 맞지 않는다", "조정의 고민", src=[2])
A(2, "writing_report", "붓을 든 장수", "장계", src=[4])
sc(3, doc("이순신의 장계", ["지금 신에게는 아직", "전선 열두 척이 있다", "신이 죽지 않았으니"], "장계", "조카 이분 『행록』 요지 · 재구성"), src=[4])
SOUTH(1, [LOCK("hoeryeong", 0, "회령포 · 12척")], src=[4])
KOREA(3, [dash_r(SEA_WEST, on="서해로"), LOCK("busan", 0)], src=[3])
KOREA(2, [red_a(WEST_UP, on="한강", w=1.1), LOCK("hangang", on="한강")], src=[3])
KOREA(1, [dict(zone(WEST_COAST, "전라 · 충청 바닷가", 0, "무방비", JP_C), op=0.3)])
SWV(2, [LOCK("hoeryeong", 0), dash_b(HR_ROUTE, on="이진과"), LOCK("ijin", on="이진과"), LOCK("eoran", on="어란을"), LOCK("byeokpa", on="벽파진에")], date="1597. 8. 말", src=[3])
A(2, "deserter", "사라진 장수", "배설", src=[3])
JINDO(1, [LOCK("byeokpa", 0, "벽파진 · 12척"), badge("byeokpa", "칠천량의 공포", "#111", on="공포를", dy=80)])
SOUTH(1, [red_a(JP_COAST, on="서쪽으로", w=1.1)], src=[3])
JINDO(2, [LOCK("byeokpa", 0), red_a(RAID, on="기습했습니다", w=1.0), clash("byeokpa", on="물리쳤지만", size=0.9)], tone="night", date="1597. 9. 7", clock="밤", sfx=FAR(0.3), src=[1, 3])
JINDO(2, [LOCK("byeokpa", 0), SHIPS([[126.36, 34.53], [126.365, 34.527], [126.37, 34.524], [126.355, 34.524], [126.36, 34.52], [126.365, 34.517], [126.35, 34.52],
                                     [126.355, 34.516], [126.37, 34.53], [126.375, 34.522], [126.345, 34.517], [126.35, 34.512], [126.36, 34.513]], KR_C, on="열세", rot=-100, size=0.5),
          badge([126.47, 34.50], "피난선 100여 척? · 후대 기록", "#111", on="피난민들의", dy=0)], counters=[cnt(13, "척", "조선 수군", on="열세")], clock="", src=[1, 2])
SWV(2, [LOCK("eoran", on="어란포에"), SHIPS([[126.52, 34.37], [126.525, 34.365], [126.515, 34.362], [126.53, 34.372], [126.51, 34.37], [126.535, 34.365], [126.52, 34.358]], JP_C, on="쉰다섯", rot=120, size=0.45)],
      counters=[cnt(200, "척", "몰려오는 적선 · 여", on="이백여"), cnt(55, "척", "어란포에 든 적선", on="쉰다섯")], date="1597. 9. 14", src=[1, 3])
A(2, "watch_night", "올 것이 왔다", "벽파진의 밤", vis={"tone": "night"})
next_act()

# ===== 제4막 · 바다가 우는 목 =====
MID.append(nid())
JINDO(2, [LOCK("byeokpa", 0), LOCK("uldol", 0.2)], pauseBefore=0.5, chapter={"num": "제4막", "title": "바다가 우는 목"}, date="1597. 9. 14~15", sfx=SW(0))
STRAIT(2, [LOCK("uldol", on="울돌목이었습니다"), badge("jindo_i", "진도", "#111", on="진도와", dy=0), badge("haenam", "해남", "#111", on="해남", dy=0)], flight=["jindo", "strait"], src=[1, 2])
STRAIT(3, [line(WIDTH, 0, "#ffd400", on="폭은"), badge(NARROW, "가장 좁은 곳 · 약 300m", "#111", on="폭은", dy=-70)], counters=[cnt(300, "m", "가장 좁은 폭 · 남짓", on="삼백")], src=[5])
STRAIT(3, [badge([126.350, 34.5590], "남동쪽 바다", "#2f7ab8", on="양쪽", dy=-40), badge([126.290, 34.585], "북서쪽 바다", "#2f7ab8", on="양쪽", dy=-60), FLOW(on="높이가")],
       counters=[cnt(90, "cm", "양 끝 물 높이 차 · 최대 가까이", on="구십")], src=[6])
STRAIT(1, [FLOW(0), FLOW(on="방향을", rev=True)], src=[6])
STRAIT(2, [FLOW(0), JPQ(on="백삼십삼")], src=[3])
STRAIT(2, [FLOW(0), JPQ(0), ring(NARROW, 0.25, "병목", "#ffd400", on="줄을")])
sc(1, cmp("넓은 바다", "133 : 13", "울돌목 안", "몇 척 : 13", "red", "blue"), src=[3])
STRAIT(1, [JPQ(0, n=9), ring(NARROW, 0.25, None, "#ffd400", 0), badge(NARROW, "한 번에 몇 척만", "#111", on="요금소", dy=-70)])
sc(2, weapon([GAL(0.45, KR_C, 760, 0.1, label="판옥선", sub="평평한 바닥 · 큰 몸집")], title="조선의 판옥선", sub="이층 구조의 큰 배"), src=[7])
sc(1, weapon([{"kind": "cannon", "x": 0.22, "y": 0.64, "w": 460, "label": "지자 · 현자총통", "sub": "큰 화포", "at": 0.1}], shots=[{"from": 0, "to": [0.84, 0.58], "n": 3, "gap": 0.7, "dur": 1.5, "kind": "shell", "on": "화포를"}], bg="blueprint"), src=[7])
sc(2, weapon([GAL(0.30 + 0.2 * i, JP_C, 300, 0.08 * i) for i in range(3)], title="일본의 세키부네", sub="뾰족한 바닥 · 조총과 칼"), src=[7])
sc(1, punch("붙으면 지고 쏘면 이긴다"))
STRAIT(1, [ring(NARROW, 0.25, "옆으로 펼칠 수 없다", "#ffd400", on="둘러싸는")])
JINDO(2, [LOCK("byeokpa", 0), blue_a(TO_USU, on="우수영"), LOCK("usuyeong", on="우수영")], date="1597. 9. 15", src=[3])
sc(2, doc("난중일기 · 9월 15일", ["적은 수의 수군으로", "명량을 등지고", "진을 칠 수는 없다"], "일기", "『난중일기』 요지"), src=[3])
STRAIT(2, [FLOW(0), KRF(on="출구를"), FLAGS(on="출구를"), ring(NW_OUT, 0.22, "출구", KR_C, on="출구를")], src=[3])
STRAIT(1, [KRF(0), FLAGS(0), ring(NW_OUT, 0.22, "여기서 맞는다", KR_C, on="노리겠다는")])
A(2, "council_night", "우수영의 밤", "장수들을 부르다", vis={"tone": "night"}, src=[3])
STRAIT(3, [KRF(0), FLAGS(0), ring(NARROW, 0.25, "길목", "#ffd400", on="길목을")], tone="night",
       clip=CLIP("『난중일기』 9월 15일 · 요지", "반드시 죽고자 하면 [[산다]]\n한 사람이 [[길목]]을 지키면\n천 명도 두렵게 한다", on="반드시", pos="right", rec=False), src=[3])
A(3, "grim_captains", "어두운 얼굴들", "칠천량의 생존자들", vis={"tone": "night"})
A(2, "sailor_night", "이게 정말 될까?", "잠 못 드는 병사들", vis={"tone": "night"})
next_act()

# ===== 제5막 · 홀로 남은 대장선 =====
MID.append(nid())
STRAIT(2, [FLOW(0), JPQ(on="달려옵니다"), KRF(0), FLAGS(0)], pauseBefore=0.5, chapter={"num": "제5막", "title": "홀로 남은 대장선"}, date="1597. 9. 16", clock="이른 아침", sfx=SW(0) + PING(1.2), src=[3])
STRAIT(2, [FLOW(0), KRF(0), FLAGS(on="닻을"), JPF(on="쏟아져")], src=[3])
STRAIT(2, [FLOW(0), KRF(0), FLAGS(0), JPF(0), JPQ(0, n=10), badge(JP_FRONT[0], "선봉 · 구루시마", JP_C, on="구루시마", dy=-70)], counters=[cnt(133, "척", "적선 · 일기의 기록", on="백삼십삼")], src=[3, 4])
PHO(2, "atake", "일본 수군의 장수들", "도도", pos="50% 50%", my=0.12, src=[4])
STRAIT(3, [FLOW(0), KRF(0), FLAGS(0), JPF(0), JPQ(0, n=10), red_a([JP_FRONT[0], FLAG[0]], on="밀어붙이자", w=0.9)], src=[3])
STRAIT(2, [FLOW(0), FLAGS(0), JPF(0), KRF(on="물리기", sailOn="물리기", dx=-0.006, dy=0.002)], src=[3])
sc(2, doc("난중일기 · 9월 16일", ["적은 수로 많은 적을", "상대하는 형세임을 알고", "피할 궁리만 했다"], "일기", "『난중일기』 요지"), src=[3])
STRAIT(2, [FLOW(0), FLAGS(0), JPF(0), ring(FLAG[0], 0.12, "대장선 한 척", KR_C, on="한 척이었습니다")], src=[3])
sc(4, weapon([GAL(0.45, KR_C, 820, 0.1, label="판옥선", sub="아래층 격군 · 위층 사수와 포수")], title="판옥선의 이층 구조", sub="노꾼은 지붕 아래"), src=[7])
sc(2, weapon([GAL(0.2, KR_C, 420, 0.0, label="대장선")] + [GAL(0.62 + 0.13 * i, JP_C, 240, 0.1 * i) for i in range(3)],
             shots=[{"from": [0.28, 0.56], "to": [0.72, 0.58], "n": 4, "gap": 0.5, "dur": 1.3, "kind": "shell", "on": "불을"}, {"from": [0.28, 0.55], "to": [0.8, 0.6], "n": 8, "gap": 0.2, "dur": 1.2, "kind": "arrow", "on": "화살이"}],
             title="대장선 홀로"), src=[3])
STRAIT(2, [FLOW(0), FLAGS(0), JPF(on="주춤주춤", sailOn="주춤주춤", dx=0.004, dy=-0.004)], src=[3])
A(3, "flagship_deck", "흔들리지 마라", "대장선 갑판", src=[3])
STRAIT(2, [FLOW(0), FLAGS(0), JPF(0), SHIPS([[p[0] - 0.006, p[1] + 0.002] for p in KR_LINE], KR_C, 0, rot=-40, size=0.6), badge([126.2790, 34.5890], "지켜보기만", "#111", on="지켜보고만", dy=-60)], src=[3])
STRAIT(2, [FLOW(0), FLAGS(0), JPF(0), badge(FLAG[0], "뱃머리를 돌리면?", "#111", on="돌리면", dy=-70)], src=[3])
A(2, "signal_flag", "장수를 부르는 깃발", "초요기", src=[3])
STRAIT(2, [FLOW(0), FLAGS(0), JPF(0), SHIPS([[126.2746, 34.589], [126.2781, 34.5876]], KR_C, on="다가오고", rot=-40, size=0.65, sailOn="다가오고", dx=0.019, dy=-0.0075)], src=[3])
A(3, "an_wi", "안위야", "대장선의 호통", src=[3])
sc(3, doc("중군장 김응함에게", ["대장을 구하지 않았으니", "그 죄를 어찌 면하겠느냐", "우선 공을 세우게 하마"], "호통", "『난중일기』 요지 · 재구성"), src=[3])
STRAIT(2, [FLOW(0), FLAGS(0), SHIPS([ANWI], KR_C, 0, rot=-40, size=0.75), SHIPS([[ANWI[0] + 0.0025, ANWI[1] - 0.0012], [ANWI[0] + 0.001, ANWI[1] - 0.0022], [ANWI[0] + 0.0032, ANWI[1] + 0.0004]], JP_C, on="달라붙은", rot=150, size=0.6),
           clash(ANWI, on="달라붙은", size=0.8)], src=[3])
A(1, "an_wi_melee", "몽둥이와 돌덩이", "안위의 배", src=[3])
STRAIT(2, [FLOW(0), FLAGS(0), SHIPS([ANWI], KR_C, 0, rot=-40, size=0.75), blue_a([FLAG[0], [ANWI[0] + 0.0028, ANWI[1] - 0.0012]], on="뱃머리를", w=0.9)] +
       [mark([ANWI[0] + dx, ANWI[1] + dy], "red", on="무너지죠") for dx, dy in ((0.0025, -0.0012), (0.001, -0.0022), (0.0032, 0.0004))], src=[3])
next_act()

# ===== 제6막 · 붉은 비단옷의 장수 =====
MID.append(nid())
STRAIT(2, [FLOW(0), FLAGS(0), KRF(on="뛰어듭니다", n=6, sailOn="뛰어듭니다", dx=0.006, dy=-0.004), JPF(0), badge([126.2875, 34.5869], "송여종 · 정응두", KR_C, on="송여종", dy=-60)],
       pauseBefore=0.5, chapter={"num": "제6막", "title": "붉은 비단옷의 장수"}, clock="낮", sfx=SW(0), src=[3])
A(2, "junsa", "항복한 일본인 준사", "대장선 위에서", src=[3])
STRAIT(2, [FLOW(0), FLAGS(0), JPF(0), mark([126.2980, 34.5790], "red", on="붉은")], clip=CLIP("『난중일기』 9월 16일 · 재구성", "무늬 있는 [[붉은 비단옷]]을 입은 자가\n안골포의 적장 마다시", on="붉은", pos="right"), src=[3])
A(2, "hook_pull", "갈고리로 끌어올리다", "물 긷는 군사 김돌손", src=[3])
STRAIT(2, [FLOW(0), FLAGS(0), JPF(0), badge(FLAG[0], "적장의 머리를 높이 걸다", "#111", on="걸게", dy=-70)], src=[3])
sc(2, doc("일본 쪽 기록", ["선봉 구루시마 미치후사", "이날 전사"], "전사", "일본 측 기록 요지"), src=[4])
STRAIT(3, [FLOW(0), FLAGS(0), KRF(0, n=6), JPF(on="꺾입니다", sailOn="꺾입니다", dx=0.003, dy=-0.003)], src=[3])
STRAIT(3, [FLOW(0), FLAGS(0), KRF(0, n=12), JPF(0), blue_a([[126.290, 34.5855], [126.2990, 34.5775]], on="북을", w=1.0), clash([126.2995, 34.577], on="화포와", size=1.0)], sfx=FAR(0.5), src=[3])
STRAIT(3, [FLOW(0), FLOW(on="바꿨다고", rev=True), FLAGS(0), KRF(0), JPF(0), badge(NARROW, "물길이 바뀌었다?", "#2f7ab8", on="바꿨다고", dy=-70)], src=[6, 7])
STRAIT(2, [FLOW(0, rev=True), FLAGS(0), KRF(0), JPF(0), badge(NARROW, "일기에는 물길 이야기 없음", "#111", on="일기에는", dy=-70)], src=[3, 6])
sc(1, punch("물살만으로 이긴 싸움은 아니다"))
STRAIT(2, [FLOW(0, rev=True), FLAGS(0), KRF(0), JPF(0), JPQ(0, n=9), clash(NARROW, on="뒤엉켜", size=0.8)], src=[4])
STRAIT(2, [FLOW(0, rev=True), FLAGS(0), KRF(0), JPF(on="물러나기", sailOn="물러나기", dx=0.02, dy=-0.014), JPQ(on="물러나기", n=9, sailOn="물러나기", dx=0.02, dy=-0.014)],
       counters=[cnt(31, "척", "깨진 적선 · 일기의 기록", on="서른한")], src=[3])
sc(2, doc("난중일기 · 9월 16일", ["이것은 참으로", "하늘이 도운 일이다"], "천행", "『난중일기』 요지"), src=[3])
STRAIT(1, [FLAGS(0), KRF(0), badge(FLAG[0], "잃은 배 0척", KR_C, on="한 척의", dy=-70)], src=[3])
A(2, "fallen_calm", "숨진 이들", "조용한 저녁 바다", src=[3])
STRAIT(2, [FLAGS(0), KRF(0), badge([126.345, 34.5600], "도도 다카토라 부상 · 일본 기록", JP_C, on="도도", dy=-50)], src=[4])
next_act()

# ===== 제7막 · 쇠사슬은 없었다 =====
JINDO(2, [LOCK("usuyeong", 0), dash_b([[126.296, 34.59], [126.25, 34.66], [126.18, 34.75]], on="떠납니다")], pauseBefore=0.5, chapter={"num": "제7막", "title": "쇠사슬은 없었다"}, tone="night", clock="밤", sfx=SW(0), src=[3])
KOREA(1, [dash_b(NORTH_RUN, on="북쪽으로"), LOCK("gogunsan", on="북쪽으로")], clock="", src=[5])
A(2, "fleet_retreat_north", "물러나는 승자", "서해를 따라 북쪽으로", src=[5])
SOUTH(3, [red_a(JP_BACK_E, on="동쪽으로", w=1.1), LOCK("suncheon", on="동쪽으로"), badge([126.3, 35.0], "서해 길 멈춤", KR_C, on="멈춰", dy=0)], src=[5])
STRAIT(2, [LOCK("uldol", 0.1, "울돌목")], hook={"question": {"text": QUESTION, "at": 0.3}}, src=[3])
sc(1, punch("숫자를 지우기 위해서"))
sc(3, cmp("넓은 바다", "133척", "울돌목 안", "몇 척씩", "red", "red"), src=[5])
STRAIT(3, [FLOW(0), FLAGS(0), JPF(0), ring(FLAG[0], 0.12, "길목을 지킨 한 척", KR_C, on="대장선이었죠")], src=[3])
A(1, "iron_chain", "쇠사슬 이야기", "후대에 퍼진 전설")
sc(2, doc("쇠사슬 이야기의 뿌리", ["18세기 무렵부터 널리 퍼짐", "김억추 집안의 후대 기록"], "후대 기록", "연구 요지"), src=[2, 8])
STRAIT(2, [FLOW(0), badge(NARROW, "난중일기 속 쇠사슬 · 0번", "#111", on="일기에는", dy=-70)], src=[8, 9])
STRAIT(1, [FLOW(0), badge(NARROW, "학계 통설 · 쓰이지 않음", KR_C, on="통설입니다", dy=-70)], src=[8, 9])
A(1, "people_strait", "울돌목을 지킨 사람들")
sc(2, doc("열두 척의 장계", ["신이 죽지 않았으니", "적이 감히", "업신여기지 못할 것이다"], "장계", "조카 이분 『행록』 요지 · 재구성"), src=[4])
A(2, "lonely_admiral", "끝나지 않은 슬픔")
KOREA(2, [LOCK("asan", on="아산에서")], date="1597. 10", src=[3])
SOUTH(2, [LOCK("gogeum", on="고금도에")], date="1598", src=[3])
SOUTH(1, [LOCK("noryang", on="노량")], date="1598. 11", src=[3])
PHO(1, "bridge", "오늘도 우는 바다", "물살은", pos="50% 55%", my=0.12)
STRAIT(2, [FLOW(0), LOCK("uldol", 0.1, "울돌목")], date="")
A(2, "sunset_strait", "울돌목의 저녁")
sc(2, {"type": "endcard", "title": "울돌목의 바다에 잠든 모든 이들을 기억하며", "q": pin("bridge")}, tail=1.0)
assert CUR["i"] == len(ACTS[CUR["act"]]) and CUR["act"] == len(ACTS) - 1, CUR


# 무기 화면 제목이 왼쪽 위 날짜 판과 겹치지 않게: 그 장면만 날짜를 비우고 다음 장면에서 복원 (EP16 교훈)
_cur = {"date": None, "clock": None}
for _i, _s in enumerate(S):
    for _k in ("date", "clock"):
        if _k in _s and _s[_k]:
            _cur[_k] = _s[_k]
    if _s["visual"]["type"] == "weapon":
        _s["date"], _s["clock"] = "", ""
        if _i + 1 < len(S):
            for _k in ("date", "clock"):
                if _cur[_k] and _k not in S[_i + 1]:
                    S[_i + 1][_k] = _cur[_k]

# ===== 그림 프롬프트 =====
RE = "Cinematic photorealistic historical reenactment, autumn 1597 on the rocky southwest coast of Korea, natural film color, 35mm documentary still, "
KSAIL = "Korean Joseon sailors in plain white and dark blue cotton clothes and black wide-brimmed hats"
KSHIP = "a large flat-bottomed Korean wooden warship with a raised two-storey deckhouse and many oars"
JSHIP = "sleek pointed Japanese wooden warships with single square sails"
END = ", people seen from behind or at a distance, calm restrained scene, bare poles, plain empty cloth sails, plain empty sky, clean image without any writing or symbols."
AI = {
    "uldol_roar": RE + "a very narrow sea channel between two rocky green hills with a violent tidal current, white foaming whirlpools and roaring rapids, early morning light, no ships, no people" + END,
    "prison": RE + "a dim wooden prison cell in an old Korean government building, a middle-aged man in a plain white robe sitting on straw with his back to the camera, light through wooden bars" + END,
    "admiral_back": RE + "a middle-aged Korean naval commander in dark blue robes and a black hat standing alone on the deck of " + KSHIP + ", looking out to a grey sea, seen from behind" + END,
    "court": RE + "a grand wooden royal hall of the Joseon palace with officials in red and blue robes kneeling in rows, seen from the back of the hall" + END,
    "mourning_walk": RE + "a lone man in a plain white mourning robe walking south along a muddy country road between rice fields under a grey sky, seen from behind" + END,
    "chilcheon_fire": RE + "dawn, burning and sinking wooden warships on a dark bay between two islands, thick smoke, seen from a distant hill, calm and sorrowful" + END,
    "royal_order": RE + "a messenger in a dark robe holding a rolled paper scroll riding a horse along a dusty road toward a village, seen from behind" + END,
    "court_debate": RE + "Joseon officials in red robes standing in a palace courtyard looking down at a large paper map spread on the stone ground, seen from a distance" + END,
    "writing_report": RE + "a Korean commander in dark blue robes writing with a brush at a low wooden desk in a simple room lit by an oil lamp, seen from behind over his shoulder, the paper blank" + END,
    "deserter": RE + "a small rowing boat slipping away from an empty pebble beach at dusk, a single man rowing, seen from a distance" + END,
    "watch_night": RE + "night, a Korean commander standing on a rocky headland looking out over a dark sea with distant tiny lights, seen from behind" + END,
    "council_night": RE + "night, Korean naval officers in dark robes gathered in a wooden hall lit by oil lamps, a commander standing at the far end, seen from the back" + END,
    "grim_captains": RE + "night, grim-faced Korean naval officers standing in a row on a stone quay beside moored warships, torchlight, seen from the side at a distance" + END,
    "sailor_night": RE + "night, young Korean sailors lying awake on the deck of a moored warship under the stars, seen from a distance" + END,
    "flagship_deck": RE + "on the upper deck of " + KSHIP + ", Korean archers and gunners in white clothes aiming bows over the wooden railing toward " + JSHIP + " in a rushing current, smoke drifting, seen from behind" + END,
    "signal_flag": RE + "a plain blue cloth banner being raised on a tall pole above the deck of " + KSHIP + " in strong wind, sea and distant ships beyond, seen from below" + END,
    "an_wi": RE + "two large Korean wooden warships close together in a churning sea channel, a commander standing at the rail of one ship calling across to the other, seen from a distance" + END,
    "an_wi_melee": RE + "Korean sailors in white clothes on a wooden warship deck fighting off boarders with long wooden poles, spears and stones, chaotic motion blur, seen from a distance" + END,
    "junsa": RE + "a man in plain Japanese-style clothes standing beside Korean sailors at the rail of a wooden warship, pointing down at the water, seen from behind" + END,
    "hook_pull": RE + "Korean sailors using a long iron boat hook to pull something heavy out of the rough sea at the side of a wooden warship, splashing water, seen from a distance" + END,
    "fallen_calm": RE + "evening, a calm grey sea with floating broken wooden planks drifting near rocky shore, soft fading light, no people" + END,
    "fleet_retreat_north": RE + "a line of large Korean wooden warships with many oars sailing north along a misty island coast at dawn, seen from behind at a distance" + END,
    "iron_chain": "Cinematic photorealistic still, a heavy old rusty iron chain coiled on wet rocks at the edge of a rushing sea channel, overcast light, clean image without any writing or symbols.",
    "people_strait": RE + "Korean sailors in white clothes rowing hard together below deck inside a wooden warship, light through oar ports, seen from behind" + END,
    "lonely_admiral": RE + "night, a middle-aged Korean commander sitting alone by a small oil lamp in a simple wooden room with his head bowed, seen from behind" + END,
    "sunset_strait": RE + "sunset over a narrow sea channel between rocky green hills with a strong current and swirling water, golden light, no ships, no people" + END,
    # 썸네일 배경: 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical naval battle illustration, bright daylight, blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide high aerial shot. Scene: a very narrow sea strait between green rocky hills with a fast white-foamed current; one large Korean wooden warship with a two-storey deckhouse firing cannons alone at the narrow exit, a huge crowded fleet of over a hundred small Japanese wooden warships squeezed into the strait behind. Plain empty sails, bare poles, no writing.",
    "thumb_bg2": "Epic historical naval battle illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a single large Korean wooden warship with a raised two-storey deckhouse and many oars in the foreground, cannon smoke and arrows flying, facing a wall of dozens of Japanese wooden warships in a roaring narrow sea channel with whirlpools, green hills on both sides. Plain empty sails, bare poles, no writing.",
    "thumb_bg3": "Epic historical illustration, bright morning sun, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide aerial shot. Scene: thirteen large Korean wooden warships lined up across the exit of a narrow roaring sea strait with white whirlpools, a massive fleet of Japanese wooden warships pouring through the strait toward them, rocky green coast. Plain empty sails, bare poles, no writing.",
    # 2026-12-21 사용자 요청: 3번 시안(질문형)에 조선 수군 장수 재연 그림을 넣어 여러 장 — 표준영정은 저작권 때문에 쓰지 않고 AI 재연
    'thumb_yi1': 'Epic cinematic historical illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, 16:9. A stern middle-aged Korean Joseon dynasty naval admiral in traditional Joseon armor of dark blue cloth and brass studs with a round helmet and red plume, long black beard, holding a sword hilt, standing on the deck of a large Korean wooden warship with a two-storey deckhouse, admiral on the right third of the frame seen in three-quarter view looking left toward a very narrow roaring sea strait with white whirlpools between green rocky hills, a crowded fleet of small Japanese wooden warships in the strait, open bright blue sky in the upper left. Plain empty sails, bare poles, no writing.',
    'thumb_yi2': 'Epic cinematic historical illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, 16:9. A stern middle-aged Korean Joseon dynasty naval admiral in traditional Joseon armor of dark blue cloth and brass studs with a round helmet and red plume, long black beard, holding a sword hilt, standing on the deck of a large Korean wooden warship with a two-storey deckhouse, low angle close shot of the admiral in the lower right of the frame shouting a command, cannon smoke drifting, foaming rushing water and many enemy wooden ships in the background left, bright blue sky with clouds in the upper half. Plain empty sails, bare poles, no writing.',
    'thumb_yi3': 'Epic cinematic historical illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, 16:9. A stern middle-aged Korean Joseon dynasty naval admiral in traditional Joseon armor of dark blue cloth and brass studs with a round helmet and red plume, long black beard, holding a sword hilt, standing on the deck of a large Korean wooden warship with a two-storey deckhouse, admiral standing alone at the bow in the lower center of the frame seen from behind and slightly to the side, facing a huge wall of enemy wooden warships pouring out of a narrow strait with swirling whirlpools, sunlight breaking through, wide shot, bright sky in the upper half. Plain empty sails, bare poles, no writing.',
    'thumb_yi4': 'Epic cinematic historical illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, 16:9. A stern middle-aged Korean Joseon dynasty naval admiral in traditional Joseon armor of dark blue cloth and brass studs with a round helmet and red plume, long black beard, holding a sword hilt, standing on the deck of a large Korean wooden warship with a two-storey deckhouse, medium shot of the admiral in the lower right gripping the wooden rail, determined eyes, behind him a narrow sea channel with a violent white current and green cliffs, a few Korean warships with many oars, vivid morning light, open sky in the upper left. Plain empty sails, bare poles, no writing.',
}

used = {s["visual"]["img"] for s in S if s["visual"]["type"] == "ai"}
assert not used - set(AI), used - set(AI)
assert not {k for k in AI if not k.startswith("thumb_")} - used, set(AI) - used

# ===== 검사 =====
co = [s["visual"]["type"] for s in S if s["act"] == 1]
assert all(a != b for a, b in zip(co, co[1:])), co
for s in S:
    if s["visual"].get("q"):
        assert f"{s['visual']['q']}#0" in PINS, s["id"]
say = lambda l: l if isinstance(l, str) else l["say"]
disp = lambda l: l if isinstance(l, str) else l["t"]


def ons(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("on", "xOn", "checkOn", "sailOn", "runOn", "bendOn", "wrapOn", "untilOn") and isinstance(v, str):
                yield v
            else:
                yield from ons(v)
    elif isinstance(o, list):
        for v in o:
            yield from ons(v)


bad = []
for s in S:
    txt = " ".join(say(l) + " " + disp(l) for l in s["lines"])
    for w in ons({k: v for k, v in s.items() if k != "lines"}):
        if w not in txt:
            bad.append((s["id"], w))
assert not bad, bad
NUMW = re.compile(r"[0-9]|만 명|천 명|배")
nosrc = [s["id"] for s in S if not s.get("src") and any(NUMW.search(disp(l)) for l in s["lines"]) and s["visual"]["type"] not in ("titlecard", "endcard")]
print("숫자 문장 src 없음:", nosrc)

ids = [s["id"] for s in S]
chap = [i for i, s in enumerate(S) if s.get("chapter")]
sid = lambda i: S[i]["id"]
music = [{"id": "drone", "from": "s001", "to": sid(chap[0] - 1), "volume": 0.2},
         {"id": "theme", "from": sid(chap[0]), "to": sid(chap[1] - 1), "volume": 0.16},
         {"id": "analysis", "from": sid(chap[1]), "to": sid(chap[2] - 1), "volume": 0.16},
         {"id": "march", "from": sid(chap[2]), "to": sid(chap[3] - 1), "volume": 0.16},
         {"id": "tension", "from": sid(chap[3]), "to": sid(chap[4] - 1), "volume": 0.17},
         {"id": "theme", "from": sid(chap[4]), "to": sid(chap[5] - 1), "volume": 0.16},
         {"id": "somber", "from": sid(chap[5]), "to": ids[-1], "volume": 0.16}]
(HERE / "photo_pins.json").write_text(json.dumps(PINS, ensure_ascii=False, indent=1), encoding="utf-8")
chars = sum(len(say(l)) for s in S for l in s["lines"])
# target_sec: 승현 eleven_v3 실측(EP17 7,835자 = 19:36 → 초당 약 6.66자) → 미리보기 실측으로 갱신
board = {"title": "열세 척이 남았다: 명량해전", "subtitle": "배 13척의 이순신이 가장 좁고 거친 바다를 고른 이유 · 1597년",
         "lang": "ko", "sub_max": 18, "sub_ideal": 14, "voice": "0mlAtfsvMzFpppUuNWkV", "tts_model": "eleven_v3", "tempo": 1.0, "max_pause": 0.65,
         "look": "archive", "sub_style": "dark", "map_tone": "day", "card_max": 0.25,
         "tts_mode": "act", "style": 2, "sfx_policy": "doc", "bgm_rel_db": -24, "sync_limit": 0.5,
         "target_sec": round(chars / 6.66), "midrolls": MID, "land": LAND, "places": P, "views": V, "music": music, "ai_images": AI, "scenes": S}
(HERE / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
types = collections.Counter(s["visual"]["type"] for s in S)
CARD = {"text", "black", "document", "compare", "bars", "checklist", "reasons", "punch", "quotes"}
print("scenes", len(S), "chars", chars, "target", board["target_sec"], "mid", MID, "chap", [sid(i) for i in chap],
      "ai", len(AI), "pins", len(PINS), dict(types))
print("map %.0f%% · card %.0f%%" % (100 * types["map"] / len(S), 100 * sum(types[k] for k in CARD) / len(S)))
