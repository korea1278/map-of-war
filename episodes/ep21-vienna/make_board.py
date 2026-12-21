# EP21 (한국어 《격전의 세계사》) 빈 전투 (1683) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식 + DocuKit + 승현 eleven_v3 · 롱폼·후킹·말투 표준 · 자막 영구 규칙(sub_max 18 · sub_ideal 14)
# 막 번호: Act 1 = 콜드 오프닝, Act 2~7 = 본편
# 전장: 빈 북서쪽 칼렌베르크 능선(빈 숲) → 포도밭 비탈 → 빈 서쪽 오스만 진영 · 성벽(별 모양 보루)은 모식, 양군 전선·진영도 개략
# 색: 신성동맹 연합군·빈 수비군 파랑 · 폴란드군 금색 · 오스만군 빨강
# 교훈 반영: 고대 병사 실루엣(troops)은 시대가 안 맞아 쓰지 않음(EP17) · 인용 카드는 장면 clip(EP05·10) · weapon 장면은 date 비우고 다음 장면 복원(EP16) · 그림은 부정어 대신 긍정 묘사(EP17)

SUBS_EP = [
    ("천육백팔십삼년 구월 십이일 저녁 여섯 시", "1683년 9월 12일 저녁 6시"), ("천육백팔십삼년", "1683년"), ("천육백구십구년", "1699년"), ("천육백팔십오년", "1685년"),
    ("만 팔천 명", "1만 8천 명"), ("만 팔천", "1만 8천"), ("만 오천 명", "1만 5천 명"), ("만 천여 명", "1만 1천여 명"), ("십칠만", "17만"), ("십만이", "10만이"),
    ("칠만 명", "7만 명"), ("칠만의", "7만의"), ("육만 명", "6만 명"), ("이만 명", "2만 명"), ("만 명이", "1만 명이"), ("육백 명", "600명"), ("백오십 명", "150명"), ("약 삼천 명", "약 3천 명"),
    ("열두 미터", "12m"), ("육 미터", "6m"), ("삼십 킬로미터", "30km"), ("백여 문", "100여 문"), ("삼분의 일", "3분의 1"),
    ("두 시간 전", "2시간 전"), ("세 시간", "3시간"), ("백오십여 년", "150여 년"), ("천칠백여 년", "1,700여 년"), ("삼백사십여 년", "340여 년"), ("이 년 뒤", "2년 뒤"),
    ("메흐메트 사세", "메흐메트 4세"), ("레오폴트 일세", "레오폴트 1세"), ("얀 삼세", "얀 3세"),
    ("그해 오월", "그해 5월"), ("칠월 초", "7월 초"), ("칠월 십사일", "7월 14일"), ("팔월 십오일", "8월 15일"), ("구월 초", "9월 초"), ("구월 팔일", "9월 8일"), ("구월 육일", "9월 6일"),
    ("구월 칠일과 팔일", "9월 7일과 8일"), ("구월 십일일", "9월 11일"), ("구월 십이일", "9월 12일"), ("십이월 이십오일", "12월 25일"),
    ("네다섯 시", "4~5시"), ("오후 두 시", "오후 2시"), ("오후 네 시", "오후 4시"), ("오후 다섯 시", "오후 5시"), ("저녁 여섯 시", "저녁 6시"),
    ("열여덟 살", "18살"), ("세 배", "3배"),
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


LOCK = lambda p, at=0.3, text=None, on=None: dict({"k": "lock", "p": p, "text": text if text is not None else P[p][2]}, **({"on": on} if on else {"at": at}))
badge = lambda p, t, c="#111", at=0.3, dy=-70, on=None: dict({"k": "badge", "p": p, "text": t, "color": c, "dy": dy}, **({"on": on} if on else {"at": at}))
arr = lambda path, color, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": color, "width": w}, **({"on": on} if on else {"at": at}))
red_a = lambda path, at=0.3, w=1.0, on=None: arr(path, "red", at, w, on)
blue_a = lambda path, at=0.3, w=1.0, on=None: arr(path, "blue", at, w, on)
dash_r = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "red", "dash": True}, **({"on": on} if on else {"at": at}))
dash_b = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "blue", "dash": True}, **({"on": on} if on else {"at": at}))
mark = lambda p, color="red", at=0, text=None, on=None: dict({"k": "marker", "p": p, "color": color}, **({"text": text} if text else {}), **({"on": on} if on else {"at": at}))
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
PHX = lambda path, color, face, d, on=None, at=0, run=0, runOn=None, px=5, **kw: dict(
    {"k": "phalanx", "path": path, "depth": list(d), "face": face, "px": px, "color": color}, **({"on": on} if on else {"at": at}),
    **({"run": run, **({"runOn": runOn} if runOn else {"runAt": at + 0.3})} if run else {}), **kw)

# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-21)
PH = {
    "geffels": ("File:Siège de Vienne 1683.jpg", "빈 구원 전투 · 프란스 헤펠스 · 1683년 무렵 · 빈 박물관", ("빈 구원 전투", "프란스 헤펠스 · 17세기")),
    "anon": ("File:Anonym Entsatz Wien 1683.jpg", "빈의 구원 · 작자 미상 · 17세기", ("빈의 구원", "작자 미상 · 17세기")),
    "relief84": ("File:1684 Entsatz von Wien anagoria.JPG", "빈의 구원 · 1684년 그림", ("빈의 구원", "1684년 그림")),
    "brandt": ("File:Battle of Vienna (1683) by Józef Brandt.PNG", "빈 전투 · 유제프 브란트 · 1863년", ("빈 전투", "유제프 브란트 · 1863년")),
    "sobieski": ("File:Schultz John III Sobieski.jpg", "얀 3세 소비에스키 · 17세기 초상", ("얀 3세 소비에스키", "17세기 초상")),
    "matejko": ("File:Sobieski pod Wiedniem Matejko.jpg", "빈의 소비에스키 · 얀 마테이코 · 19세기", ("빈의 소비에스키", "얀 마테이코 · 19세기")),
    "armour": ("File:Polish Hussar half-armour Winged Riders.jpg", "후사르의 반갑옷 · 17세기 중엽 · 크라쿠프 국립박물관", ("후사르의 갑옷", "17세기 중엽")),
}

# ===== 좌표 (경도, 위도) — 전선·진영·성벽은 개략 =====
P = {
    "vienna": [16.373, 48.208, "빈"], "belgrade": [20.46, 44.82, "베오그라드"], "istanbul": [28.98, 41.01, "이스탄불"], "edirne": [26.56, 41.68, "에디르네"],
    "buda": [19.04, 47.50, "부다"], "gyor": [17.63, 47.68, "죄르"], "komarom": [18.12, 47.75, "코마롬"], "linz": [14.29, 48.31, "린츠"], "passau": [13.46, 48.57, "파사우"],
    "krakow": [19.94, 50.06, "크라쿠프"], "karlowitz": [19.94, 45.20, "카를로비츠"],
    "tulln": [16.055, 48.331, "툴른"], "klosterneuburg": [16.325, 48.305, "클로스터노이부르크"], "bisamberg": [16.36, 48.33, "비잠베르크"],
    "kahlen": [16.333, 48.2765, "칼렌베르크 능선"], "leopold": [16.3453, 48.2785, "오늘날 레오폴츠베르크"], "herman": [16.297, 48.271, "헤르만스코겔"],
    "nussdorf": [16.368, 48.262, "누스도르프"], "heiligen": [16.358, 48.253, "하일리겐슈타트"], "turk": [16.331, 48.2365, "튀르켄샨체"],
    "dornbach": [16.300, 48.233, "도른바흐"], "ottakring": [16.31, 48.212, "오타크링"],
    "camp": [16.348, 48.204, "대재상 막사"], "stephan": [16.3731, 48.2085, "성 슈테판 대성당"], "burg": [16.3645, 48.2062, "부르크 보루"], "loebel": [16.3608, 48.2108, "뢰벨 보루"],
}
V = {
    "europe": {"center": [21.4, 45.4], "span": 34.0}, "north": {"center": [16.6, 48.9], "span": 16.0}, "area": {"center": [16.22, 48.268], "span": 1.0},
    "field": {"center": [16.335, 48.243], "span": 0.40}, "slope": {"center": [16.346, 48.257], "span": 0.17}, "camp": {"center": [16.350, 48.212], "span": 0.11},
    "city": {"center": [16.366, 48.2085], "span": 0.05},
}
LAND = {"home": ["040", "348", "703", "203", "616", "276", "705", "191", "688", "070", "642", "100", "807", "499", "008", "300", "792", "380", "756", "498", "804", "undefined"], "foreign": []}

HRE_C = "#1f5fbf"
POL_C = "#e3a81b"
OTT_C = "#c9242c"
WALL_C = "#6b5a44"

# --- 넓은 지도 ---
OTT_ZONE = [[15.6, 45.2], [16.9, 46.3], [17.9, 47.3], [18.9, 47.9], [20.6, 48.2], [22.3, 48.0], [24.6, 47.9], [26.8, 48.3], [29.5, 47.0], [30.3, 45.6], [29.6, 43.2],
            [28.2, 41.4], [26.2, 40.3], [23.6, 38.2], [20.6, 39.4], [19.4, 41.6], [18.0, 42.6], [16.6, 43.6]]
OTT_MARCH = [[26.56, 41.68], [24.0, 42.6], [21.5, 43.9], [20.46, 44.82], [19.6, 46.2], [19.04, 47.5], [18.12, 47.75], [17.63, 47.68], [16.9, 48.0], [16.45, 48.18]]
LEOP_FLIGHT = [[16.37, 48.21], [15.3, 48.25], [14.29, 48.31], [13.8, 48.5], [13.46, 48.57]]
LEOP_BACK = [p for p in reversed(LEOP_FLIGHT)]
REFUGEE = [[16.37, 48.21], [15.6, 48.3], [14.9, 48.25]]
SOB_ROUTE = [[19.94, 50.06], [19.3, 49.6], [18.4, 49.25], [17.4, 48.95], [16.6, 48.55], [16.06, 48.36]]
BAV_ROUTE = [[12.0, 48.3], [13.6, 48.35], [15.0, 48.35], [16.0, 48.34]]
SAX_ROUTE = [[13.9, 50.7], [14.8, 49.9], [15.6, 49.1], [16.0, 48.40]]
VIZ_FLIGHT = [[16.37, 48.20], [17.63, 47.68], [19.04, 47.5], [20.46, 44.82]]
HEAD_ROUTE = [[20.46, 44.82], [24.0, 42.6], [26.56, 41.68], [28.98, 41.01]]
HUNGARY_LOST = [[16.2, 46.6], [17.2, 47.6], [18.4, 47.9], [20.5, 48.3], [22.5, 48.1], [24.4, 47.8], [25.0, 46.4], [22.8, 45.3], [21.0, 45.4], [19.3, 45.6], [18.6, 45.8], [17.0, 46.0]]

# --- 빈 숲 일대 ---
TULLN_N = [[16.045, 48.365], [16.055, 48.331]]
WOODS_ROUTE = [[16.055, 48.331], [16.12, 48.31], [16.20, 48.295], [16.26, 48.288], [16.31, 48.28], [16.333, 48.2765]]
WOODS_S = [[16.06, 48.32], [16.10, 48.25], [16.20, 48.20], [16.30, 48.19]]   # 남쪽으로 돌아가는 평지 길 (모식)
KULC = [[16.373, 48.208], [16.39, 48.235], [16.41, 48.265], [16.43, 48.29]]
THOK = [[16.48, 48.37], [16.40, 48.34]]
LOR_N = [[16.40, 48.25], [16.45, 48.32]]

# --- 칼렌베르크~빈 (field·slope) : 전선·진영은 개략 ---
R_LEFT = [[16.333, 48.268], [16.352, 48.274]]     # 9.11 왼쪽 날개 (로렌·황제군·작센)
R_CENT = [[16.300, 48.262], [16.328, 48.267]]     # 가운데 (바이에른·프랑켄·슈바벤)
R_POL = [[16.268, 48.246], [16.296, 48.258]]      # 오른쪽 날개 (폴란드)
O_LEFT = [[16.300, 48.221], [16.327, 48.236]]     # 오스만 야전 전선 서쪽 (폴란드 맞은편)
O_RIGHT = [[16.330, 48.238], [16.365, 48.255]]    # 오스만 야전 전선 동쪽 (누스도르프 쪽)
L_ADV = [[16.345, 48.270], [16.357, 48.262], [16.362, 48.252]]
POL_OUT = [[16.276, 48.250], [16.292, 48.240]]
PROBE = [[16.292, 48.240], [16.304, 48.230], [16.312, 48.226]]
PROBE_BACK = [[16.312, 48.226], [16.300, 48.234], [16.290, 48.241]]
TURK_ATT = [[16.318, 48.258], [16.326, 48.246], [16.331, 48.238]]
CHARGE1 = [[16.285, 48.248], [16.305, 48.232], [16.325, 48.218], [16.343, 48.207]]
CHARGE2 = [[16.300, 48.255], [16.318, 48.240], [16.336, 48.224], [16.350, 48.210]]
CHARGE3 = [[16.320, 48.262], [16.335, 48.247], [16.350, 48.230]]
OTT_TURN = [[16.355, 48.212], [16.345, 48.228], [16.335, 48.240]]
VIZ_RUN = [[16.348, 48.204], [16.380, 48.193], [16.420, 48.182], [16.47, 48.17]]

# --- 빈 성벽 (별 모양 보루 · 모식) ---
CC = [16.3695, 48.2085]


def star(rx, ry, n=12, k=0.82, rot=0.0):
    pts = []
    for i in range(2 * n):
        a = math.pi * i / n + rot
        r = 1.0 if i % 2 == 0 else k
        pts.append([round(CC[0] + rx * r * math.cos(a), 5), round(CC[1] + ry * r * math.sin(a), 5)])
    return pts


def crescent(r0, r1, a0=60, a1=300, n=24):
    out = [[CC[0] + 0.0105 * r1 * math.cos(math.radians(a0 + (a1 - a0) * i / n)), CC[1] + 0.0058 * r1 * math.sin(math.radians(a0 + (a1 - a0) * i / n))] for i in range(n + 1)]
    inn = [[CC[0] + 0.0105 * r0 * math.cos(math.radians(a1 - (a1 - a0) * i / n)), CC[1] + 0.0058 * r0 * math.sin(math.radians(a1 - (a1 - a0) * i / n))] for i in range(n + 1)]
    return [[round(x, 5), round(y, 5)] for x, y in out + inn]


WALLS = star(0.0105, 0.0058)
GLACIS = star(0.0135, 0.0076, k=0.9)
RAVELIN = [[16.3585, 48.2072], [16.3570, 48.2085], [16.3586, 48.2098], [16.3600, 48.2085]]
CAMPZ = crescent(1.9, 3.3)
TR1 = [[16.349, 48.2035], [16.3525, 48.2052], [16.3512, 48.2068], [16.3552, 48.2075], [16.3578, 48.2068], [16.3612, 48.2063]]
TR2 = [[16.349, 48.2128], [16.3528, 48.2118], [16.3518, 48.2105], [16.3556, 48.2100], [16.3588, 48.2104]]
TR3 = [[16.3545, 48.2022], [16.3568, 48.2040], [16.3592, 48.2045], [16.3615, 48.2055]]
FLANK = [[[16.3655, 48.2040], [16.3605, 48.2080]], [[16.3600, 48.2128], [16.3602, 48.2088]]]
SORTIE = [[16.3620, 48.2082], [16.3585, 48.2080], [16.3550, 48.2075]]
BREACH = [16.3628, 48.2072]
WALLS_Z = lambda at=0: [dict(zone(GLACIS, None, at, None, "#cdbb95"), op=0.35), dict(zone(WALLS, None, at, None, WALL_C), op=0.75)]
TRENCH = lambda at=0, on=None: [line(TR1, at, OTT_C, on), line(TR2, at, OTT_C, on), line(TR3, at, OTT_C, on)]
CAMP_Z = lambda at=0, on=None, t=None: dict(zone(CAMPZ, t, at, on, OTT_C), op=0.33)

LEG = [{"icon": "ally", "text": "신성동맹 연합군 · 빈 수비군", "color": HRE_C}, {"icon": "ally", "text": "폴란드군", "color": POL_C}, {"icon": "enemy", "text": "오스만군", "color": OTT_C}]
LEG_W = [{"icon": "ally", "text": "합스부르크 · 연합군", "color": HRE_C}, {"icon": "enemy", "text": "오스만 제국 · 개략", "color": OTT_C}]
LEG_F = LEG + [{"icon": "line", "text": "전선·진영·성벽은 개략", "color": WALL_C}]

POLF = lambda at=0, on=None, run=0, runOn=None, px=6: PHX(R_POL, POL_C, 1, (3, 4, 4, 3), on, at, run, runOn, px=px)
LEFTF = lambda at=0, on=None, px=6: PHX(R_LEFT, HRE_C, 1, (3, 3, 3), on, at, px=px)
CENTF = lambda at=0, on=None, px=6: PHX(R_CENT, HRE_C, 1, (3, 3, 3), on, at, px=px)
OTTF = lambda at=0, on=None, px=6: [PHX(O_LEFT, OTT_C, -1, (3, 4, 4, 3), on, at, px=px), PHX(O_RIGHT, OTT_C, -1, (3, 3, 4, 3), on, at, px=px)]


def mv(view, base, leg, scale, dem=False, tilt=0):
    def f(n, items, flight=None, vil=True, **kw):
        vis = {k: kw.pop(k) for k in ("counters", "tone", "stamp", "hud", "flightDur") if k in kw}
        if flight:
            vis["flight"] = flight
        sc(n, m(flight[0] if flight else view, view, (base() if vil else []) + items, tilt=tilt, **({"demSea": True} if dem else {}), **vis), legend=leg, scale=scale, **kw)
    return f


EUROPE = mv("europe", lambda: [], LEG_W, "300 km")
NORTH = mv("north", lambda: [], LEG_W, "100 km")
AREA = mv("area", lambda: [], LEG, "5 km", False, 4)
FIELD = mv("field", lambda: [], LEG_F, "1 km", False, 6)
SLOPE = mv("slope", lambda: [], LEG_F, "500 m", False, 8)
CAMP = mv("camp", lambda: WALLS_Z(), LEG_F, "500 m", False, 6)
CITY = mv("city", lambda: WALLS_Z(), LEG_F, "200 m", False, 6)
A = lambda n, img, title, sub=None, date=None, vis=None, **kw: sc(n, ai(img, lower={**({"date": date} if date else {}), "title": title, **({"sub": sub} if sub else {})}, **(vis or {})), label="재연 일러스트", **kw)
PHO = lambda n, key, text=None, on=None, pos="50% 40%", vis=None, my=0.12, **kw: sc(n, ph(key, pos=pos, marks=[mk(text, 0.5, my, on)] if text else None, **(vis or {})), label=plabel(key), **kw)
QUESTION = "함락 직전의 빈을 구한 것은\n왜 성벽이 아니라\n등 뒤 언덕의 기병이었을까"
MID = []

# ===== 제1막 · 콜드 오프닝 =====
FIELD(2, [POLF(on="기병들이"), LEFTF(on="기병들이"), CENTF(on="기병들이"), LOCK("kahlen", on="언덕"), LOCK("vienna", on="빈")], flight=["europe", "area", "field"], flightDur=5.0, hud=True,
      date="1683. 9. 12", clock="저녁 6시 무렵", hook={"hud": [HUD("1683년 9월 12일", "빈 북쪽 · 칼렌베르크", "저녁 6시 무렵", on="오스트리아")]}, sfx=SW(0) + PING(2.6), src=[1, 3])
A(2, "hussars_ridge", "언덕 위의 날개", "폴란드 기병", hook={"hud": [HUD("1만 8천", "언덕 위의 기병", on="만 팔천")]}, src=[1, 4])
NORTH(2, [LOCK("vienna", 0), dash_b(LEOP_FLIGHT, on="떠났습니다"), LOCK("passau", on="떠났습니다", text="파사우 · 황제")], hook={"hud": [HUD("두 달 전", "황제는 빈을 떠났다", on="황제는")]}, src=[1])
A(1, "breach_wall", "열두 미터의 틈", "빈 성벽", hook={"hud": [HUD("12m", "땅굴이 연 성벽의 틈", color=OTT_C, on="열두")]}, src=[1])
FIELD(1, OTTF() + [POLF(0), arr(PROBE, POL_C, on="첫", w=0.8), clash([16.312, 48.226], on="막혀", size=0.8)], hook={"hud": [HUD("첫 돌격", "막혀서 되돌아오다", color=OTT_C, on="첫")]}, src=[1, 3])
sc(2, black("날개 소리에 적이 달아났다?", "확실한 기록은 없다"), hook={"neg": {"text": "날개 소리에 적이 달아났다", "on": "흔히들", "xOn": "확실한"}}, src=[10, 11])
A(1, "camp_flight", "텅 빈 진영", "세 시간 뒤", src=[1])
FIELD(1, [LOCK("kahlen", 0, "칼렌베르크"), LOCK("vienna", 0, "빈")], hook={"question": {"text": QUESTION, "at": 0.02}}, src=[1])
sc(1, {"type": "titlecard", "title": "날개가 내려왔다", "sub": "빈 전투 · 1683년", "at": 0, "q": pin("geffels")}, flash=True)
next_act()

# ===== 제2막 · 황제가 떠난 도시 =====
EUROPE(1, [], pauseBefore=0.5, chapter={"num": "제2막", "title": "황제가 떠난 도시"}, date="1683", clock="", sfx=SW(0), src=[1])
EUROPE(2, [dict(zone(OTT_ZONE, "오스만 제국 · 개략", 0, "오스만", OTT_C), op=0.3), LOCK("buda", on="헝가리")], src=[1])
EUROPE(1, [dict(zone(OTT_ZONE, None, 0, None, OTT_C), op=0.3), LOCK("vienna", on="빈이")])
EUROPE(1, [dict(zone(OTT_ZONE, None, 0, None, OTT_C), op=0.3), LOCK("vienna", 0), badge("vienna", "1529 · 첫 포위", OTT_C, on="술레이만", dy=-70)], src=[1])
A(2, "grand_vizier", "대재상 카라 무스타파", "술탄을 대신한 사람", src=[1])
EUROPE(2, [LOCK("belgrade", on="베오그라드에서"), ring("belgrade", 60, None, OTT_C, on="열병했습니다")], date="1683. 5", src=[6])
EUROPE(2, [LOCK("belgrade", 0), LOCK("edirne", 0)], counters=[cnt(10, "만 명", "오스만 대군 · 이상", on="십만이"), cnt(17, "만 명", "출정 때 · 막사 문서", on="십칠만")], src=[1, 6])
EUROPE(2, [red_a(OTT_MARCH, on="지나쳐", w=1.1), LOCK("komarom", on="요새들을", text="죄르·코마롬 요새 · 지나침"), LOCK("vienna", on="빈으로")], src=[3])
A(2, "ottoman_march", "곧장 빈으로", "오스만 대군의 행군", src=[3])
NORTH(1, [LOCK("vienna", 0.1), ring("vienna", 25, None, "#ffd400", on="난리가")])
NORTH(2, [LOCK("vienna", 0), dash_b(LEOP_FLIGHT, on="떠납니다"), LOCK("linz", on="린츠를"), LOCK("passau", on="파사우까지")], date="1683. 7 초", src=[1])
NORTH(2, [LOCK("vienna", 0), arr(REFUGEE, "#6b6b6b", on="귀족들도", w=0.9)], counters=[cnt(6, "만 명", "빈을 빠져나간 사람 · 약", on="육만")], src=[1, 7])
A(2, "refugees_road", "황제가 떠났다", "남겨진 시민들", src=[1])
AREA(2, [LOCK("vienna", 0), dash_b(LOR_N, on="물러납니다")], counters=[cnt(2, "만 명", "로렌 공작의 야전군", on="이만")], src=[1])
CITY(2, [LOCK("stephan", 0.1, "빈")], counters=[cnt(11000, "명", "남은 병사 · 여", on="만 천여", fmt="comma")], src=[1, 3])
CITY(1, [ring(CC, 0.9, "별 모양 보루", "#ffd400", on="성벽을")])
CITY(2, [LOCK("burg", on="보루들로", text="보루"), dict(zone(RAVELIN, "반달 요새", 0, "반달", "#9a8462"), op=0.8)], src=[4])
CITY(1, [line(p, 0.1, "#ffd400", on="옆에서") for p in FLANK])
CAMP(1, [CAMP_Z(on="도착합니다"), badge([16.333, 48.209], "오스만 진영", OTT_C, on="도착합니다", dy=0)], date="1683. 7. 14", src=[1, 2])
A(1, "tents_crescent", "초승달처럼", "성탑에서 본 천막", src=[3])
sc(2, doc("카라 무스타파의 항복 요구", ["도시를 넘기면", "목숨과 재산을 지켜 준다"], "항복 요구", "1683년 7월 14일 · 관례적 요구 요지"), src=[1])
CITY(1, [LOCK("stephan", 0, "빈")], clip=CLIP("슈타렘베르크의 대답 · 전해지는 말", "올 테면 와라\n[[마지막 피 한 방울]]까지 싸우겠다", on="올", pos="right"), src=[3])
CAMP(1, [CAMP_Z(0), ring(CC, 1.6, "두 달의 포위", OTT_C, on="포위가")], src=[1])
next_act()

# ===== 제3막 · 땅 밑의 전쟁 =====
CAMP(1, [CAMP_Z(0)], pauseBefore=0.5, chapter={"num": "제3막", "title": "땅 밑의 전쟁"}, date="1683. 7~8", sfx=SW(0))
sc(2, weapon([{"kind": "cannon", "x": 0.3 + 0.2 * i, "y": 0.64, "w": 300, "at": 0.15 * i} for i in range(3)], title="오스만군의 대포", sub="큰 공성포는 없었다", bg="blueprint"), src=[4])
sc(1, cmp("오스만군", "대포 112문", "빈 수비군", "300문 이상", "red", "blue"), src=[1, 4])
CITY(2, TRENCH(on="땅굴이었죠"), src=[4])
A(3, "sappers_tunnel", "땅 밑의 길", "화약을 채운 땅굴", src=[4])
CITY(1, TRENCH(0) + [LOCK("burg", on="부르크"), LOCK("loebel", on="뢰벨")], src=[3, 4])
A(2, "countermine", "맞불 땅굴", "빈 수비군", src=[4])
CITY(2, TRENCH(0) + [blue_a(SORTIE, on="뛰쳐나가", w=0.8), clash([16.3555, 48.2075], on="덮쳤죠", size=0.7)], date="1683. 8", src=[3, 4])
sc(1, doc("슈타렘베르크의 명령", ["보초를 서다 잠든 병사는", "총살한다"], "엄명", "전해지는 명령 요지 · 재구성"), src=[1])
A(2, "sickness_street", "무너진 거리", "포위된 빈", src=[3])
CITY(1, TRENCH(0) + [badge(CC, "식량·화약 바닥", "#111", on="바닥을", dy=-70)], src=[3])
A(2, "wall_night", "이번이 마지막일까", "성벽 위의 밤", vis={"tone": "night"})
CITY(2, TRENCH(0) + [clash(BREACH, on="틈이", size=1.1), badge(BREACH, "성벽의 틈 · 약 12m", OTT_C, on="열두", dy=-70)], counters=[cnt(12, "m", "벌어진 틈 · 남짓", on="열두")], date="1683. 9 초", sfx=FAR(0.3), src=[1])
CITY(1, TRENCH(0) + [badge(CC, "싸울 수 있는 병사 · 3분의 1", HRE_C, on="삼분의", dy=-70)], src=[3, 4])
CITY(2, TRENCH(0) + [dict(zone(RAVELIN, "빼앗긴 반달 요새", 0, "반달", OTT_C), op=0.85), line(WALLS + [WALLS[0]], 0.3, "#ffd400", on="마지막")], date="1683. 9. 8", src=[1])
sc(2, punch("왜 총공격을 하지 않았을까?"))
CAMP(3, [CAMP_Z(0), LOCK("camp", 0.1), badge("camp", "약탈 = 병사의 몫", "#111", on="약탈하는", dy=75), badge(CC, "항복 = 대재상의 몫", OTT_C, on="항복을", dy=-70)], src=[1])
A(2, "vizier_waiting", "조금만 더 기다리면", "대재상의 막사")
CITY(1, TRENCH(0) + [badge(CC, "시간은 빈의 편", HRE_C, on="시간이", dy=-70)])
A(2, "messenger", "적진을 뚫은 사내", "쿨치츠키", vis={"tone": "night"}, src=[18])
AREA(1, [LOCK("vienna", 0), dash_b(KULC, on="뚫고"), badge([16.43, 48.29], "로렌 공작에게", HRE_C, on="로렌", dy=60)], tone="night", src=[1, 18])
A(3, "cathedral_tower", "탑 위의 파수꾼", "성 슈테판 대성당", src=[4])
next_act()

# ===== 제4막 · 언덕 너머의 구원군 =====
MID.append(nid())
NORTH(1, [LOCK("vienna", 0.1)], pauseBefore=0.5, chapter={"num": "제4막", "title": "언덕 너머의 구원군"}, date="1683. 8~9", sfx=SW(0))
NORTH(2, [LOCK("krakow", on="폴란드"), LOCK("vienna", 0), badge([18.2, 49.2], "서로 돕기로 · 바르샤바 조약", "#111", on="서로", dy=0)], date="1683 · 봄", src=[1])
PHO(2, "sobieski", "얀 3세 소비에스키", "소비에스키였습니다", pos="50% 18%", my=0.80, src=[1])
NORTH(1, [LOCK("krakow", 0), blue_a(SOB_ROUTE, on="크라쿠프를", w=1.1)], date="1683. 8. 15", src=[1])
NORTH(2, [LOCK("vienna", 0), blue_a(BAV_ROUTE, on="바이에른과", w=0.9), blue_a(SAX_ROUTE, on="작센", w=0.9), badge([12.6, 48.5], "바이에른", HRE_C, on="바이에른과", dy=-60), badge([14.2, 50.3], "작센", HRE_C, on="작센", dy=-60)], src=[1, 3])
AREA(1, [LOCK("bisamberg", on="헝가리"), red_a(THOK, on="반란군을", w=0.8), clash([16.40, 48.34], on="물리쳐", size=0.8)], date="1683. 8", src=[1])
AREA(2, [LOCK("tulln", on="툴른에"), LOCK("vienna", 0)], counters=[cnt(7, "만 명", "구원군 · 안팎", on="칠만")], date="1683. 9 초", src=[1, 3])
A(3, "council_tent", "누가 지휘할 것인가", "연합군 지휘부", src=[1])
AREA(2, [LOCK("tulln", 0), LOCK("vienna", 0), line([[16.055, 48.331], [16.37, 48.21]], 0.2, "#ffd400", on="삼십")], counters=[cnt(30, "km", "툴른~빈 · 남짓", on="삼십")], src=[1])
AREA(3, [LOCK("tulln", 0), arr(WOODS_S, "#6b6b6b", on="평지로", w=0.8), blue_a(WOODS_ROUTE, on="가로지르자고", w=1.1), LOCK("kahlen", on="칼렌베르크")], src=[3])
FIELD(1, [LOCK("kahlen", 0, "칼렌베르크"), CAMP_Z(0.2), LOCK("vienna", 0.3), line([[16.333, 48.2765], [16.36, 48.215]], 0.4, "#ffd400")])
A(3, "forest_cannon", "험한 숲길", "대포를 끌고", src=[3])
AREA(1, [LOCK("vienna", 0), CAMP_Z(0), badge("vienna", "오스만군은?", OTT_C, on="무엇을", dy=75)])
AREA(2, [LOCK("tulln", 0), arr(TULLN_N, POL_C, on="건넙니다", w=1.0), badge([16.05, 48.36], "배다리", POL_C, on="배다리를", dy=70)], date="1683. 9. 6", src=[1])
A(1, "pontoon_bridge", "강을 건너는 군대", "툴른의 배다리", src=[1])
AREA(3, [LOCK("tulln", 0), badge([16.12, 48.27], "크림 타타르 기병", OTT_C, on="타타르", dy=0), mark([16.055, 48.331], "red", text="공격 없음", on="공격하지")], src=[1])
AREA(2, [LOCK("vienna", 0), blue_a(WOODS_ROUTE, 0.1, 1.0), badge([16.22, 48.30], "지키지 않은 숲길", "#111", on="길목들을", dy=-60), ring("vienna", 3, "성벽만", OTT_C, on="성벽만")], src=[6])
A(2, "signal_fires", "언덕 위의 불빛", "구원군이 왔다", date="1683년 9월 7~8일 밤", vis={"tone": "night"}, src=[3, 4])
FIELD(1, [LOCK("vienna", 0), mark("kahlen", "red", text="불빛", at=0.2), mark("leopold", "red", at=0.4)], tone="night", src=[3])
FIELD(2, [LEFTF(on="올라섭니다"), CENTF(on="올라섭니다"), POLF(on="올라섭니다"), LOCK("kahlen", 0.2), LOCK("leopold", on="레오폴츠베르크")], date="1683. 9. 11", src=[1, 16])
FIELD(2, [LEFTF(0), CENTF(0), POLF(0), CAMP_Z(0), ring(CC, 0.8, "성벽", OTT_C, on="성벽이"), badge("kahlen", "등 뒤의 구원군", HRE_C, on="등", dy=-70)], src=[1])
sc(1, punch("둘 다 잡는다"))
FIELD(2, [LEFTF(0), CENTF(0), POLF(0), CAMP_Z(0), badge(CC, "참호에 남은 병력", OTT_C, on="참호에", dy=-70), red_a(OTT_TURN, on="돌려세워", w=1.0)],
      counters=[cnt(15000, "명", "참호에 남긴 병력 · 가량", on="만 오천", fmt="comma")], src=[3, 4])
A(2, "ottoman_council", "꺾이지 않은 뜻", "오스만 지휘부", src=[3])
FIELD(1, [LEFTF(0), CENTF(0), POLF(0), CAMP_Z(0)] + OTTF(on="갈라진"), src=[3])
next_act()

# ===== 제5막 · 막혀 버린 첫 돌격 =====
MID.append(nid())
FIELD(1, [LEFTF(0), CENTF(0), POLF(0)] + OTTF(0), pauseBefore=0.5, chapter={"num": "제5막", "title": "막혀 버린 첫 돌격"}, date="1683. 9. 12", clock="새벽 4~5시", sfx=SW(0) + FAR(0.6), src=[1, 3])
FIELD(2, [LEFTF(0), CENTF(0), POLF(0)] + OTTF(0) + [red_a([[16.352, 48.252], [16.345, 48.266]], on="왼쪽", w=1.0)], src=[1, 3])
SLOPE(2, [LEFTF(0, px=8), blue_a(L_ADV, on="맞받아칩니다", w=1.1), LOCK("nussdorf", on="누스도르프와"), LOCK("heiligen", on="하일리겐슈타트")], src=[1, 3])
SLOPE(1, [LOCK("kahlen", 0.1)])
A(2, "vineyard_terrain", "계단 같은 비탈", "포도밭과 돌담", src=[3])
SLOPE(1, [mark([16.352 + 0.004 * i, 48.258 - 0.003 * i], "red", at=0.15 * i) for i in range(4)] + [badge([16.356, 48.255], "돌담마다 숨은 병사", OTT_C, on="돌담과", dy=-70)], src=[3])
A(2, "vineyard_fight", "담장 하나 골짜기 하나", "치열한 비탈 싸움", src=[3])
SLOPE(2, [blue_a(L_ADV, 0.1, 1.1), clash([16.360, 48.250], on="무너뜨립니다", size=0.9), ring([16.360, 48.250], 0.4, "멈춤", "#ffd400", on="멈춰")], clock="정오", src=[1, 3])
FIELD(2, [LEFTF(0), CENTF(0)] + OTTF(0) + [ring([16.285, 48.248], 0.6, "폴란드군은?", POL_C, on="폴란드군이")], src=[3])
A(2, "polish_forest", "가장 험한 길", "숲을 헤쳐 나오는 폴란드군", src=[3])
FIELD(2, [LEFTF(0), CENTF(0)] + OTTF(0) + [POLF(on="모습을"), arr(POL_OUT, POL_C, on="보병과", w=0.9)], clock="오후 2시", src=[3])
FIELD(3, [LEFTF(0), CENTF(0), POLF(0)] + OTTF(0) + [arr(PROBE, POL_C, on="내보내죠", w=0.8)], counters=[cnt(150, "명", "정찰 돌격 · 안팎", on="백오십")], clock="오후 4시", src=[1, 3])
A(3, "hussar_probe", "첫 돌격", "백오십 명의 날개 기병", src=[3])
FIELD(2, [LEFTF(0), CENTF(0), POLF(0)] + OTTF(0) + [arr(PROBE_BACK, POL_C, on="뒤이어", w=0.8), clash([16.312, 48.226], on="뛰어든", size=0.9), badge([16.312, 48.226], "포토츠키 전사", POL_C, on="포토츠키는", dy=-70)], src=[3])
sc(1, punch("첫 돌격은 막혔다", "전설의 날개 기병도"))
A(2, "ottoman_soldiers", "별것 아니다?", "오스만 진영")
FIELD(2, [LEFTF(0), CENTF(0), POLF(0)] + OTTF(0) + [mark([16.312, 48.226], "red", text="단단한 곳", on="단단하고"), mark([16.322, 48.234], "#ffd400", text="약한 곳", on="약한지")], src=[3])
FIELD(2, [LEFTF(0), CENTF(0), POLF(0)] + OTTF(0) + [blue_a(TURK_ATT, on="튀르켄샨체로", w=1.0), LOCK("turk", on="튀르켄샨체로"), red_a([[16.355, 48.252], [16.338, 48.240]], on="빼내", w=0.8)], clock="오후 5시", src=[3])
FIELD(1, [LEFTF(0), CENTF(0), POLF(0)] + OTTF(0) + [mark([16.306 + 0.012 * i, 48.225 + 0.007 * i], "#ffd400", at=0.2 * i) for i in range(4)], src=[3])
FIELD(1, [LEFTF(0), CENTF(0), POLF(0)] + OTTF(0) + [badge([16.33, 48.232], "새벽부터 싸운 전선", OTT_C, on="지칠", dy=60)], src=[1, 3])
next_act()

# ===== 제6막 · 만 팔천 기병의 저녁 =====
MID.append(nid())
FIELD(1, [LEFTF(0), CENTF(0), POLF(0)] + OTTF(0), pauseBefore=0.5, chapter={"num": "제6막", "title": "만 팔천 기병의 저녁"}, clock="저녁 6시 무렵", sfx=SW(0), src=[1])
A(3, "sobieski_watch", "지금이다", "소비에스키", src=[1])
FIELD(2, [LEFTF(0), CENTF(0), POLF(0, px=9)] + OTTF(0) + [badge("kahlen", "기병 총돌격", POL_C, on="돌격", dy=-70)], counters=[cnt(18000, "명", "돌격한 기병 · 약", on="만 팔천", fmt="comma")], src=[1, 4])
FIELD(2, [LEFTF(0), CENTF(0), POLF(0, px=9), ring([16.282, 48.252], 0.7, "날개 기병 · 약 3천", POL_C, on="날개를")] + OTTF(0), counters=[cnt(3000, "명", "폴란드 중기병 · 약", on="삼천", fmt="comma")], src=[1, 8])
PHO(3, "armour", "후사르의 갑옷", "무기를", pos="50% 45%", my=0.12, src=[11])
sc(1, cmp("날개 기병의 창", "6m 안팎", "보병의 장창", "약 5m", "blue", "red"), src=[11])
A(2, "hussar_wedge", "한 덩어리의 벽", "부딪치기 직전", src=[11])
PHO(2, "matejko", "예수 마리아 구하소서", "예수", pos="50% 30%", my=0.80, src=[3])
FIELD(2, [LEFTF(0), CENTF(0), POLF(0, run=60, runOn="내려가기")] + OTTF(0) + [swarm(CHARGE1, POL_C, 140, 2.2, on="내려가기"), swarm(CHARGE2, HRE_C, 110, 2.2, on="빨라지죠")], sfx=FAR(0.2), src=[1, 3])
FIELD(2, OTTF(0) + [swarm(CHARGE1, POL_C, 140, 1.6, at=0), swarm(CHARGE2, HRE_C, 110, 1.6, at=0), clash([16.312, 48.228], on="꽂힙니다", size=1.2), clash([16.335, 48.242], on="꽂힙니다", size=1.0), clash([16.322, 48.235], on="버티지", size=1.1)], src=[1, 3])
A(2, "charge_downhill", "언덕을 내려오는 기병", "1683년 9월 12일 저녁", src=[1, 5])
CAMP(1, [CAMP_Z(0), swarm(CHARGE1[1:], POL_C, 150, 1.8, on="쏟아져"), swarm(CHARGE3, HRE_C, 110, 1.8, on="쏟아져")], src=[3])
CAMP(2, [CAMP_Z(0), LOCK("camp", on="깃발을"), dash_r(VIZ_RUN, on="달아났죠"), badge("camp", "깃발과 금고만 챙겨", OTT_C, on="금고만", dy=75)], src=[1, 3])
CITY(3, TRENCH(0) + [blue_a(SORTIE, on="성문을", w=1.0), dict(zone([[16.3480, 48.2010], [16.3530, 48.2015], [16.3540, 48.2100], [16.3485, 48.2130]], "갇힌 참호", 0, "갇혀", OTT_C), op=0.55), badge([16.3505, 48.2070], "덫이 된 참호", "#111", on="덫이", dy=-70)], src=[3])
PHO(2, "geffels", "돌격이 끝난 전장", "세 시간도", pos="50% 50%", my=0.12, src=[1, 3])
CAMP(1, [dict(zone(CAMPZ, "남겨진 진영", 0, "천막과", "#8a7a5a"), op=0.45)], src=[1])
A(2, "sobieski_letter", "대재상의 막사에서", "왕비에게 쓴 편지", src=[1])
sc(3, doc("소비에스키가 교황에게", ["우리는 왔고 보았으며", "하느님이 이기셨다"], "승전 보고", "전해지는 편지 문구 · 요지"), src=[1, 6])
A(2, "city_entry", "구원자를 맞는 빈", "1683년 9월 13일", src=[3])
NORTH(1, [LOCK("vienna", 0), dash_b(LEOP_BACK, on="돌아온"), LOCK("passau", 0, "파사우")], src=[3])
next_act()

# ===== 제7막 · 날개는 울었을까 =====
EUROPE(1, [LOCK("vienna", 0), dash_r(VIZ_FLIGHT, on="쓸쓸했습니다")], pauseBefore=0.5, chapter={"num": "제7막", "title": "날개는 울었을까"}, date="1683. 9~12", clock="", sfx=SW(0), src=[1, 3])
A(1, "lonely_fortress", "쓸쓸한 끝", "겨울의 베오그라드", src=[3])
EUROPE(2, [LOCK("belgrade", on="베오그라드에서"), dash_r(HEAD_ROUTE, on="이스탄불로"), LOCK("istanbul", on="이스탄불로")], date="1683. 12. 25", src=[1, 3])
CITY(1, [LOCK("stephan", 0, "빈"), badge(CC, "슈타렘베르크 · 원수로", HRE_C, on="원수", dy=75)], src=[3])
EUROPE(3, [dict(zone(OTT_ZONE, None, 0, None, OTT_C), op=0.25), dict(zone(HUNGARY_LOST, None, 0, "헝가리", HRE_C), op=0.4), badge([21.6, 47.6], "헝가리 대부분을 내주다", HRE_C, on="헝가리", dy=0), LOCK("karlowitz", on="카를로비츠")], date="1699", src=[1])
sc(1, punch("팽창이 멈춘 곳", "빈 · 1683"))
FIELD(2, [LOCK("kahlen", 0.1, "칼렌베르크"), LOCK("vienna", 0.1)], hook={"question": {"text": QUESTION, "at": 0.3}}, date="1683. 9. 12", src=[1])
FIELD(2, [CAMP_Z(0), ring(CC, 0.8, "눈앞의 성벽", OTT_C, on="성벽만")], src=[6])
FIELD(2, [CAMP_Z(0), badge([16.25, 48.27], "비어 있던 숲과 언덕", "#111", on="텅", dy=-60), LEFTF(on="올라섰습니다"), CENTF(on="올라섰습니다"), POLF(on="올라섰습니다")], src=[1, 6])
FIELD(2, OTTF(0) + [blue_a(L_ADV, on="보병이", w=1.0), swarm(CHARGE1, POL_C, 140, 2.0, on="망치였던"), badge("kahlen", "마지막 망치", POL_C, on="망치였던", dy=-70)], src=[1, 3])
A(2, "wings_detail", "날개는 울었을까", "후사르의 날개", src=[9, 10])
PHO(3, "brandt", "날개의 쓰임 · 지금도 의견이 갈린다", "의견이", pos="50% 45%", my=0.12, src=[10, 11])
A(3, "coffee", "커피콩 자루의 전설", "빈의 커피하우스", src=[12, 13])
sc(1, doc("빈의 첫 커피하우스", ["연 사람 · 디오다토", "때 · 1685년", "쿨치츠키 이야기는 전설"], "기록", "빈 시 소개 요지"), src=[12, 13])
A(1, "croissant", "크루아상의 전설", "확인되지 않은 이야기", src=[14, 15])
PHO(2, "relief84", "성벽 틈을 지킨 사람들", "평범한", pos="50% 50%", my=0.12, src=[1])
A(2, "kahlenberg_today", "오늘의 칼렌베르크", "빈과 도나우강", src=[17])
FIELD(1, [LOCK("kahlen", 0.1, "칼렌베르크"), LOCK("vienna", 0.1)], date="")
sc(1, cmp("마지막에 내려온", "날개 기병", "두 달을 버틴", "성 안의 사람들", "red", "blue"))
A(2, "sunset_city", "빈의 저녁")
sc(2, {"type": "endcard", "title": "빈의 성벽과 언덕에 잠든 모든 이들을 기억하며", "q": pin("anon")}, tail=1.0)
assert CUR["i"] == len(ACTS[CUR["act"]]) and CUR["act"] == len(ACTS) - 1, CUR


# 무기 화면 제목이 왼쪽 위 날짜 판과 겹치지 않게: 그 장면만 날짜를 비우고 다음 장면에서 복원 (EP16 교훈)
_cur = {"date": None, "clock": None}
for _i, _s in enumerate(S):
    for _k in ("date", "clock"):
        if _k in _s and _s["visual"]["type"] != "weapon":
            _cur[_k] = _s[_k]
    if _s["visual"]["type"] == "weapon":
        _s["date"], _s["clock"] = "", ""
        if _i + 1 < len(S):
            for _k in ("date", "clock"):
                if _cur[_k] and _k not in S[_i + 1]:
                    S[_i + 1][_k] = _cur[_k]

# ===== 그림 프롬프트 (부정어 대신 긍정 묘사 — EP17 교훈) =====
RE = "Cinematic photorealistic historical reenactment, late summer 1683 near Vienna, natural film color, 35mm documentary still, "
HUS = "Polish winged hussar cavalrymen in steel half-armour and leopard-skin cloaks with tall curved wooden frames of eagle feathers rising from their backs, holding very long plain wooden lances"
OTT = "Ottoman soldiers in long red and blue coats and white turbans"
VIZ = "a stout Ottoman grand vizier in a tall white turban and a fur-lined dark green robe"
END = ", people seen from behind or at a distance, calm restrained scene, plain undecorated banners, plain empty sky, clean image without any writing or symbols."
AI = {
    "hussars_ridge": RE + "sunset on a wooded hilltop, a long line of " + HUS + " sitting on horses, looking down at a distant walled city and a river valley, golden backlight, seen from behind" + END,
    "breach_wall": RE + "a large ragged gap blasted through a tall brick fortress wall, piles of rubble and dust, smoke drifting, a few tired defenders with muskets on the rubble" + END,
    "camp_flight": RE + "dusk, an abandoned huge camp of colourful Ottoman tents with fallen poles, scattered cannons and loose camels, smoke on the horizon" + END,
    "grand_vizier": RE + VIZ + " standing inside a large ornate silk tent with carpets and lanterns, studying a hand-drawn map on a low table, seen from behind" + END,
    "ottoman_march": RE + "a vast Ottoman army column with " + OTT + ", horsemen and ox-drawn wagons marching along a dusty road beside a wide river under a hot summer sky, seen from a hill far away" + END,
    "refugees_road": RE + "crowds of townspeople with handcarts and horse carriages leaving a walled baroque city along a river road in summer, a few worried people left behind at the gate, seen from behind" + END,
    "tents_crescent": RE + "view from a high stone tower over a city wall, thousands of colourful tents spread in a huge curved arc across the fields around the city, hazy summer light" + END,
    "sappers_tunnel": RE + "a narrow low tunnel dug in brown earth propped with timber, workers with picks and wooden barrels of gunpowder lit by a single candle, seen from behind" + END,
    "countermine": RE + "defenders with oil lanterns crouching in a cramped earth tunnel under a fortress, one pressing his ear against the earthen wall, listening, seen from behind" + END,
    "sickness_street": RE + "a battered city street with rubble and broken roof tiles, exhausted townspeople and soldiers resting against walls, dust in the air" + END,
    "wall_night": RE + "night, soldiers with muskets crouching behind a damaged earthen rampart of a star fort, campfires of a besieging army glowing far away, seen from behind" + END,
    "vizier_waiting": RE + VIZ + " sitting alone on cushions in a lantern-lit silk tent at night, looking toward the open tent flap and a distant city glow, seen from behind" + END,
    "messenger": RE + "night, a lone man in a long dark coat walking quietly between rows of dark tents and smouldering campfires, seen from behind at a distance" + END,
    "cathedral_tower": RE + "dusk, a tall gothic stone cathedral spire rising above baroque rooftops, two tiny lookouts at the top of the tower facing distant green wooded hills, seen from below" + END,
    "council_tent": RE + "inside a large canvas field tent, several 17th century commanders in armour and wide hats standing around a table with a map, candlelight, seen from the back of the tent" + END,
    "forest_cannon": RE + "soldiers and teams of horses dragging heavy bronze cannons up a steep muddy forest track among tall beech trees, seen from behind" + END,
    "pontoon_bridge": RE + "a long floating bridge made of boats and planks across a wide river, a column of cavalry crossing in the morning mist, seen from the riverbank far away" + END,
    "signal_fires": RE + "night, large bonfires burning on a dark wooded hilltop, sparks and smoke rising, a few soldiers silhouetted by the fire, a faint city glow far below" + END,
    "ottoman_council": RE + "several Ottoman commanders in turbans standing in a tense circle inside a large tent, one older officer gesturing in disagreement, seen from a distance" + END,
    "vineyard_terrain": RE + "early morning, a steep hillside of terraced vineyards with low dry-stone walls, narrow sunken lanes and small ravines leading down toward a distant city and river, no people" + END,
    "vineyard_fight": RE + "musket smoke over terraced vineyards and low stone walls on a hillside, infantry in long coats advancing wall by wall, chaotic motion, seen from a distance" + END,
    "polish_forest": RE + "Polish soldiers and horsemen in fur hats and long coats pushing through dense beech forest on a steep slope, sunlight through trees, seen from behind" + END,
    "hussar_probe": RE + "a small troop of " + HUS + " galloping into dense lines of " + OTT + ", dust and musket smoke, chaotic, seen from a distance" + END,
    "ottoman_soldiers": RE + OTT + " behind earthworks on a hillside cheering and raising muskets, smoke drifting, seen from behind" + END,
    "sobieski_watch": RE + "sunset, a 17th century Polish king in a fur-trimmed red coat and fur hat sitting on a white horse at the edge of a forest, looking down a long slope at a battlefield full of smoke, seen from behind" + END,
    "hussar_wedge": RE + "a dense tight wall of " + HUS + " riding knee to knee at full gallop down a grassy slope, lances lowered forward, seen from the side at a distance" + END,
    "charge_downhill": RE + "sunset, a massive cavalry charge of thousands of horsemen pouring down a long green hillside toward a huge camp of tents, dust and golden light, " + HUS + " in front, wide aerial view" + END,
    "sobieski_letter": RE + "inside a luxurious Ottoman silk tent with carpets and gilded lanterns, a 17th century king in a fur-trimmed coat writing a letter at a low table, seen from behind over his shoulder, the paper blank" + END,
    "city_entry": RE + "a rider on a white horse entering through a battered baroque city gate, crowds of cheering townspeople, rubble on the street, seen from behind" + END,
    "lonely_fortress": RE + "winter dusk, a grey stone fortress on a hill above the meeting of two wide rivers, bare trees, light snow, no people" + END,
    "wings_detail": RE + "close view of the back of a horseman wearing a tall curved wooden frame set with long eagle feathers rising above his shoulders, steel armour and leopard skin, wind in the feathers, seen from behind" + END,
    "coffee": RE + "an old 17th century copper coffee pot, small cups and a burlap sack of roasted coffee beans on a rough wooden table in a dim tavern, warm window light" + END,
    "croissant": RE + "a wooden baker's tray of fresh crescent-shaped golden pastries in an old bakery, flour dust, warm morning light" + END,
    "kahlenberg_today": "Cinematic photo, golden hour panoramic view from a wooded hilltop over vineyards down to a large modern European city and a wide river, soft haze, clean image without any writing or symbols.",
    "sunset_city": "Cinematic photo, sunset over a large European city with church spires seen from green wooded hills, a wide river shining, calm, clean image without any writing or symbols.",
    # 썸네일 배경: 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical battle illustration, bright late afternoon sun, blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide high aerial shot. Scene: thousands of Polish winged hussars with tall white feather wings on their backs and long lances charging down a green hillside of vineyards toward a huge camp of red and white Ottoman tents, a walled city with a cathedral spire in the distance. Plain banners, no writing.",
    "thumb_bg2": "Epic historical battle illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a dense wall of Polish winged hussars in shining armour with tall feather wings, lances lowered, galloping straight toward the viewer down a sunny green slope, dust clouds, Ottoman tents and a besieged walled city behind. Plain banners, no writing.",
    "thumb_bg3": "Epic historical illustration, bright sunny day, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide aerial view. Scene: a baroque walled city with star-shaped bastions encircled by a vast crescent of colourful Ottoman tents, smoke from a breach in the wall, and on the green wooded hills behind, long lines of cavalry with feather wings appearing on the ridge. Plain banners, no writing.",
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
         {"id": "tension", "from": sid(chap[1]), "to": sid(chap[2] - 1), "volume": 0.16},
         {"id": "march", "from": sid(chap[2]), "to": sid(chap[3] - 1), "volume": 0.16},
         {"id": "analysis", "from": sid(chap[3]), "to": sid(chap[4] - 1), "volume": 0.16},
         {"id": "tension", "from": sid(chap[4]), "to": sid(chap[5] - 1), "volume": 0.17},
         {"id": "somber", "from": sid(chap[5]), "to": ids[-1], "volume": 0.16}]
(HERE / "photo_pins.json").write_text(json.dumps(PINS, ensure_ascii=False, indent=1), encoding="utf-8")
chars = sum(len(say(l)) for s in S for l in s["lines"])
# target_sec: 승현 eleven_v3 실측(EP20 7,855자 = 19:33 → 초당 약 6.7자)
board = {"title": "날개가 내려왔다: 빈 전투", "subtitle": "함락 직전의 빈을 구한 언덕 위의 기병 · 1683년",
         "lang": "ko", "sub_max": 18, "sub_ideal": 14, "voice": "0mlAtfsvMzFpppUuNWkV", "tts_model": "eleven_v3", "tempo": 1.0, "max_pause": 0.65,
         "look": "archive", "sub_style": "dark", "map_tone": "day", "card_max": 0.25,
         "tts_mode": "act", "style": 2, "sfx_policy": "doc", "bgm_rel_db": -24, "sync_limit": 0.5,
         "target_sec": round(chars / 6.7), "midrolls": MID, "land": LAND, "places": P, "views": V, "music": music, "ai_images": AI, "scenes": S}
(HERE / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
types = collections.Counter(s["visual"]["type"] for s in S)
CARD = {"text", "black", "document", "compare", "bars", "checklist", "reasons", "punch", "quotes"}
print("scenes", len(S), "chars", chars, "target", board["target_sec"], "mid", MID, "chap", [sid(i) for i in chap],
      "ai", len(AI), "pins", len(PINS), dict(types))
print("map %.0f%% · card %.0f%%" % (100 * types["map"] / len(S), 100 * sum(types[k] for k in CARD) / len(S)))
