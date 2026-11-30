# EP06 (한국어 《격전의 세계사》) 카레 전투 (기원전 53) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식(look archive · sub_style dark · map_tone day · date/clock/legend · clip · 지도 60%↑ · 글자 카드 25%↓)
#       + DocuKit(research.md · src · globe · punch · counters · stamp · ring) + 승현 eleven_v3 · tempo 1.0 · max_pause 0.65 + 롱폼·후킹·말투 표준
# 막 번호: Act 1 = 콜드 오프닝(0~60초), Act 2~7 = 본편 → 장면 "act" 1~7 = act1.mp3~act7.mp3
# 전장: 카레(하란) 남쪽 발리크강 동쪽 평원 — 정확한 위치는 알 수 없어 모식 (로마군 네모 대형 한 변 약 1.5km · 기마 궁수 원 반지름 약 2km)
# 퇴각로·늪지·옥타비우스의 언덕·회담 장소 좌표는 개략 — 추정
# 재연 그림은 실사풍 시네마틱 재연(지도사 표준 4-5항) — 얼굴이 알아보이지 않게, 글자 없음, 피 표현 없음
import collections
import json
import math
import pathlib
import re

HERE = pathlib.Path(__file__).parent
EP = HERE.name
raw = (HERE / "script.md").read_text(encoding="utf-8")
ACTS = []
for a in raw.split("\n## ")[1:]:
    body = [l for l in a.split("\n")[1:] if l and not l.startswith((">", "#"))]
    ACTS.append([s for l in body for s in re.split(r"(?<=[.?])\s+", l.strip()) if s])

# 자막 표기(숫자) ← 낭독 문장(단어) — 긴 것부터 (사용자 지시: 자막 숫자는 숫자로)
SUBS = [
    ("기원전 오십삼년", "기원전 53년"), ("기원전 오십오년", "기원전 55년"), ("기원전 칠십일년", "기원전 71년"), ("기원전 이십년", "기원전 20년"),
    ("로마군 약 이만 명", "로마군 약 2만 명"), ("약 만 명이", "약 1만 명이"), ("사만 명", "4만 명"), ("기병 만 명", "기병 1만 명"), ("다 합치면 만 명", "다 합치면 1만 명"),
    ("기병 약 사천 명", "기병 약 4천 명"), ("병사 약 사천 명", "병사 약 4천 명"), ("약 사천 명", "약 4천 명"), ("약 오천 명", "약 5천 명"), ("오천 명", "5천 명"),
    ("기병 천 명", "기병 1천 명"), ("낙타 천 마리", "낙타 1천 마리"), ("수레 이백 대", "수레 200대"), ("기병 삼백 명", "기병 300명"), ("궁수 오백 명", "궁수 500명"),
    ("기병 오백 명", "기병 500명"), ("약 오백 명", "약 500명"), ("스무 명", "20명"),
    ("일곱 개 군단", "7개 군단"), ("열두 개 대대", "12개 대대"), ("여덟 개 대대", "8개 대대"), ("네 개 대대", "4개 대대"),
    ("네 배", "4배"), ("칠천백 탈란톤", "7,100탈란톤"), ("십일월", "11월"), ("오로데스 이세", "오로데스 2세"),
    ("서른세 해", "33년"), ("이천 년", "2천 년"),
]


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


def bars(note, items):
    return {"type": "bars", "note": note, "items": items}


def checklist(title, items):
    return {"type": "checklist", "title": title, "items": items}


def ranks(profile, vs=None, title=None, labels=None, **kw):
    """정면 전열 대열 (Hook.tsx PhalanxTroops) — profile: 열마다 대열 깊이 · gr = 앞쪽(파랑 계열) · pe = 상대(빨강 계열)"""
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


# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-11-30)
PH = {
    "crassus": ("File:Late Roman Republic bust in the Glyptothek, Copenhagen.jpg",
                "크라수스로 보는 공화정 말기 흉상 · 코펜하겐 뉘 칼스베르 글립토테크", ("크라수스 흉상", "기원전 1세기")),
    "orodes": ("File:Parther- Orodes II. - Münzkabinett, Berlin - 5495440.jpg",
               "파르티아 왕 오로데스 2세의 은화 · 베를린 주화 박물관", ("오로데스 2세 은화", "기원전 1세기")),
    "augustus": ("File:Statue-Augustus.jpg",
                 "프리마 포르타의 아우구스투스 석상 · 바티칸 박물관", ("아우구스투스 석상", "1세기")),
    "cuirass": ("File:Augusto di Prima Porta, inv. 2290, 03.jpg",
                "아우구스투스 석상의 흉갑 · 바티칸 박물관", ("석상 흉갑", "1세기")),
    "breast": ("File:Augustus Prima Porta (detail).PNG",
               "흉갑 가운데 · 파르티아 사람이 독수리 깃발을 돌려주는 장면", ("흉갑 부분", "1세기")),
    "harran19": ("File:Harran 19th century.png",
                 "19세기의 하란 · 옛 카레", ("하란", "19세기")),
    "harran97": ("File:Harran Great Mosque 189.jpg",
                 "하란과 우르파 사이의 들판 · 1997년 촬영", ("하란", "1997년")),
}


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

# ===== 좌표 (경도, 위도) =====
B0 = (39.105, 36.62)            # 전장 한가운데 (카레 남쪽 발리크강 동쪽 평원 · 모식 · 추정)
KX, KY = 1 / 89.4, 1 / 111.0    # km → 도 (위도 36.6도)


def km(dx, dy):
    return [round(B0[0] + dx * KX, 5), round(B0[1] + dy * KY, 5)]


def ell(a, b, n=48, c=(0, 0)):
    return [km(c[0] + a * math.cos(math.radians(360 * i / n)), c[1] + b * math.sin(math.radians(360 * i / n))) for i in range(n + 1)]


SQ = [km(-0.75, -0.75), km(0.75, -0.75), km(0.75, 0.75), km(-0.75, 0.75), km(-0.75, -0.75)]
LONGLINE = [km(-2.0, 0.15), km(2.0, 0.15)]
CIRC = ell(2.1, 1.7)
CIRC_P = ell(0.9, 0.75, 32, (3.3, -2.5))     # 모래 언덕의 푸블리우스 둘레
HIDDEN = [km(3.4, -1.3), km(4.4, -1.3), km(4.4, 1.3), km(3.4, 1.3), km(3.4, -1.3)]
DUNE = ell(0.35, 0.3, 24, (3.4, -2.6))
P = {
    # --- 지중해·근동 ---
    "rome": [12.48, 41.9, "로마"], "gaul": [2.5, 46.8, "갈리아"], "east": [36.0, 40.4, "동방 · 폼페이우스"], "italy_s": [15.8, 40.6, "스파르타쿠스 반란"],
    "syria": [36.16, 36.2, "시리아 · 안티오키아"], "zeugma": [37.87, 37.06, "제우그마 · 유프라테스 도하"], "carrhae": [39.03, 36.87, "카레 · 오늘날 하란"],
    "nicephorium": [39.0, 35.95, "니케포리온"], "ichnae": [39.02, 36.42, "이크나이"], "armenia": [44.0, 40.0, "아르메니아"],
    "artaxata": [44.55, 39.95, "아르탁사타 · 아르메니아 궁정"], "seleucia": [44.52, 33.1, "셀레우키아 · 크테시폰"], "parthia": [50.5, 34.2, "파르티아"],
    "mountains": [41.0, 38.6, "아르메니아 산지"], "field": [B0[0], B0[1], "카레 남쪽 평원 (추정)"], "balikh": [39.08, 36.66, "발리크강"],
    "plain": [38.6, 36.45, "끝없는 평원"],
    # --- 전장 (모식) ---
    "sq": km(0, 0) + ["로마군 네모 대형"], "sq_e": km(0.75, 0) + [""], "sq_s": km(0, -0.75) + [""], "sq_n": km(0, 0.75) + [""],
    "pline": km(3.2, 0.1) + ["파르티아군 앞줄"], "hidden": km(3.9, 0) + ["숨긴 본대"], "surena": km(3.0, 0.4) + ["수레나"],
    "camels": km(4.9, 0.6) + ["화살을 실은 낙타"], "camels2": km(4.7, -0.9) + [""], "publius": km(0.9, -0.7) + ["푸블리우스"],
    "dune": km(3.4, -2.6) + ["모래 언덕"], "high": km(-0.9, 1.1) + ["조금 높은 땅"], "ring_n": km(0, 1.7) + [""], "ring_e": km(2.1, 0) + [""],
    # --- 퇴각 (개략 · 추정) ---
    "camp": [B0[0], B0[1], "버려진 진영"], "varg": [39.2, 36.73, "바르군테이우스의 4개 대대"], "marsh": [39.16, 36.95, "늪지 (추정)"],
    "octavius": [39.25, 36.98, "옥타비우스의 언덕 (추정)"], "parley": [39.22, 36.955, "회담 장소 (추정)"],
}
V = {
    "medit": {"center": [25.0, 39.5], "span": 30.0}, "neareast": {"center": [41.0, 36.0], "span": 17.0}, "meso": {"center": [40.6, 36.4], "span": 9.0},
    "march": {"center": [38.55, 36.75], "span": 2.0}, "carrhae": {"center": [39.12, 36.76], "span": 0.55}, "field": {"center": [B0[0] + 0.012, B0[1]], "span": 0.13},
}
# 2026-11-30 미리보기: 전장(카레 남쪽)은 오늘날 시리아 땅이라 home에 시리아가 없으면 전장 지도가 외국 색(분홍)으로 덮임 → 튀르키예·시리아 둘 다 home
LAND = {"home": ["792", "760"], "foreign": ["368", "364", "422", "376", "400", "818", "682", "196", "300", "380", "51", "31", "268", "100", "807", "8", "414"]}

# --- 강 (개략) ---
EUPH = [[38.52, 37.53], [38.15, 37.25], [37.87, 37.06], [38.0, 36.83], [38.08, 36.5], [38.2, 36.1], [38.6, 35.97], [39.0, 35.95], [39.6, 35.6], [40.14, 35.33],
        [40.9, 34.5], [41.9, 34.3], [43.0, 33.4], [44.3, 32.5]]
TIGRIS = [[40.2, 37.9], [42.2, 37.3], [42.7, 36.95], [43.13, 36.36], [43.3, 35.7], [43.8, 34.9], [44.4, 33.3], [45.5, 32.5]]
BALIKH = [[39.07, 36.76], [39.077, 36.62], [39.05, 36.4], [39.02, 36.2], [39.0, 35.95]]
RIVER = lambda path, at=0, on=None: dict({"k": "line", "path": path, "color": "#5aa0d8", "glow": bool(on)}, **({"on": on} if on else {"at": at}))
RIVS = lambda: [RIVER(EUPH), RIVER(TIGRIS), RIVER(BALIKH)]
# --- 진군·퇴각로 (개략) ---
CROSS54 = [[36.16, 36.2], [37.0, 36.7], [37.87, 37.06], [38.4, 36.95], [39.03, 36.87]]
BACK54 = [[39.03, 36.87], [38.4, 36.95], [37.87, 37.06], [37.0, 36.7], [36.16, 36.2]]
CROSS53 = [[36.16, 36.2], [37.0, 36.7], [37.87, 37.06]]
ARMENIA_RT = [[37.87, 37.06], [39.5, 38.3], [41.5, 39.2], [44.0, 39.8]]
DOWN_EUPH = [[37.87, 37.06], [38.05, 36.6], [38.2, 36.1], [38.9, 35.95], [40.1, 35.33], [41.5, 34.4], [44.3, 33.1]]
SHORTCUT = [[37.87, 37.06], [38.3, 36.85], [38.75, 36.68], [B0[0], B0[1]]]
OROD = [[44.52, 33.1], [44.7, 35.6], [44.5, 38.0], [44.55, 39.8]]
SURENA_W = [[44.52, 33.1], [42.5, 35.0], [40.6, 36.2], [39.4, 36.6]]
LATER = [[36.16, 36.2], [39.5, 35.8], [43.0, 34.0], [44.4, 33.2]]
TO_CARRHAE = [[B0[0], B0[1]], [39.09, 36.7], [39.05, 36.8], [39.035, 36.86]]
IGNATIUS_W = [[39.03, 36.87], [38.6, 36.95], [38.0, 37.05]]
COPONIUS = [[39.03, 36.87], [39.05, 36.82]]
OUT_NIGHT = [[39.04, 36.88], [39.1, 36.93], [39.15, 36.95], [39.2, 36.93]]
WINDING = [[39.04, 36.88], [39.09, 36.95], [39.13, 36.9], [39.17, 36.96], [39.2, 36.93], [39.21, 36.955]]
OCT_DOWN = [[39.25, 36.98], [39.235, 36.965], [39.222, 36.957]]
PARTHIAN_IN = [[39.3, 36.55], [39.2, 36.59], [B0[0] + 0.01, B0[1]]]
PARTHIAN_N = [[39.3, 36.85], [39.25, 36.92], [39.225, 36.95]]
# --- 전장 화살표 (모식) ---
FRONT = [km(4.6, 0.1), km(3.2, 0.1)]
CHARGE = [km(3.0, 0.2), km(1.9, 0.1), km(0.9, 0.05)]
BACKOFF = [km(1.0, 0.3), km(2.2, 0.6), km(3.4, 0.8)]
SKIRM_OUT = [km(0.75, -0.2), km(1.5, -0.3)]
SKIRM_BACK = [km(1.5, 0.2), km(0.8, 0.15)]
CHASE = [km(0.8, 0.3), km(1.7, 0.6)]
FLEE = [km(2.0, 0.7), km(2.9, 1.1)]
SORTIE = [km(0.75, -0.5), km(1.8, -1.4), km(2.8, -2.2), km(3.3, -2.5)]
LURE = [km(1.6, -1.2), km(2.8, -2.2), km(4.0, -3.0)]
TURN = [km(4.2, -3.1), km(3.8, -2.8)]
BLOCK = [km(4.6, -2.4), km(3.9, -2.55)]
TO_HIGH = [km(-0.2, 0.2), km(-0.8, 1.0)]
RESUP = [[km(2.0, 0.9), km(3.6, 1.0), km(4.8, 0.7)], [km(4.8, 0.5), km(3.4, 0.4), km(2.1, 0.3)], [km(1.9, -1.0), km(3.4, -1.0), km(4.6, -0.9)]]
VOLLEY = lambda at=0.2, on=None: [blue_a([km(2.1 * math.cos(math.radians(d)), 1.7 * math.sin(math.radians(d))), km(0.9 * math.cos(math.radians(d)), 0.9 * math.sin(math.radians(d)))],
                                          at + 0.12 * i if not on else 0.3, 0.6, on) for i, d in enumerate(range(20, 360, 55))]
RETIRE_N = [km(2.4, 0.4), km(3.6, 0.9), km(4.5, 1.3)]

LOCK = lambda p, at=0.3, text=None, on=None: dict({"k": "lock", "p": p, "text": text if text is not None else P[p][2]}, **({"on": on} if on else {"at": at}))
badge = lambda p, t, c="#111", at=0.3, dy=-70, on=None: dict({"k": "badge", "p": p, "text": t, "color": c, "dy": dy}, **({"on": on} if on else {"at": at}))
red_a = lambda path, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": "red", "width": w}, **({"on": on} if on else {"at": at}))
blue_a = lambda path, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": "blue", "width": w}, **({"on": on} if on else {"at": at}))
dash_r = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "red", "dash": True}, **({"on": on} if on else {"at": at}))
dash_b = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "blue", "dash": True}, **({"on": on} if on else {"at": at}))
mark = lambda p, color="red", at=0, text=None, on=None: dict({"k": "marker", "p": p, "color": color}, **({"text": text} if text else {}), **({"on": on} if on else {"at": at}))
unit = lambda p, t, color="red", at=0.1, pulse=False: dict({"k": "unit", "p": p, "text": t, "color": color, "at": at}, **({"pulse": True} if pulse else {}))
clash = lambda p, at=0.3, size=1.0, on=None: dict({"k": "clash", "p": p, "period": 0.9, "size": size}, **({"on": on} if on else {"at": at}))
swarm = lambda path, at=0.1, n=120, width=None, color=None: dict({"k": "swarm", "path": path, "at": at, "n": n}, **({"width": width} if width else {}), **({"color": color} if color else {}))
line = lambda path, at=0.1, color="#ffd400", on=None: dict({"k": "line", "path": path, "color": color, "glow": True}, **({"on": on} if on else {"at": at}))
zone = lambda path, text=None, at=0, on=None, color="#d8b46a": dict({"k": "zone", "path": path, "color": color}, **({"text": text} if text else {}), **({"on": on} if on else {"at": at}))
top = lambda t, s="yellow", at=0: [{"text": t, "style": s, "at": at, "pos": "top"}]
SW = lambda at=0: [{"id": "whoosh", "at": at}]
PING = lambda at=0.6: [{"id": "ping", "at": at}]
WIND = lambda at=0: [{"id": "wind", "at": at}]
FAR = lambda at=0: [{"id": "artillery_far", "at": at, "db": -32}]
HUD = lambda big, sub=None, sub2=None, at=0.0, color=None, on=None: dict({"big": big, "count": False}, **({"sub": sub} if sub else {}), **({"sub2": sub2} if sub2 else {}),
                                                                         **({"on": on} if on else {"at": at}), **({"color": color} if color else {}))
CLIP = lambda source, t, on=None, at=0.3, pos=None, rec=True: dict({"source": source, "text": t, "recreated": rec}, **({"on": on} if on else {"at": at}), **({"pos": pos} if pos else {}))

ring = lambda p, kmr, text=None, color="#ffd400", at=0.2, on=None: dict({"k": "ring", "p": p, "km": kmr, "color": color}, **({"text": text} if text else {}), **({"on": on} if on else {"at": at}))
SQ_Z = lambda at=0, on=None: zone(SQ, None, at, on, color="#c9242c")
FBASE = lambda: [RIVER(BALIKH)]
F0 = lambda: FBASE() + [SQ_Z()]
CIRC_SW = lambda at=0.1, n=160: swarm(CIRC, at, n, 0.55, "#1f5fbf")
CAMELS = lambda at=0: [mark("camels", "#e0a526", at, "화살을 실은 낙타"), mark("camels2", "#e0a526", at)]
LEG = [{"icon": "ally", "text": "로마군 · 크라수스", "color": "#c9242c"}, {"icon": "enemy", "text": "파르티아군 · 수레나", "color": "#1f5fbf"}]
LEG_F = LEG + [{"icon": "line", "text": "발리크강", "color": "#5aa0d8"}]
LEG_C = LEG + [{"icon": "civil", "text": "화살을 실은 낙타"}]
QUESTION = "기병 1만 명은 어떻게\n로마 최고 부자의 군단을\n화살로만 무너뜨렸을까"
FIELD = lambda items, tilt=34, **kw: m("field", "field", F0() + items, tilt=tilt, **kw)
CARR = lambda items, tilt=26, **kw: m("carrhae", "carrhae", FBASE() + items, tilt=tilt, **kw)
MESO = lambda items, tilt=16, **kw: m("meso", "meso", RIVS() + items, tilt=tilt, **kw)
NEAR = lambda items, tilt=12, **kw: m("neareast", "neareast", RIVS() + items, tilt=tilt, **kw)
MARCH = lambda items, tilt=22, **kw: m("march", "march", RIVS() + items, tilt=tilt, **kw)
MED = lambda items, tilt=10, **kw: m("medit", "medit", items, tilt=tilt, **kw)

# ===== 제1막 · 콜드 오프닝 (0~10초 사건 직격 → 모순 3단 → X 반전 → 중앙 질문 카드 → 타이틀) =====
# 레이어 교차: 3D 비행 → 병력 대열 → 재연 그림 → 지도 HUD → 병력 대열 → 재연 그림 → 지도(화살 스웜) → 재연 그림 → 펀치 → 지도 → 사료 → X → 질문 카드 → 타이틀
sc(2, m("neareast", "field", F0() + [LOCK("sq", 1.8, "카레 남쪽 평원")], flight=["neareast", "march", "field"], flightDur=4.6, hud=True, tilt=30),
   date="기원전 53. 6", legend=LEG_F, scale="1 km",
   hook={"hud": [HUD("기원전 53년 6월", "카레 근처의 사막", "오늘날 튀르키예 남부 · 하란", on="튀르키예")]}, sfx=SW(0) + PING(1.8), src=[1, 29])
sc(1, ranks([9] * 14, title="로마군 · 7개 군단"), hook={"hud": [HUD("약 4만", "로마군", "7개 군단 + 기병 · 경보병", color="#FF3B30", on="사만")]}, src=[1, 2])
sc(1, ai("legion_square"), label=DRAMA, src=[1])
sc(1, FIELD([unit("pline", "파르티아 기병", "blue", 0.2, pulse=True)]), hook={"hud": [HUD("1만", "파르티아군", "모두 기병 · 보병 0", color="#1f5fbf", on="만 명뿐")]}, src=[1, 4])
sc(1, ranks([9] * 14, [3] * 5, title="로마군 대 파르티아군", labels=[{"text": "약 4배", "x": 0.5, "y": 0.45, "color": "red", "on": "네 배"}]), src=[1])
sc(2, ai("arrow_rain"), label=DRAMA)
sc(1, FIELD([CIRC_SW(0.1)] + VOLLEY(0.4)), sfx=FAR(0))
sc(1, ai("shield_wall"), label=DRAMA)
sc(2, punch("조금만 참자", "화살은 곧 떨어진다"))
sc(1, FIELD([CIRC_SW(0)] + VOLLEY(0.1)), clock="해 질 녘")
sc(1, ph("crassus", pos="50% 30%", marks=[mk("마르쿠스 리키니우스 크라수스", 0.5, 0.1, "크라수스도")]), label=plabel("crassus"), clock="")
sc(2, black("화살은 곧 떨어진다?", "정말 그랬을까"), hook={"neg": {"text": "화살은 곧 떨어진다", "on": "화살은", "xOn": "그랬을까요"}})
sc(1, FIELD([CIRC_SW(0)], tilt=30), hook={"question": {"text": QUESTION, "at": 0.02}}, src=[1])
sc(1, {"type": "titlecard", "title": "화살이 끝나지 않았다", "sub": "카레 전투 · 기원전 53년", "at": 0, "q": pin("harran19")}, flash=True)
next_act()

# ===== 제2막 · 로마 최고의 부자 =====
sc(1, MED([LOCK("rome", 0.8)]), chapter={"num": "제2막", "title": "로마 최고의 부자"}, date="기원전 60 무렵", legend=LEG, scale="500 km", sfx=SW(0))
sc(4, checklist("로마를 움직인 세 사람", [{"text": "카이사르 · 갈리아 정복", "on": "카이사르"}, {"text": "폼페이우스 · 동방 평정", "on": "폼페이우스"},
                                    {"text": "크라수스 · 로마 최고의 부자", "on": "크라수스"}]))
sc(1, MED([badge("gaul", "카이사르", "#c9242c", 0.1, -60), badge("east", "폼페이우스", "#c9242c", 0.3, -60), badge("rome", "크라수스", "#c9242c", 0.5, 60)]))
sc(1, text("삼두정치", "yellow", "세 사람이 나눠 가진 로마"))
sc(2, MED([LOCK("rome", 0.2, "로마"), badge("rome", "로마 최고의 부자", "#111", on="돈이", dy=-70)]))
sc(1, ph("crassus", pos="50% 30%", counters=[cnt(7100, "탈란톤", "크라수스의 재산 (플루타르코스)", on="칠천백")]), label=plabel("crassus"), src=[9])
sc(2, MED([LOCK("rome", 0)], clip=CLIP("플루타르코스 『크라수스 전』 2장", "제 돈으로 군대를 [[먹여 살릴 수]] 없는 사람은\n부자가 아니다", on="제 돈으로")))
sc(2, black("부자에게 모자란 것", "장군으로서의 이름"))
sc(2, MED([LOCK("italy_s", on="스파르타쿠스의"), badge("italy_s", "마지막 공은 폼페이우스에게?", "#111", on="마지막", dy=70)]), date="기원전 71", src=[3])
sc(2, MED([LOCK("gaul", on="갈리아에서", text="카이사르 · 갈리아"), LOCK("east", on="폼페이우스는", text="폼페이우스 · 위대한 자")]), date="기원전 55")
sc(2, NEAR([dash_r([[12.48, 41.9], [23.7, 37.9], [36.16, 36.2], [44.0, 34.5]], on="큰 전쟁에서"), badge("parthia", "큰 전쟁이 필요하다", "#c9242c", on="생각했을", dy=-70)], tilt=10))
sc(2, NEAR([LOCK("syria", on="시리아를")]), sfx=PING(1.2), src=[10])
sc(2, NEAR([zone([[40.0, 31.0], [62.0, 31.0], [62.0, 40.0], [44.5, 40.0], [40.0, 37.5]], "파르티아", on="파르티아였는데요", color="#1f5fbf")]))
sc(1, NEAR([zone([[40.0, 31.0], [62.0, 31.0], [62.0, 40.0], [44.5, 40.0], [40.0, 37.5]], "오늘날 이란 · 이라크", 0, color="#1f5fbf")]))
sc(1, MESO([RIVER(EUPH, on="유프라테스강을"), badge("zeugma", "로마 ↔ 파르티아", "#111", on="사이에", dy=-70)]))
sc(2, black("싸울 이유가 없는 전쟁", "로마 안에서도 반대"))
sc(2, globe([14.0, 41.0], [35.0, 37.0], [[12.48, 41.9], [18.5, 40.4], [23.7, 37.9], [28.0, 36.5], [32.5, 36.1], [36.16, 36.2]],
            [{"ll": [12.48, 41.9], "text": "로마 · 기원전 55년 11월"}, {"ll": [36.16, 36.2], "text": "시리아", "on": "예순"}], on="로마를", dur=3.4), src=[3])
sc(2, MESO([red_a(CROSS54, 0.2, 1.1)] + [mark(k, "red", 0.6 + 0.2 * i) for i, k in enumerate(["carrhae", "nicephorium", "ichnae"])], tilt=18), date="기원전 54")
sc(2, MESO([mark(k, "red", 0) for k in ("carrhae", "nicephorium", "ichnae")] + [dash_r(BACK54, on="돌아갑니다"), LOCK("syria", on="겨울을", text="시리아에서 겨울을")], tilt=18))
sc(2, black("첫 번째 실수", "파르티아에 시간을 벌어 주다"))
sc(2, ai("publius_arrives", lower={"date": "기원전 54년 겨울", "title": "아들 푸블리우스", "sub": "카이사르 밑에서 이름을 날린 젊은 장교"}), label=DRAMA)
sc(2, globe([4.5, 47.0], [35.0, 37.0], [[4.5, 47.0], [9.0, 44.4], [12.48, 41.9], [23.7, 37.9], [36.16, 36.2]],
            [{"ll": [4.5, 47.0], "text": "갈리아"}, {"ll": [36.16, 36.2], "text": "시리아 · 갈리아 기병 1천 명", "on": "천 명을"}], on="데려왔습니다", dur=3.2), src=[6])
sc(1, MED([LOCK("gaul", 0.2, "지난 편의 무대 · 갈리아")]))
sc(3, ranks([9] * 14, title="크라수스의 군대", labels=[{"text": "7개 군단", "x": 0.5, "y": 0.2, "color": "red", "on": "일곱"},
                                                       {"text": "기병 약 4천 · 경보병 약 4천", "x": 0.5, "y": 0.32, "color": "red", "on": "따랐죠"},
                                                       {"text": "약 4만", "x": 0.5, "y": 0.45, "color": "red", "on": "사만"}]), src=[1, 2])
sc(1, ph("orodes", pos="50% 50%", marks=[mk("파르티아의 왕 오로데스 2세", 0.5, 0.12, "오로데스")]), label=plabel("orodes"), src=[14])
sc(2, NEAR([red_a(OROD, on="아르메니아로", w=1.2), LOCK("armenia", on="아르메니아가")]), src=[14])
sc(2, ai("surena", lower={"date": "기원전 53년", "title": "수레나", "sub": "파르티아에서 왕 다음가는 귀족"}), label=DRAMA, src=[14])
sc(2, NEAR([blue_a(SURENA_W, 0.2, 1.1), LOCK("seleucia", 0.1, "셀레우키아 · 왕의 도시")], counters=[cnt(30, "세 미만", "수레나의 나이", on="서른도")]), src=[14])
sc(1, NEAR([LOCK("seleucia", 0, "수레나 집안 · 왕관을 씌우는 특권")]), src=[14])
sc(3, ai("caravan", lower={"date": "기원전 53년", "title": "수레나의 행렬", "sub": "플루타르코스 『크라수스 전』 21장"}), label=DRAMA,
   counters=[cnt(1000, "마리", "짐을 실은 낙타", on="천 마리"), cnt(200, "대", "수레", on="이백"), cnt(10000, "명 넘게", "거느린 사람", on="다 합치면")], src=[14])
sc(2, punch("보병 0명", "기병만 데려온 군대"), src=[1])
next_act()

# ===== 제3막 · 강을 버리다 =====
MID = [nid()]
sc(2, MESO([red_a(CROSS53, 0.3, 1.2), LOCK("zeugma", on="건넙니다")], tilt=18), pauseBefore=0.5, chapter={"num": "제3막", "title": "강을 버리다"},
   date="기원전 53. 봄", legend=LEG, scale="100 km", sfx=SW(0), src=[1])
sc(2, ai("artavasdes", lower={"date": "기원전 53년 봄", "title": "아르메니아 왕 아르타바스데스", "sub": "로마의 동맹"}), label=DRAMA, src=[13])
sc(2, MESO([dash_r(ARMENIA_RT, on="산길로"), zone([[39.0, 38.0], [44.5, 38.0], [45.0, 40.6], [39.0, 40.6]], "산과 언덕", on="산과", color="#8a7a5a")], tilt=18), src=[13])
sc(1, MESO([zone([[39.0, 38.0], [44.5, 38.0], [45.0, 40.6], [39.0, 40.6]], None, 0, color="#8a7a5a"), badge("mountains", "적어도 산 가까이에 진을", "#111", on="진을", dy=60)], tilt=18), src=[13])
sc(2, MESO([mark(k, "red", 0) for k in ("carrhae", "nicephorium", "ichnae")] + [badge("carrhae", "남겨 둔 병사들", "#c9242c", on="남겨", dy=-60)], tilt=18), src=[13])
sc(2, MESO([dash_r(DOWN_EUPH, on="따라"), LOCK("seleucia", on="따라", text="셀레우키아")], tilt=16), src=[12])
sc(2, MESO([RIVER(EUPH, on="강이"), badge("nicephorium", "물 · 배로 나르는 곡식", "#2a5d8f", on="배로", dy=60), badge("zeugma", "강을 옆에 끼면 안전", "#2a5d8f", on="둘러싸일", dy=-60)], tilt=16), src=[12])
sc(2, MARCH([unit("zeugma", "로마 진영", "red", 0.1), dash_b([[38.6, 36.4], [38.2, 36.8], [37.95, 37.0]], on="나타납니다"), LOCK("zeugma", on="아리암네스였죠", text="아리암네스")]), src=[2, 12])
sc(2, ai("ariamnes", lower={"date": "기원전 53년", "title": "아랍 족장 아리암네스", "sub": "폼페이우스의 오랜 친구라던 사람"}), label=DRAMA, src=[12])
sc(3, MARCH([dash_r(SHORTCUT, on="지름길로"), dash_b([[39.4, 36.5], [40.2, 36.3]], on="달아나는"), badge("plain", "지름길?", "#111", on="지름길로", dy=60)]))
sc(3, doc("아리암네스의 정체", ["폼페이우스의 친구라고 소개", "실제로는 파르티아를 위해 움직임", "임무: 로마군을 끝없는 평원으로"], "19~21장", "플루타르코스 『크라수스 전』"), src=[12])
sc(2, MARCH([red_a(SHORTCUT, on="믿었습니다", w=1.2)]))
sc(1, MARCH([red_a(SHORTCUT, 0, 1.2), badge("plain", "강을 버리다", "#c9242c", on="방향을", dy=60)]), sfx=PING(1.2))
sc(2, ai("desert_march", lower={"date": "기원전 53년 6월", "title": "풀 한 포기 없는 모래땅", "sub": "메소포타미아 북부의 평원"}), label=DRAMA)
sc(2, MARCH([red_a(SHORTCUT, 0, 1.0), zone([[38.3, 36.45], [39.3, 36.45], [39.3, 36.85], [38.3, 36.85]], "나무 · 개울 · 언덕 없음", on="나무도", color="#d8b46a")]))
sc(2, NEAR([red_a(OROD, 0), clash("armenia", on="쳐들어와"), badge("armenia", "도우러 갈 수 없다", "#111", on="도우러", dy=-70)]), src=[13])
sc(2, NEAR([dash_b([[44.0, 40.0], [41.5, 38.3], [39.3, 36.9]], on="부탁했습니다"), badge("mountains", "제발 산 쪽으로", "#111", on="제발", dy=-60)]), src=[13])
sc(1, NEAR([LOCK("armenia", 0)], clip=CLIP("플루타르코스 『크라수스 전』 22장", "지금은 [[아르메니아에]]\n쓸 시간이 없다", on="아르메니아에")), src=[13])
sc(1, m("meso", "march", RIVS() + [red_a(SHORTCUT, 0.4, 1.0)], flight=["meso", "march"], flightDur=2.2, tilt=24), sfx=SW(0))
sc(2, MARCH([red_a(SHORTCUT, 0, 1.0), RIVER(EUPH, on="강에서"), badge("zeugma", "유프라테스강", "#2a5d8f", on="강에서", dy=-60), badge("field", "물도 그늘도 없다", "#111", on="그늘도", dy=60)]))
sc(2, punch("말에게는 운동장", "그 땅을 고른 쪽은 로마가 아니었다"))
sc(2, ai("black_cloak", lower={"date": "기원전 53년 6월", "title": "검은 겉옷", "sub": "플루타르코스 『크라수스 전』 23장"}), label=DRAMA)
sc(2, ph("crassus", pos="50% 30%", marks=[mk("보통은 붉은 겉옷", 0.5, 0.12, "붉은")]), label=plabel("crassus"))
sc(1, CARR([unit("field", "로마군", "red", 0.1)], tilt=24), sfx=WIND(0))
sc(2, CARR([unit("field", "로마군", "red", 0), dash_r([[39.25, 36.58], [39.16, 36.61]], on="돌아옵니다"), badge("field", "동료들이 당했다", "#c9242c", on="당했다는", dy=-60)], tilt=24))
sc(2, CARR([unit("field", "로마군", "red", 0), swarm(PARTHIAN_IN, 0.2, 140, 0.6, "#1f5fbf"), dash_b([[39.0, 36.62], [38.85, 36.55]], on="사라진")], tilt=24))
next_act()

# ===== 제4막 · 북소리 =====
sc(2, m("field", "field", FBASE() + [line(LONGLINE, 0.2, "#c9242c"), badge("sq", "옆으로 길게 편 대열", "#c9242c", on="길게", dy=-70)], tilt=32), pauseBefore=0.5,
   chapter={"num": "제4막", "title": "북소리"}, date="기원전 53. 6", clock="오전", legend=LEG_F, scale="1 km", sfx=SW(0))
sc(2, m("field", "field", FBASE() + [SQ_Z(on="상자")], tilt=32), sfx=PING(1.4))
sc(1, FIELD([badge("sq_n", "한 면 12개 대대", "#c9242c", on="열두", dy=-60)]), src=[8])
sc(2, ai("square_formation", lower={"date": "기원전 53년 6월", "title": "네모난 상자 대형", "sub": "가운데에 경보병과 짐"}), label=DRAMA, src=[8])
sc(1, FIELD([RIVER(BALIKH, on="발리크강이라는"), LOCK("balikh", on="발리크강이라는")]))
sc(2, CARR([LOCK("balikh", 0.2, "발리크강"), badge("field", "여기서 하룻밤?", "#111", on="하룻밤", dy=-60)], tilt=24))
sc(3, CARR([unit("field", "로마군", "red", 0), badge("field", "선 채로 먹고 마시다", "#c9242c", on="선 채로", dy=-60), red_a([[B0[0] - 0.02, B0[1]], [B0[0] + 0.01, B0[1]]], on="행군을")], tilt=24))
sc(2, FIELD([unit("pline", "적?", "blue", 0, pulse=True), badge("pline", "생각보다 적다", "#1f5fbf", on="적었죠", dy=-60)]))
sc(1, FIELD([unit("pline", "번쩍이지 않는 갑옷", "blue", 0)]))
sc(2, FIELD([unit("pline", "겨우 저 정도?", "blue", 0)]))
sc(1, punch("첫 번째 덫", "숨겨 둔 본대"))
sc(3, FIELD([unit("pline", "앞줄", "blue", 0), zone(HIDDEN, "숨긴 본대", on="숨겨", color="#1f5fbf"), badge("hidden", "겉옷과 가죽으로 갑옷을 덮다", "#1f5fbf", on="가죽을", dy=70)]), src=[17])
sc(2, ai("drums", lower={"date": "기원전 53년 6월", "title": "파르티아의 북", "sub": "가죽 북 · 청동 방울"}), label=DRAMA, sfx=FAR(0), src=[18])
sc(3, FIELD([zone(HIDDEN, None, 0, color="#1f5fbf"), {"k": "radar", "p": "hidden", "at": 0.1}], clip=CLIP("플루타르코스 『크라수스 전』 23장", "짐승의 울부짖음과 [[천둥]]이\n뒤섞인 듯한 소리", on="짐승의")), src=[18])
sc(2, ai("unveil", lower={"date": "기원전 53년 6월", "title": "덮개를 벗다", "sub": "쇠비늘로 감싼 중장기병"}), label=DRAMA)
sc(2, FIELD([unit("hidden", "중장기병 약 1천", "blue", 0.1, pulse=True), badge("hidden", "사람도 말도 쇠비늘", "#1f5fbf", on="쇠비늘로", dy=70)]), src=[1])
sc(1, FIELD([unit("hidden", "중장기병", "blue", 0), LOCK("surena", on="수레나가")]), sfx=PING(1.0))
sc(2, ai("surena", lower={"date": "기원전 53년 6월", "title": "맨 앞의 수레나", "sub": "플루타르코스 『크라수스 전』 24장"}), label=DRAMA, src=[19])
sc(2, FIELD([blue_a(CHARGE, 0.1, 1.4), clash("sq_e", on="꿈쩍도", size=1.1)]), sfx=FAR(0))
sc(1, FIELD([clash("sq_e", 0, 0.8), badge("sq_e", "방패 벽", "#c9242c", on="역시", dy=-60)]))
sc(2, FIELD([dash_b(BACKOFF, on="물리고"), CIRC_SW(0.5)]))
sc(1, FIELD([CIRC_SW(0)]), sfx=PING(1.6))
sc(2, FIELD([CIRC_SW(0), red_a(SKIRM_OUT, on="나가라고"), dash_r(SKIRM_BACK, on="쫓겨")] + VOLLEY(on="화살 비에")))
sc(1, ai("arrow_rain"), label=DRAMA)
sc(2, ai("composite_bow", lower={"date": "기원전 1세기", "title": "파르티아의 합성궁", "sub": "나무 · 뿔 · 힘줄"}), label=DRAMA)
sc(2, ai("shield_wall", lower={"date": "기원전 53년 6월", "title": "방패를 뚫은 화살", "sub": "플루타르코스 『크라수스 전』 24~25장"}), label=DRAMA, src=[11])
sc(1, FIELD([CIRC_SW(0), red_a(CHASE, on="쫓아가면")]))
sc(3, ai("parthian_shot", lower={"date": "기원전 53년 6월", "title": "달아나면서 쏘는 화살", "sub": "몸을 뒤로 돌려 쏘는 기마 궁수"}), label=DRAMA)
sc(1, text("파르티아식 사격", "yellow", "달아나면서 뒤로 쏘는 화살"))
sc(2, FIELD([CIRC_SW(0), red_a(CHASE, 0.1), dash_b(FLEE, 0.3)] + VOLLEY(0.5)), sfx=FAR(0))
sc(3, FIELD([CIRC_SW(0)] + VOLLEY(0.1) + [badge("sq_n", "언젠가는 바닥이 난다", "#c9242c", on="바닥이", dy=-60)]), clock="한낮")
next_act()

# ===== 제5막 · 낙타 천 마리 =====
MID.append(nid())
sc(2, FIELD([CIRC_SW(0)] + VOLLEY(0.2)), pauseBefore=0.5, chapter={"num": "제5막", "title": "낙타 천 마리"}, legend=LEG_C, sfx=SW(0))
sc(2, FIELD([CIRC_SW(0)] + CAMELS(0.3) + [LOCK("camels", on="낙타였습니다")]), sfx=PING(1.8))
sc(1, ai("camels_arrows", lower={"date": "기원전 53년 6월", "title": "화살을 실은 낙타", "sub": "플루타르코스 『크라수스 전』 25장"}), label=DRAMA, src=[11])
sc(3, FIELD([CIRC_SW(0)] + CAMELS(0) + [dash_b(RESUP[0], on="낙타에게"), dash_b(RESUP[2], on="낙타에게"), blue_a(RESUP[1], on="다시")]), src=[11])
sc(1, cmp("로마군의 계산", "곧 떨어진다", "수레나의 준비", "낙타가 계속 실어 온다", "red", "blue"))
sc(2, FIELD(CAMELS(0) + [CIRC_SW(0)]), clip=CLIP("플루타르코스 『크라수스 전』 25장", "화살을 실은 [[낙타들]]을 보자\n크라수스는 용기를 잃기 시작했다", on="낙타들을"), src=[11])
sc(1, FIELD(CAMELS(0) + [CIRC_SW(0)], stamp={"text": "오지 않는 순간", "on": "처음부터", "x": 0.5, "y": 0.42, "rot": -8}))
sc(3, punch("끝나지 않는 화살", "기병 1만 명 + 끝없는 보급"), src=[1, 11])
sc(2, FIELD([CIRC_SW(0), LOCK("publius", on="푸블리우스에게"), badge("sq", "치고 나가라", "#c9242c", on="치고", dy=-80)]))
sc(3, checklist("푸블리우스의 출격 부대", [{"text": "갈리아 기병 1천 + 기병 300", "on": "갈리아"}, {"text": "궁수 500", "on": "궁수"},
                                       {"text": "보병 8개 대대", "on": "여덟"}, {"text": "모두 5천 명 넘게", "on": "오천"}]), src=[6])
sc(1, FIELD([red_a(SORTIE, on="달려", w=1.3), dash_b(LURE, on="달아났습니다")]))
sc(2, ai("publius_charge", lower={"date": "기원전 53년 6월", "title": "푸블리우스의 출격", "sub": "달아나는 적을 쫓다"}), label=DRAMA, src=[6])
sc(1, FIELD([red_a(SORTIE, 0, 1.2), badge("dune", "두 번째 덫", "#1f5fbf", on="두 번째", dy=60)]))
sc(2, FIELD([red_a(SORTIE, 0, 1.2), blue_a(TURN, on="말을 돌렸습니다", w=1.3), blue_a(BLOCK, on="정면을", w=1.4), clash("dune", on="막아섰죠")]))
sc(2, FIELD([swarm(CIRC_P, 0.1, 120, 0.45, "#1f5fbf"), clash("dune", 0, 0.9), badge("dune", "흙먼지", "#111", on="흙먼지에", dy=70)]), sfx=FAR(0))
sc(1, ai("gauls_fight", lower={"date": "기원전 53년 6월", "title": "갈리아 기병의 싸움", "sub": "중장기병의 긴 창을 맨손으로"}), label=DRAMA)
sc(2, FIELD([swarm(CIRC_P, 0, 120, 0.45, "#1f5fbf"), clash("dune", 0, 1.0), badge("dune", "창을 붙잡고 끌어내리다", "#c9242c", on="맨손으로", dy=70)]))
sc(2, FIELD([swarm(CIRC_P, 0, 120, 0.45, "#1f5fbf"), badge("dune", "가벼운 갑옷 · 짧은 창 · 갈증", "#c9242c", on="가볍고", dy=70)]))
sc(1, FIELD([swarm(CIRC_P, 0, 120, 0.45, "#1f5fbf"), LOCK("dune", on="푸블리우스도", text="부상당한 푸블리우스")]))
sc(2, FIELD([zone(DUNE, "모래 언덕", on="언덕으로", color="#d8b46a"), swarm(CIRC_P, 0, 120, 0.45, "#1f5fbf")]))
sc(2, ai("dune_shields", lower={"date": "기원전 53년 6월", "title": "모래 언덕 위의 방패", "sub": "뒷줄까지 훤히 드러난 과녁"}), label=DRAMA)
sc(2, CARR([LOCK("ichnae", on="도시로", text="가까운 도시 · 이크나이 (추정)")], tilt=24))
sc(1, black("나 때문에 죽어 가는 이들을", "두고 갈 수는 없다"))
sc(2, FIELD([zone(DUNE, None, 0, color="#d8b46a"), mark("dune", "red", 0)], counters=[cnt(500, "명", "살아서 붙잡힌 사람 (약)", on="오백")]), src=[7])
sc(2, FIELD([red_a(TO_HIGH, on="높은 땅으로"), LOCK("high", on="높은 땅으로")]))
sc(2, FIELD([dash_r([km(2.0, -1.6), km(0.8, -0.6)], on="전령이"), badge("sq", "아들이 위험하다", "#c9242c", on="위험하다는", dy=-80)]))
sc(1, ai("drums"), label=DRAMA, sfx=FAR(0))
sc(2, FIELD([blue_a([km(2.6, 0.2), km(1.1, 0.1)], 0.2, 1.0), badge("sq_e", "푸블리우스의 죽음이 알려지다", "#111", on="꽂혀", dy=-70)]), src=[20])
sc(3, ai("crassus_ranks", lower={"date": "기원전 53년 6월", "title": "병사들 앞의 크라수스", "sub": "플루타르코스 『크라수스 전』 26장"}), label=DRAMA,
   clip=CLIP("플루타르코스 『크라수스 전』 26장", "이 슬픔은 [[나 한 사람]]의 것이다\n로마의 영광은 아직 꺾이지 않았다", on="이 슬픔은", pos="right"), src=[20])
sc(2, FIELD([CIRC_SW(0), badge("sq_n", "힘없는 함성", "#c9242c", on="힘이", dy=-60)]))
sc(1, FIELD([CIRC_SW(0)] + VOLLEY(0.1)), clock="해 질 녘")
next_act()

# ===== 제6막 · 버려진 밤 =====
MID.append(nid())
sc(2, FIELD([dash_b(RETIRE_N, on="물러났습니다")], tone="night"), pauseBefore=0.5, chapter={"num": "제6막", "title": "버려진 밤"}, clock="밤", legend=LEG, sfx=SW(0), src=[21])
sc(2, FIELD([], tone="night"), clip=CLIP("플루타르코스 『크라수스 전』 27장", "아들을 위해 울 [[하룻밤]]을 주겠다", on="아들을"), src=[21])
sc(1, ai("night_camp", lower={"date": "그날 밤", "title": "들판의 로마군 진영", "sub": "다친 병사들의 신음"}), label=DRAMA, src=[21])
sc(2, FIELD([LOCK("sq", on="누워", text="크라수스")], tone="night"), src=[21])
sc(2, CARR([LOCK("camp", on="장교들을", text="장교 회의 · 옥타비우스와 카시우스")], tone="night"), src=[22])
sc(2, CARR([dash_r(TO_CARRHAE, on="카레로"), LOCK("carrhae", on="카레로")], tone="night"), src=[22])
sc(2, black("다친 병사들", "데려갈 것인가 남겨 둘 것인가"), src=[21])
sc(2, CARR([dash_r(TO_CARRHAE, 0), mark("camp", "#e0a526", 0.1, "남겨진 부상병"), badge("camp", "남겨진 부상병", "#111", on="두고", dy=-60)], tone="night"), src=[22])
sc(1, CARR([red_a(TO_CARRHAE, 0.1, 1.2)], tone="night", counters=[cnt(300, "명", "이그나티우스의 기병", on="삼백")]), clock="한밤", src=[21])
sc(3, ai("carrhae_wall_night", lower={"date": "그날 한밤", "title": "카레 성벽 아래", "sub": "보초에게 외치고 달아난 이그나티우스"}), label=DRAMA)
sc(2, CARR([unit("carrhae", "코포니우스", "red", 0.1), red_a(COPONIUS, on="이끌고"), dash_r(TO_CARRHAE, 0)], tone="night"))
sc(1, CARR([LOCK("camp", 0.2, "버려진 진영")]), clock="새벽")
sc(2, CARR([swarm(PARTHIAN_IN, 0.1, 140, 0.6, "#1f5fbf"), mark("camp", "#e0a526", 0)], counters=[cnt(4000, "명", "버려진 진영에서 (플루타르코스)", on="사천")]), src=[16])
sc(2, CARR([mark("varg", "red", 0), ring("varg", 2.5, "둘러싸인 언덕", "#1f5fbf", on="둘러싸였죠")], counters=[cnt(20, "명", "4개 대대 가운데 살아남은 사람", on="스무")]), src=[16, 2])
sc(3, ph("harran19", pos="50% 55%", marks=[mk("카레 · 오늘날 하란", 0.5, 0.12, "카레")]), label=plabel("harran19"))
sc(1, CARR([dash_r(OUT_NIGHT, on="빠져나갑니다")], tone="night"), clock="밤")
sc(2, CARR([dash_r(WINDING, on="이리저리"), zone([[39.14, 36.93], [39.19, 36.93], [39.19, 36.97], [39.14, 36.97]], "늪지 (추정)", on="늪지로", color="#5a7a5a")], tone="night"), src=[23])
sc(1, CARR([LOCK("parley", 0.2, "크라수스")]), clock="아침", src=[23])
sc(2, CARR([unit("octavius", "옥타비우스 · 약 5천", "red", 0.1), red_a(OCT_DOWN, on="내려와")]), src=[23])
sc(3, CARR([unit("parley", "크라수스", "red", 0), swarm(PARTHIAN_N, 0.1, 100, 0.5, "#1f5fbf"), badge("parley", "휴전 회담?", "#1f5fbf", on="휴전을", dy=-60)]), src=[24])
sc(3, CARR([unit("parley", "크라수스", "red", 0), badge("octavius", "나가 보시오", "#c9242c", on="소리쳤다고", dy=-60)]), src=[24])
sc(1, CARR([red_a(OCT_DOWN, 0.1), LOCK("parley", on="내려갑니다", text="회담 장소")]))
sc(3, CARR([LOCK("parley", 0)], clip=CLIP("플루타르코스 『크라수스 전』 30장", "크라수스는 [[적에게 속아서]] 죽었다고 전하라\n제 나라 사람들에게 버림받았다고는 하지 말라", on="로마에")), src=[24])
sc(2, black("협상 자리의 몸싸움", "크라수스 전사"), src=[24])
sc(1, NEAR([LOCK("artaxata", on="잔치를")]), src=[25])
sc(3, ai("banquet_play", lower={"date": "기원전 53년", "title": "아르메니아 궁정의 잔치", "sub": "그리스 비극 『바쿠스의 여신도들』 공연"}), label=DRAMA, src=[25, 26])
sc(1, ph("crassus", pos="50% 30%"), label=plabel("crassus"))
sc(2, black("녹인 금?", "훨씬 뒤에 생긴 전설"))
next_act()

# ===== 제7막 · 답 =====
sc(2, CARR([mark("camp", "red", 0)], counters=[cnt(20000, "명", "쓰러진 로마군 (약)", on="이만"), cnt(10000, "명", "포로 (약)", on="포로로")]), pauseBefore=0.5,
   chapter={"num": "제7막", "title": "답"}, date="기원전 53. 6", clock="", legend=LEG, scale="10 km", sfx=SW(0), src=[5, 7])
sc(1, MESO([dash_r([[39.03, 36.87], [37.87, 37.06], [36.16, 36.2]], on="시리아로"), LOCK("syria", on="시리아로")], counters=[cnt(500, "명", "카시우스와 빠져나온 기병", on="오백")]), src=[5])
sc(1, text("칸나이 이후 최악의 패배", "red", "기원전 216년 한니발 이후"), src=[5])
sc(1, ai("eagle_lost", lower={"date": "기원전 53년", "title": "빼앗긴 독수리 깃발", "sub": "군단의 상징"}), label=DRAMA, src=[5])
sc(2, FIELD([CIRC_SW(0)], tilt=30), hook={"question": {"text": QUESTION, "on": "어떻게", "kicker": "■ 답 ■"}}, src=[1])
sc(2, MARCH([dash_r(SHORTCUT, on="골랐습니다"), LOCK("field", on="걸어", text="수레나가 고른 땅")]))
sc(2, MARCH([red_a(SHORTCUT, 0), badge("zeugma", "아리암네스의 지름길", "#111", on="지름길", dy=-60), badge("field", "말에게는 운동장 · 보병에게는 감옥", "#c9242c", on="운동장이고", dy=60)]))
sc(2, FIELD([ring("sq", 0.25, "칼이 닿는 거리", "#c9242c", on="칼로"), CIRC_SW(0.3)]))
sc(2, FIELD([CIRC_SW(0), red_a(CHASE, on="다가오면"), dash_b(FLEE, on="물러나고")] + VOLLEY(on="쏘았습니다")))
sc(2, FIELD([unit("hidden", "중장기병", "blue", 0.1), blue_a(CHARGE, on="붙들어"), CIRC_SW(0.2)] + VOLLEY(on="궁수가")))
sc(2, FIELD([CIRC_SW(0)] + CAMELS(0.1) + [LOCK("camels", on="낙타였습니다"), dash_b(RESUP[0], 0.4), blue_a(RESUP[1], 0.6)]), src=[11])
sc(2, black("로마군의 계산", "화살은 언젠가 떨어진다"))
sc(2, FIELD(CAMELS(0) + [CIRC_SW(0)], stamp={"text": "계산을 읽었다", "on": "읽고", "x": 0.5, "y": 0.42, "rot": -8}))
sc(3, cmp("로마군", "숫자", "수레나", "땅 · 거리 · 보급", "red", "blue"))
sc(1, ai("surena"), label=DRAMA)
sc(2, ph("orodes", pos="50% 50%", marks=[mk("수레나를 죽였다고 전해지는 왕", 0.5, 0.12, "오로데스가")]), label=plabel("orodes"), src=[25])
sc(2, NEAR([dash_r(LATER, on="원정을"), badge("syria", "카이사르 · 안토니우스", "#c9242c", on="안토니우스도", dy=-70)]))
sc(2, ph("augustus", pos="50% 30%", counters=[cnt(33, "년 뒤", "독수리 깃발이 돌아오기까지", on="서른세")]), label=plabel("augustus"), date="기원전 20", src=[5, 27])
sc(2, ph("cuirass", pos="50% 45%", marks=[mk("흉갑 가운데의 장면", 0.5, 0.1, "가슴에는")]), label=plabel("cuirass"), date="", src=[27, 28])
sc(1, ph("breast", pos="50% 50%", marks=[mk("독수리 깃발을 건네는 파르티아 사람", 0.5, 0.1, "깃발을")]), label=plabel("breast"), src=[27])
sc(1, CARR([LOCK("carrhae", on="하란이라는")], tilt=22), src=[29])
sc(1, ph("harran19", pos="50% 50%", marks=[mk("흙벽돌 둥근 지붕 집", 0.5, 0.12, "둥근")]), label=plabel("harran19"), src=[29])
sc(1, ph("harran97", pos="50% 55%"), label=plabel("harran97"), src=[29])
sc(3, globe([39.0, 36.9], [105.0, 32.0], [[39.03, 36.87], [60.0, 37.5], [80.0, 38.0], [100.0, 33.0], [113.9, 29.9]],
            [{"ll": [39.03, 36.87], "text": "카레"}, {"ll": [113.9, 29.9], "text": "적벽 · 장강", "on": "장강입니다"}], on="장강입니다", dur=3.6))
sc(1, {"type": "endcard", "title": "카레의 평원에서 쓰러진 모든 이들을 기억하며", "q": pin("harran97")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))

# ===== 재연 그림 — 실사풍 시네마틱 재연 (지도사 표준 4-5항 · Cloudflare FLUX 무료 엔진) =====
# ⚠️ EP05 교훈: "calm uncluttered darker area in the upper right" 문구는 검은 상자를 그리게 하므로 넣지 않음
RE = "Cinematic photorealistic historical reenactment, 53 BC northern Mesopotamia, warm natural film color, 35mm documentary still, "
ROM = "Roman legionaries in mail shirts, bronze helmets and red tunics with curved rectangular red shields"
PAR = "Parthian horse archers in loose tunics and trousers riding small fast horses with short composite bows"
CAT = "Parthian cataphracts, riders and horses completely covered in shining scale armor, holding very long lances"
END = ", people seen from behind or at a distance, faces not identifiable, no blood, no gore, no text, no letters, no captions, no logos, no readable symbols."
AI = {
    "legion_square": RE + "a huge hollow square formation of " + ROM + " standing on a flat sandy desert plain under a blazing noon sun, heat haze, seen from a low hill" + END,
    "arrow_rain": RE + "a dense rain of arrows falling from the sky onto a tight wall of red Roman shields on a desert plain, dust and harsh sunlight" + END,
    "shield_wall": RE + "close view of a row of curved red Roman shields held tightly together, many arrows stuck in the shields, legionaries crouching behind them in the desert heat" + END,
    "publius_arrives": RE + "a young Roman cavalry officer in a red cloak arriving at a Roman army camp in Syria at the head of a column of Gallic horsemen with long hair and checked cloaks, winter light" + END,
    "surena": RE + "a tall young Parthian noble general in rich embroidered robes and a tall headdress on a white horse, surrounded by armored horsemen, desert background, seen from a distance" + END,
    "caravan": RE + "a very long caravan of hundreds of camels loaded with baggage and many horse-drawn wagons crossing a desert, escorted by armored Parthian horsemen, golden light" + END,
    "artavasdes": RE + "an Armenian king in a royal tiara and purple robes with his mounted retinue meeting a Roman general in front of a large tent in a mountain valley" + END,
    "ariamnes": RE + "an Arab tribal chieftain in a white headscarf and flowing robes riding into a Roman army camp on a camel, Roman officers watching" + END,
    "desert_march": RE + "a long column of " + ROM + " marching across an endless empty sandy plain with no trees, no water and no hills, blazing sun, soldiers exhausted and thirsty" + END,
    "black_cloak": RE + "a Roman general in a black cloak standing in front of a Roman camp at dawn, officers glancing at each other uneasily, desert plain" + END,
    "square_formation": RE + "high aerial view of a vast hollow square formation of Roman legions on a flat desert plain, with baggage animals and light infantry in the middle" + END,
    "drums": RE + "Parthian riders beating large hide drums hung with bronze bells while mounted, a long line of horsemen behind them on a desert plain, dust" + END,
    "unveil": RE + CAT + " throwing off cloaks and animal skins to reveal gleaming armor in bright sunlight, a long line of them on a desert plain" + END,
    "composite_bow": RE + "close view of a Parthian rider drawing a short recurved composite bow made of wood, horn and sinew, desert background" + END,
    "parthian_shot": RE + "a " + PAR.replace("Parthian horse archers", "Parthian horse archer").replace("riding small fast horses", "riding a small fast horse") +
                     " galloping away while twisting backwards in the saddle to shoot an arrow behind him, dust cloud, desert" + END,
    "camels_arrows": RE + "a long line of camels loaded with huge bundles of arrows standing behind a Parthian cavalry line, horse archers riding up to collect fresh arrows" + END,
    "publius_charge": RE + "Roman and Gallic cavalry with infantry charging forward across a desert plain after fleeing horsemen, dust, harsh sunlight" + END,
    "gauls_fight": RE + "Gallic cavalrymen with long hair grappling with " + CAT + " in a cloud of dust, chaotic close cavalry fight" + END,
    "dune_shields": RE + "a small group of Roman soldiers huddled behind a ring of shields on top of a low sand hill, surrounded at a distance by circling horse archers, dust and heat" + END,
    "crassus_ranks": RE + "an elderly Roman general in a red cloak riding along the ranks of tired legionaries on a desert plain in the late afternoon" + END,
    "night_camp": RE + "a Roman army camp on a desert plain at night lit by a few small fires, exhausted soldiers sitting and lying on the sand, deep blue darkness" + END,
    "carrhae_wall_night": RE + "a Roman horseman shouting up to guards on the mud-brick walls of an ancient Mesopotamian town at midnight, torches, moonlight" + END,
    "banquet_play": RE + "a royal banquet hall in an ancient Armenian palace lit by oil lamps, kings reclining on couches, a Greek actor in a long robe performing a tragedy on a small stage, seen from the back of the hall" + END,
    "eagle_lost": RE + "a golden Roman legionary eagle standard lying fallen in the desert sand beside a broken shield at sunset, horsemen far in the distance" + END,
    # 썸네일 배경: 2026-11-28 사용자 지시 — 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright sunny daytime, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: the battle of Carrhae 53 BC on a flat golden desert plain. In the center a large tight hollow square of Roman legionaries with bright red rectangular shields locked together. All around the square hundreds of Parthian horse archers gallop in a wide circle shooting arrows, and a thick rain of arrows arcs through the air into the red shields. On the right side in the background a long line of camels loaded with bundles of arrows. Seen from a high aerial angle so the red square and the circling riders are clear. No text, no letters, no logos, no watermark, no frame, no borders.",
    "thumb_bg2": "Epic historical war illustration, bright sunny daytime, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Carrhae 53 BC. In the foreground on the right a Parthian horse archer on a galloping horse turns backwards in the saddle and shoots an arrow. In the middle distance a dense wall of Roman legionaries with bright red shields bristling with stuck arrows on a golden desert plain. Behind the Parthian riders a long train of camels carries big bundles of arrows. No text, no letters, no logos, no watermark, no frame, no borders.",
    "thumb_bg3": "Epic historical war illustration, bright sunny daytime, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Carrhae 53 BC seen from almost straight above. A perfect hollow square of Roman legionaries with bright red shields on a golden sand desert, encircled by a complete ring of galloping Parthian horse archers raising dust, streams of arrows flying inward toward the square, and a line of camels with arrow bundles at the edge of the ring. No text, no letters, no logos, no watermark, no frame, no borders.",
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
# 숫자가 들어간 문장은 src 필수 (DocuKit 2항)
NUMW = re.compile(r"[0-9]|만 명|천 명|백 명|스무|서른|탈란톤")
nosrc = [s["id"] for s in S if not s.get("src") and any(NUMW.search(disp(l)) for l in s["lines"]) and s["visual"]["type"] not in ("titlecard", "endcard")]
print("숫자 문장 src 없음:", nosrc)

ids = [s["id"] for s in S]
chap = [i for i, s in enumerate(S) if s.get("chapter")]
sid = lambda i: S[i]["id"]
music = [{"id": "drone", "from": "s001", "to": sid(chap[0] - 1), "volume": 0.2},
         {"id": "theme", "from": sid(chap[0]), "to": sid(chap[1] - 1), "volume": 0.16},
         {"id": "analysis", "from": sid(chap[1]), "to": sid(chap[2] - 1), "volume": 0.16},
         {"id": "somber", "from": sid(chap[2]), "to": sid(chap[3] - 1), "volume": 0.17},
         {"id": "tension", "from": sid(chap[3]), "to": sid(chap[4] - 1), "volume": 0.17},
         {"id": "march", "from": sid(chap[4]), "to": sid(chap[5] - 1), "volume": 0.16},
         {"id": "analysis", "from": sid(chap[5]), "to": ids[-1], "volume": 0.16}]
(HERE / "photo_pins.json").write_text(json.dumps(PINS, ensure_ascii=False, indent=1), encoding="utf-8")
# target_sec: 승현 eleven_v3 실측(EP05) 초당 약 6.56자 → 약 8,400자 ≈ 21:20 (미리보기 실측으로 갱신)
board = {"title": "화살이 끝나지 않았다: 카레 전투", "subtitle": "기병 1만 명이 로마 군단을 무너뜨린 날 · 기원전 53년",
         "lang": "ko", "sub_max": 28, "voice": "0mlAtfsvMzFpppUuNWkV", "tts_model": "eleven_v3", "tempo": 1.0, "max_pause": 0.65,
         "look": "archive", "sub_style": "dark", "map_tone": "day", "card_max": 0.25,
         "tts_mode": "act", "style": 2, "sfx_policy": "doc", "bgm_rel_db": -24, "sync_limit": 0.5,
         "target_sec": 1280, "midrolls": MID, "land": LAND, "places": P, "views": V, "music": music, "ai_images": AI, "scenes": S}
(HERE / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
types = collections.Counter(s["visual"]["type"] for s in S)
CARD = {"text", "black", "document", "compare", "bars", "checklist", "reasons", "punch", "quotes"}
print("scenes", len(S), "chars", sum(len(say(l)) for s in S for l in s["lines"]), "mid", MID, "chap", [sid(i) for i in chap],
      "ai", len(AI), "pins", len(PINS), dict(types))
print("map %.0f%% · card %.0f%%" % (100 * types["map"] / len(S), 100 * sum(types[k] for k in CARD) / len(S)))
