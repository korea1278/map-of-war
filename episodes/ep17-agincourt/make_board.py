# EP17 (한국어 《격전의 세계사》) 아쟁쿠르 전투 (1415) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식 + DocuKit + 승현 eleven_v3 · 롱폼·후킹·말투 표준 · 자막 영구 규칙(sub_max 18 · sub_ideal 14)
# 막 번호: Act 1 = 콜드 오프닝, Act 2~7 = 본편
# 전장: 아쟁쿠르 숲 ↔ 트람쿠르 숲 사이 들판(통설 위치) — 두 숲·진흙 구역·양군 대열·행군로는 모식(개략). 잉글랜드 남→북, 프랑스 북→남
# 화면 범위 실측(EP16 시트): 가로 ≈ span×0.92, 세로 ≈ span×0.33 → 항목은 중심 위 0.13×span · 아래 0.09×span 안에 (아래는 자막)
# phalanx: path 서→동일 때 face -1 = 북쪽이 정면, face 1 = 남쪽이 정면
# EP16 교훈 반영: 문서 카드 org에 내부 파일명 금지 · weapon 장면은 date "" 뒤 복원 · 고대 병사 실루엣(troops)은 시대가 안 맞아 쓰지 않음 · 그림에 깃발·십자 금지
# 색: 잉글랜드군 파랑 · 프랑스군 빨강 · 궁수 하늘색 · 기병 주황

SUBS_EP = [
    ("천사백십오년 시월 이십오일", "1415년 10월 25일"),
    ("천삼백오십육년", "1356년"), ("천삼백칠십오년", "1375년"), ("천삼백구십이년", "1392년"), ("천사백칠년", "1407년"), ("천사백십삼년", "1413년"),
    ("천사백십사년", "1414년"), ("천사백십오년", "1415년"), ("천사백이십이년", "1422년"), ("천사백이십구년", "1429년"), ("천사백이십년", "1420년"), ("천사백오십삼년", "1453년"),
    ("팔월 십삼일", "8월 13일"), ("구월 이십삼일", "9월 23일"), ("구월 이십이일", "9월 22일"), ("시월 팔일", "10월 8일"), ("시월 십칠일", "10월 17일"),
    ("시월 십구일", "10월 19일"), ("시월 이십사일", "10월 24일"), ("시월 이십오일", "10월 25일"), ("십일월 이십삼일", "11월 23일"), ("년 팔월", "년 8월"),
    ("백육십만 크라운", "160만 크라운"), ("이백만 크라운", "200만 크라운"), ("육십만 크라운", "60만 크라운"),
    ("천삼백여 명", "1,300여 명"), ("천이백 명", "1,200명"), ("만 이천 명", "1만 2천 명"), ("이만 사천까지", "2만 4천까지"), ("만 이천으로", "1만 2천으로"), ("만 이천쯤", "1만 2천쯤"),
    ("사백 명이 만 명", "400명이 1만 명"), ("습지에 만 명", "습지에 1만 명"), ("육천에서 구천 명", "6천~9천 명"), ("잉글랜드 구천에", "잉글랜드 9천에"),
    ("육천 명", "6천 명"), ("오천 명", "5천 명"), ("삼천 명", "3천 명"), ("기사 천 명", "기사 1천 명"), ("육백 명", "600명"), ("삼백 명", "300명"), ("백열두 명", "112명"),
    ("구십 명", "90명"), ("열여덟 명", "18명"), ("공작 세 명", "공작 3명"), ("백 명뿐", "100명뿐"),
    ("백팔십 센티미터", "180cm"), ("칠십오 킬로미터", "75km"), ("사백 킬로미터", "400km"), ("칠백 미터", "700m"), ("삼백 미터", "300m"), ("이십칠 킬로그램", "27kg"),
    ("육십구 년", "69년"), ("이십오 년", "25년"), ("사분의 일", "4분의 1"), ("열두 문", "12문"), ("일 분에 열 발", "1분에 10발"),
    ("샤를 육세", "샤를 6세"), ("헨리 오세", "헨리 5세"), ("에드워드 삼세", "에드워드 3세"), ("열여섯 살", "16살"), ("스무 살", "20살"), ("이십 대", "20대"),
    ("열하루", "11일"), ("열이레째", "17일째"), ("세 시간", "3시간"), ("세 가지", "3가지"), ("두 달쯤", "2달쯤"),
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




# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-15)
PH = {
    "vigils": ("File:Battle of Agincourt, from 'Vigils of Charles VII'.jpg", "아쟁쿠르 전투 · 『샤를 7세의 철야 기도』 사본 삽화 · 1484년 무렵", ("『샤를 7세의 철야 기도』 삽화", "1484년 무렵")),
    "walsingham": ("File:Battle of Agincourt, St. Alban's Chronicle by Thomas Walsingham.jpg", "아쟁쿠르 전투 · 『세인트 올번스 연대기』 사본 삽화 · 15세기", ("『세인트 올번스 연대기』 삽화", "15세기")),
    "monstrelet": ("File:Schlacht von Azincourt.jpg", "아쟁쿠르 전투 · 몽스트렐레 『연대기』 축약본 삽화 · 15세기", ("몽스트렐레 연대기 삽화", "15세기")),
    "henry5": ("File:King Henry V from NPG.jpg", "잉글랜드 왕 헨리 5세 · 후대 초상 · 영국 국립 초상화 미술관", ("헨리 5세", "16세기 무렵 초상")),
    "madness": ("File:Folie Charles VI forêt du Mans.jpg", "르망 숲에서 칼을 휘두르는 샤를 6세 · 프루아사르 『연대기』 사본 삽화 · 15세기", ("프루아사르 연대기 삽화", "15세기")),
    "murder": ("File:Assassinat louis orleans.jpg", "오를레앙 공작 루이의 살해 · 사본 삽화 · 1470~1480년 무렵", ("오를레앙 공작의 살해", "15세기 삽화")),
    "gilbert": ("File:Morning of the Battle of Agincourt, 25th October 1415.PNG", "아쟁쿠르의 아침 · 존 길버트 · 1884년", ("존 길버트 그림", "1884년 · 후대 그림")),
    "marriage": ("File:Marriage of henry and Catherine.jpg", "헨리 5세와 카트린 공주의 결혼 · 15세기 말 사본 삽화", ("헨리와 카트린의 결혼", "15세기 말 삽화")),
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

LOCK = lambda p, at=0.3, text=None, on=None: dict({"k": "lock", "p": p, "text": text if text is not None else P[p][2]}, **({"on": on} if on else {"at": at}))
badge = lambda p, t, c="#111", at=0.3, dy=-70, on=None: dict({"k": "badge", "p": p, "text": t, "color": c, "dy": dy}, **({"on": on} if on else {"at": at}))
arr = lambda path, color, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": color, "width": w}, **({"on": on} if on else {"at": at}))
red_a = lambda path, at=0.3, w=1.0, on=None: arr(path, "red", at, w, on)
blue_a = lambda path, at=0.3, w=1.0, on=None: arr(path, "blue", at, w, on)
dash_r = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "red", "dash": True}, **({"on": on} if on else {"at": at}))
dash_b = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "blue", "dash": True}, **({"on": on} if on else {"at": at}))
mark = lambda p, color="red", at=0, text=None, on=None: dict({"k": "marker", "p": p, "color": color}, **({"text": text} if text else {}), **({"on": on} if on else {"at": at}))
unit = lambda p, t, color="red", at=0.1, pulse=False: dict({"k": "unit", "p": p, "text": t, "color": color, "at": at}, **({"pulse": True} if pulse else {}))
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
# ===== 좌표 (경도, 위도) =====
P = {
    "london": [-0.128, 51.507, "런던"], "paris": [2.352, 48.857, "파리"], "calais": [1.858, 50.951, "칼레"], "bordeaux": [-0.579, 44.95, "보르도"], "poitiers": [0.34, 46.58, "푸아티에 · 1356"],
    "crecy": [1.884, 50.253, "크레시 · 1346"], "southampton": [-1.40, 50.90, "사우샘프턴"], "lemans": [0.20, 48.00, "르망 숲"], "orleans": [1.91, 47.90, "오를레앙"], "dijon": [5.04, 47.32, "부르고뉴"],
    "shrews": [-2.75, 52.71, "슈루즈베리 · 1403"], "troyes": [4.08, 48.30, "트루아"], "france_c": [2.2, 47.0, "프랑스"], "england_c": [-1.5, 52.2, "잉글랜드"], "normandy_c": [0.2, 49.1, "노르망디"],
    "harfleur": [0.198, 49.507, "아르플뢰르"], "landing": [0.07, 49.505, "상륙"],
    "abbeville": [1.833, 50.105, "아브빌"], "amiens": [2.296, 49.894, "아미앵"], "blanche": [1.70, 50.140, "블랑슈타크 여울"], "peronne": [2.935, 49.93, "페론"], "voyennes": [2.99, 49.775, "부아옌"],
    "corbie": [2.51, 49.91, "코르비"], "azin_w": [2.140, 50.463, "아쟁쿠르"], "ham_c": [2.75, 49.86, "지름길"],
    # --- 아쟁쿠르 싸움터 (통설 위치 · 모식) ---
    "azincourt": [2.1290, 50.4633, "아쟁쿠르"], "tramecourt": [2.1505, 50.4644, "트람쿠르"], "maison": [2.1422, 50.4475, "잉글랜드 진영"], "frcamp": [2.1385, 50.4695, "프랑스 진영"],
    "mid": [2.1400, 50.4622, "진흙밭"], "king": [2.1400, 50.4606, "헨리 5세"], "york": [2.1421, 50.4606, "요크 공작"], "camoys": [2.1379, 50.4606, "카모이스 경"],
    "fvan": [2.1400, 50.4636, "프랑스 제1대열"], "fmain": [2.1400, 50.4650, "제2대열"], "frear": [2.1400, 50.4664, "말 탄 뒤 대열"], "cavw": [2.1352, 50.4632, "기병"], "cave": [2.1448, 50.4632, "기병"],
    "bag": [2.1420, 50.4530, "짐수레"],
}
V = {
    "europe": {"center": [3.5, 50.0], "span": 24.0}, "france": {"center": [1.0, 47.9], "span": 36.0}, "channel": {"center": [0.8, 50.3], "span": 15.0}, "norm": {"center": [1.5, 49.98], "span": 8.6},
    "britain": {"center": [-1.6, 52.2], "span": 14.0}, "est": {"center": [0.25, 49.53], "span": 1.6}, "som": {"center": [2.15, 50.02], "span": 3.2}, "bend": {"center": [2.78, 49.86], "span": 1.2},
    "north": {"center": [2.4, 50.2], "span": 4.0}, "wide_f": {"center": [2.1400, 50.4575], "span": 0.11}, "field": {"center": [2.1400, 50.4610], "span": 0.052}, "close": {"center": [2.1400, 50.4618], "span": 0.036},
}
LAND = {"home": ["250", "826"], "foreign": ["056", "528", "276", "442", "756", "724", "380", "203", "040", "372"]}

ENG_C = "#1f5fbf"
FRA_C = "#c9242c"
RIV_C = "#5aa0d8"
ARC_C = "#58a9e8"
CAV_C = "#e07b1a"
WOOD_C = "#3f6b3a"

SOMME = [[1.58, 50.21], [1.64, 50.18], [1.715, 50.137], [1.76, 50.125], [1.833, 50.105], [1.91, 50.05], [2.02, 49.995], [2.14, 49.94], [2.296, 49.894], [2.40, 49.885], [2.51, 49.91], [2.62, 49.90], [2.72, 49.94], [2.84, 49.925],
         [2.935, 49.93], [2.925, 49.87], [2.945, 49.82], [2.985, 49.785], [3.03, 49.755], [3.07, 49.746], [3.20, 49.80]]
TO_HARF = [[-1.40, 50.80], [-0.75, 50.20], [-0.05, 49.60]]
R1 = [[0.198, 49.507], [0.45, 49.74], [1.10, 49.90], [1.42, 50.04], [1.60, 50.06]]
R2 = [[1.60, 50.06], [1.88, 49.97], [2.22, 49.84], [2.46, 49.86]]
R2B = [[2.46, 49.86], [2.62, 49.80], [2.85, 49.755], [2.985, 49.775]]
R3 = [[2.99, 49.775], [3.02, 49.92], [2.88, 50.04], [2.58, 50.13], [2.32, 50.26], [2.18, 50.39], [2.142, 50.452]]
DIRECT = [[0.198, 49.507], [1.10, 49.95], [1.66, 50.15], [1.62, 50.55], [1.858, 50.951]]
F_SIDE = [[1.80, 50.18], [2.02, 50.07], [2.28, 49.98], [2.50, 49.99]]
F_OUT = [[2.50, 49.96], [2.70, 50.00], [2.95, 49.99]]
TO_CAL = [[2.142, 50.46], [1.98, 50.70], [1.858, 50.951]]

# --- 싸움터 (모식) ---
WOOD_W = [[2.1303, 50.4590], [2.1345, 50.4588], [2.1351, 50.4612], [2.1343, 50.4640], [2.1328, 50.4668], [2.1302, 50.4664]]
WOOD_E = [[2.1455, 50.4588], [2.1449, 50.4612], [2.1457, 50.4640], [2.1472, 50.4668], [2.1496, 50.4664], [2.1494, 50.4590]]
MUD = [[2.1353, 50.4612], [2.1447, 50.4612], [2.1454, 50.4637], [2.1346, 50.4637]]
E1, E2, F1, F2, F3 = 50.4566, 50.4606, 50.4636, 50.4650, 50.4664
h = lambda y, a, b: [[a, y], [b, y]]
PHX = lambda path, color, face, d, on=None, at=0, run=0, runOn=None, px=4, **kw: dict(
    {"k": "phalanx", "path": path, "depth": list(d), "face": face, "px": px, "color": color}, **({"on": on} if on else {"at": at}),
    **({"run": run, **({"runOn": runOn} if runOn else {"runAt": at + 0.3})} if run else {}), **kw)
ENG = lambda y=E2, at=0, px=7, on=None: [PHX(h(y, 2.1371, 2.1387), "blue", -1, (3, 3, 3), on, at, px=px), PHX(h(y, 2.1392, 2.1408), "blue", -1, (3, 3, 3), on, at, px=px), PHX(h(y, 2.1413, 2.1429), "blue", -1, (3, 3, 3), on, at, px=px)]
ARC = lambda y=E2, at=0, px=7, on=None: [PHX(h(y + 0.0002, 2.1354, 2.1367), ARC_C, -1, (3, 3, 3), on, at, px=px), PHX(h(y + 0.0002, 2.1433, 2.1446), ARC_C, -1, (3, 3, 3), on, at, px=px)]
ENA = lambda y=E2, at=0, px=7: ENG(y, at, px) + ARC(y, at, px)
BOX = lambda a, b, y0, y1, color, at=0, on=None, op=1.0: dict(zone([[a, y0], [b, y0], [b, y1], [a, y1]], None, at, on, color), op=op)  # 수평·수직 2점 line은 그림자 필터 때문에 안 보여 얇은 네모로
STK = lambda at=0, on=None: [BOX(a, b, E2 + 0.00052, E2 + 0.00072, "#7a3f12", at, on) for a, b in ((2.1353, 2.1368), (2.1432, 2.1447))]
FVAN = lambda at=0, on=None, run=0, runOn=None, px=7, y=F1: PHX(h(y, 2.1362, 2.1438), "red", 1, (4, 5, 5, 5, 4), on, at, run, runOn, px)
FMAIN = lambda at=0, on=None, run=0, runOn=None, px=7: PHX(h(F2, 2.1360, 2.1440), "red", 1, (4, 4, 4, 4), on, at, run, runOn, px)
FREAR = lambda at=0, on=None: PHX(h(F3, 2.1358, 2.1442), CAV_C, 1, (2, 2, 2), on, at, px=7)
CAVS = lambda at=0, on=None, px=7: [PHX(h(F1, 2.1347, 2.1357), CAV_C, 1, (3, 3), on, at, px=px), PHX(h(F1, 2.1443, 2.1453), CAV_C, 1, (3, 3), on, at, px=px)]
FRA = lambda at=0: [FVAN(at), FMAIN(at), FREAR(at)] + CAVS(at)
WOODS = lambda at=0, on1=None, on2=None, t=False, op=0.62: [dict(zone(WOOD_W, "아쟁쿠르 숲" if t else None, at, on1, WOOD_C), op=op, dy=95), dict(zone(WOOD_E, "트람쿠르 숲" if t else None, at, on2, WOOD_C), op=op, dy=95)]
MUDZ = lambda at=0, on=None, t=None, op=0.38: dict(zone(MUD, t, at, on, "#6b4a2b"), op=op)
VIL = lambda: [LOCK("azincourt", 0), LOCK("tramecourt", 0)]
CH_W = [[2.1352, 50.4632], [2.1358, 50.4614]]
CH_E = [[2.1448, 50.4632], [2.1442, 50.4614]]
BK_W = [[2.1360, 50.4614], [2.1378, 50.4632]]
BK_E = [[2.1440, 50.4614], [2.1422, 50.4632]]
VO_W = [[2.1361, 50.4610], [2.1382, 50.4632]]
VO_E = [[2.1440, 50.4610], [2.1418, 50.4632]]
RAID = [[2.1290, 50.4615], [2.1300, 50.4560], [2.1400, 50.4528]]

LEG = [{"icon": "ally", "text": "잉글랜드군", "color": ENG_C}, {"icon": "enemy", "text": "프랑스군", "color": FRA_C}]
LEG_F = LEG + [{"icon": "line", "text": "잉글랜드 궁수", "color": ARC_C}, {"icon": "line", "text": "프랑스 기병", "color": CAV_C}, {"icon": "line", "text": "숲 · 대열은 모식", "color": WOOD_C}]


def mv(view, base, leg, scale, dem=False, tilt=0):
    def f(n, items, flight=None, vil=True, **kw):
        vis = {k: kw.pop(k) for k in ("counters", "tone", "stamp", "hud", "flightDur") if k in kw}
        if flight:
            vis["flight"] = flight
        sc(n, m(flight[0] if flight else view, view, (base() if vil else [x for x in base() if x.get("k") != "lock"]) + items, tilt=tilt, **({"demSea": True} if dem else {}), **vis), legend=leg, scale=scale, **kw)
    return f


N = lambda: []
RV = lambda: [RIV(SOMME)]
EUR = mv("europe", N, LEG, "200 km")
FRAN = mv("france", N, LEG, "200 km")
CHAN = mv("channel", N, LEG, "100 km")
BRIT = mv("britain", N, LEG, "100 km")
NORM = mv("norm", RV, LEG, "50 km")
EST = mv("est", N, LEG, "10 km")
SOM = mv("som", RV, LEG, "20 km")
BEND = mv("bend", RV, LEG, "10 km")
NORTH = mv("north", RV, LEG, "20 km")
FIELD = mv("field", lambda: WOODS() + VIL(), LEG_F, "500 m", True, 8)
WIDEF = mv("wide_f", lambda: WOODS(), LEG_F, "1 km", True, 6)
CLOSE = mv("close", lambda: WOODS() + [MUDZ()], LEG_F, "200 m", True, 8)
A = lambda n, img, title, sub=None, date=None, vis=None, **kw: sc(n, ai(img, lower={**({"date": date} if date else {}), "title": title, **({"sub": sub} if sub else {})}, **(vis or {})), label="재연 일러스트", **kw)
PHO = lambda n, key, text=None, on=None, pos="50% 40%", vis=None, **kw: sc(n, ph(key, pos=pos, marks=[mk(text, 0.5, 0.12, on)] if text else None, **(vis or {})), label=plabel(key), **kw)
RIV = lambda path, at=0, on=None: dict(line(path, at, RIV_C, on), glow=False)
QUESTION = "굶주리고 병든 군대는\n어떻게 프랑스 귀족들을\n진흙 속에 멈춰 세웠을까"
MID = []

# ===== 제1막 · 콜드 오프닝 =====
FIELD(1, [MUDZ(0.3)] + ENA(at=0.4) + [FVAN(0.5), FMAIN(0.6)], flight=["europe", "norm", "north", "field"], flightDur=5.0, hud=True, vil=False,
      date="1415. 10. 25", clock="아침", hook={"hud": [HUD("1415년 10월 25일", "아쟁쿠르의 들판", "북프랑스", on="아쟁쿠르의")]}, sfx=SW(0) + PING(2.6), src=[1])
A(1, "muddy_field", "밤새 내린 비", "갓 갈아엎은 밭", src=[1, 3])
CLOSE(1, ENA(px=9) + [FVAN(0.1, run=120, runOn="밟고", px=9), FMAIN(0.2, run=60, runOn="밟고", px=9)], src=[1])
A(1, "knights_stumble", "느려지는 걸음", sfx=[{"id": "wind", "at": 0.2, "db": -32}], src=[1])
sc(1, punch("그런데 이상한 점"))
A(1, "steel_armour", "온몸을 감싼 강철 갑옷", "프랑스 귀족들", src=[3, 10])
FIELD(2, ENA() + [badge("king", "굶주림 · 이질", ENG_C, on="이질에", dy=90)], vil=False, hook={"hud": [HUD("보름 넘게", "걸어서 행군", "먹을 것은 바닥", on="보름")]}, src=[1, 2])
sc(1, cmp("잉글랜드군", "6천~9천", "프랑스군", "1만 2천~2만 4천"), src=[1])
sc(2, black("프랑스의 승리?", "결과는 정반대"), hook={"neg": {"text": "프랑스의 승리", "on": "프랑스가 이길", "xOn": "정반대였죠"}}, src=[1])
PHO(1, "vigils", "쓰러진 프랑스군 약 6천 명", "쓰러진", src=[1])
FIELD(1, ENA() + [FVAN(), FMAIN()], hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "굶주린 군대가 이긴 날", "sub": "아쟁쿠르 전투 · 1415년", "at": 0, "q": pin("vigils")}, flash=True)
next_act()

# ===== 제2막 · 유리로 된 왕 =====
sc(2, globe([1.88, 50.25], [2.14, 50.46], [[1.88, 50.25], [2.14, 50.46]], [{"ll": [1.88, 50.25], "text": "크레시 · 1346", "on": "크레시를"}], on="크레시를", dur=3.6, zoom={"to": 2.6, "at": 0.1, "dur": 1.6}),
   pauseBefore=0.5, chapter={"num": "제2막", "title": "유리로 된 왕"}, date="1346", sfx=SW(0), src=[1])
FRAN(2, [LOCK("poitiers", on="푸아티에에서는"), badge("poitiers", "프랑스 왕이 포로로", FRA_C, on="포로로", dy=75)], date="1356", src=[2])
FRAN(1, [dict(zone([[-1.8, 47.2], [0.8, 46.9], [2.2, 45.6], [1.6, 43.9], [-1.4, 43.4]], "잉글랜드 땅", on="사분의", color=ENG_C), op=0.5), LOCK("calais", 0.2)], counters=[cnt(25, "%", "프랑스 땅 가운데", on="사분의")], date="1360", src=[2])
FRAN(2, [LOCK("calais", on="칼레와"), dict(zone([[-1.3, 45.4], [-0.3, 45.2], [-0.2, 44.3], [-1.3, 44.1]], "가스코뉴", on="가스코뉴의", color=ENG_C), op=0.6)], date="1375", src=[2])
FRAN(2, [LOCK("paris", on="샤를", text="파리 · 샤를 6세"), badge("paris", "마음의 병", FRA_C, on="마음의", dy=75)], date="1392", src=[5])
PHO(1, "madness", "제 편을 베는 왕", "베었습니다", src=[5, 6])
A(2, "glass_king", "유리로 된 왕", "샤를 6세", src=[5])
A(1, "iron_rods", "옷 속의 쇠막대", "전해지는 이야기", src=[5])
FRAN(2, [LOCK("paris", 0, "파리"), red_a([[5.0, 47.3], [2.6, 48.7]], on="친척들이", w=0.9), red_a([[1.9, 47.0], [2.3, 48.6]], on="다투기", w=0.9)], src=[5])
PHO(2, "murder", "왕의 동생이 살해되다", "살해됩니다", date="1407. 11. 23", clock="밤", src=[7])
FRAN(2, [LOCK("orleans", on="아르마냐크파와", text="아르마냐크파"), LOCK("dijon", on="부르고뉴파였죠", text="부르고뉴파"), dict(clash([3.4, 47.6], on="싸웠습니다", size=0.9))], date="1410", src=[5])
FRAN(2, [LOCK("orleans", 0, "아르마냐크파"), LOCK("dijon", 0, "부르고뉴파"), badge([3.4, 47.6], "한 나라 · 두 군대", "#111", on="둘이", dy=110)], src=[5])
CHAN(2, [LOCK("london", on="잉글랜드", text="런던 · 헨리 5세")], date="1413", src=[2])
PHO(1, "henry5", "아직 20대의 왕", "이십", pos="50% 25%", src=[2])
BRIT(1, [LOCK("shrews", on="싸움터에서"), badge("shrews", "얼굴에 화살", ENG_C, on="화살을", dy=80)], date="1403", src=[13])
FRAN(3, [LOCK("orleans", on="갈라진", text="아르마냐크파"), LOCK("dijon", on="갈라진", text="부르고뉴파"), badge([-1.4, 51.8], "지금이 기회다", ENG_C, 0.2, -30), dash_b([[-0.6, 51.2], [1.4, 49.2]], on="갈라진")], date="1414")
sc(2, doc("헨리가 내민 요구", ["옛 프랑스 왕의 밀린 몸값 160만 크라운", "공주 카트린과 결혼", "지참금 200만 크라운"], "협상", "협상 기록 요지"), src=[1])
CHAN(1, [LOCK("london", 0, "런던"), LOCK("paris", 0, "파리"), dash_b([[-0.1, 51.4], [2.25, 49.0]], on="카트린과")], counters=[cnt(200, "만 크라운", "헨리가 부른 지참금", on="이백만")], src=[1])
sc(2, cmp("헨리의 요구", "200만", "프랑스의 제안", "60만"), src=[1])
CHAN(2, [LOCK("london", 0, "런던"), badge("london", "전쟁 세금 허락", ENG_C, on="세금을", dy=80)], date="1414. 12", src=[1])
CHAN(1, [LOCK("southampton", 0.1), blue_a(TO_HARF, on="함대가", w=1.2)], date="1415. 8", sfx=SW(0.2), src=[1, 4])
A(2, "fleet", "바다를 건너는 함대", "대부분은 장궁을 든 궁수", date="1415년 8월", vis={"counters": [cnt(12000, "명", "잉글랜드군 · 안팎", on="만 이천")]}, src=[1, 8])
next_act()

# ===== 제3막 · 여드레치 식량 =====
EST(2, [blue_a([[-0.28, 49.60], [0.05, 49.515]], on="잉글랜드군은", w=1.0), LOCK("harfleur", on="아르플뢰르였죠")], pauseBefore=0.5, chapter={"num": "제3막", "title": "여드레치 식량"}, date="1415. 8. 13", sfx=SW(0), src=[1, 8])
CHAN(1, [LOCK("harfleur", 0), dash_b(TO_HARF, on="병력과"), LOCK("southampton", 0)], src=[8])
EST(2, [LOCK("harfleur", 0)], counters=[cnt(100, "명", "처음 수비병", on="백"), cnt(300, "명", "급히 달려온 병력", on="삼백")], src=[8])
EST(2, [LOCK("harfleur", 0), ring("harfleur", 3.2, None, "#ffd400", 0.2), badge("harfleur", "며칠이면 떨어질 거다", ENG_C, on="며칠이면", dy=85)], date="1415. 8. 18", src=[8, 9])
EST(1, [LOCK("harfleur", 0), ring("harfleur", 3.2, None, "#ffd400", 0)], counters=[cnt(400, "명", "성안 수비병", on="사백"), cnt(35, "일", "버틴 시간", on="한 달")], src=[8])
sc(1, weapon([{"kind": "cannon", "x": 0.25, "y": 0.64, "w": 480, "label": "공성 대포", "sub": "잉글랜드군 12문", "at": 0.1}], shots=[{"from": 0, "to": [0.84, 0.56], "n": 3, "gap": 0.8, "dur": 1.5, "kind": "shell", "on": "성벽을"}],
             title="성벽을 두드린 대포 12문", bg="blueprint"), date="", src=[8])
A(2, "siege_camp", "진짜 적은 이질이었다", "강어귀의 잉글랜드 진영", date="1415년 9월", src=[8])
EST(2, [LOCK("harfleur", 0), ring("harfleur", 5.0, None, "#b5852b", on="병이"), badge("harfleur", "피의 설사", "#111", on="피의", dy=85)], date="1415. 9", src=[8])
EST(1, [LOCK("harfleur", 0)], clip=CLIP("『헨리 5세의 행적』 · 요지 · 재구성", "칼보다 [[이질이]]\n더 많은 병사를 데려갔다", on="칼보다", pos="right"), src=[9])
EST(3, [LOCK("harfleur", 0), ring("harfleur", 3.2, None, "#ffd400", 0), badge("harfleur", "9월 23일까지 구원군이 없으면", FRA_C, on="구월", dy=85)], src=[8])
NORM(1, [LOCK("harfleur", 0), dash_r([[2.3, 49.1], [1.3, 49.4]], on="구원군은"), mark([1.3, 49.4], "red", text="오지 않음", on="않았습니다")], src=[8])
A(2, "harfleur_gate", "문을 연 아르플뢰르", date="1415년 9월 22일", src=[8])
CHAN(1, [LOCK("harfleur", 0), blue_a([[-0.05, 49.65], [-0.75, 50.25], [-1.35, 50.75]], on="배에", w=0.9)], counters=[cnt(1300, "명", "고향으로 간 병자 · 남짓", on="천삼백여")], date="1415. 9. 22", src=[8, 9])
EST(2, [unit("harfleur", "잉글랜드 수비대", "blue", 0.1, pulse=True)], counters=[cnt(1200, "명", "남겨 둔 병력", on="천이백")], src=[8, 9])
EST(1, [unit("harfleur", "남은 군대", "blue", 0)], counters=[cnt(6000, "명", "적게 보면", on="육천"), cnt(9000, "명", "많이 보면", on="구천")], src=[1, 8])
NORM(2, [LOCK("harfleur", 0), dash_b([[0.15, 49.6], [-0.75, 50.2]], on="배를"), badge("harfleur", "어떻게 해야 할까?", "#111", 0.2, 75)], src=[9])
NORM(2, [LOCK("harfleur", 0), LOCK("calais", on="칼레까지"), dash_b(DIRECT, on="걸어서")], src=[1])
A(2, "henry_ride", "내 왕국을 내가 걷는다", "헨리 5세")
NORM(2, [LOCK("harfleur", 0), LOCK("calais", 0), dash_b(DIRECT, 0)], counters=[cnt(8, "일", "챙긴 식량", on="식량도")], src=[10, 11])
NORM(2, [LOCK("harfleur", 0), blue_a(R1, on="떠납니다", w=1.1), LOCK("blanche", on="블랑슈타크")], date="1415. 10. 8", src=[1, 11])
SOM(2, [LOCK("blanche", 0), badge("blanche", "에드워드 3세의 여울 · 1346", "#111", on="에드워드", dy=80)], src=[11])
SOM(3, [unit([1.60, 50.02], "잉글랜드군", "blue", 0), LOCK("blanche", 0.1), mark("blanche", "red", text="프랑스군이 막음", on="막고")], date="1415. 10. 13", src=[10])
SOM(1, [unit([1.60, 50.02], "잉글랜드군", "blue", 0), mark("blanche", "red", text="막힘"), blue_a(R2, on="동쪽으로", w=1.1)], src=[1])
next_act()

# ===== 제4막 · 멀어지는 칼레 =====
MID.append(nid())
NORM(1, [LOCK("calais", 0.1), blue_a(R2, 0.2, 1.0), dash_r([[2.4, 49.95], [1.95, 50.80]], on="멀어진다는")], pauseBefore=0.5, chapter={"num": "제4막", "title": "멀어지는 칼레"}, sfx=SW(0))
SOM(2, [blue_a(R2, 0.1, 1.1), LOCK("abbeville", on="아브빌과"), LOCK("amiens", on="아미앵을"), red_a(F_SIDE, on="나란히", w=1.0), mark([2.62, 49.90], "red", text="막힘", on="막혀")], src=[1, 2])
SOM(2, [blue_a(R2, 0, 1.1), unit([2.46, 49.86], "굶주린 잉글랜드군", "blue", 0.1, pulse=True)], counters=[cnt(0, "일치", "남은 식량", frm=8, on="바닥을")], src=[2, 10])
A(2, "rain_march", "차가운 비 속의 행군", "1415년 10월", src=[3])
SOM(2, [unit([2.46, 49.86], "잉글랜드군", "blue", 0), badge([2.46, 49.86], "기병으로 궁수를 짓밟는다", FRA_C, on="기병으로", dy=85), red_a(F_SIDE, 0, 1.0)], src=[10])
A(2, "cutting_stakes", "말뚝을 깎는 궁수들", date="1415년 10월 17일", src=[10])
sc(1, doc("헨리의 명령", ["궁수마다 나무 말뚝 하나씩", "길이 약 180cm", "양쪽 끝을 뾰족하게"], "10월 17일", "연대기 요지"), src=[10])
SOM(2, [unit([2.46, 49.86], "말뚝을 든 궁수들", "blue", 0), badge([2.46, 49.86], "8일 뒤를 지킬 나무토막", ENG_C, on="여드레", dy=85)], date="1415. 10. 17", src=[10])
BEND(2, [LOCK("peronne", 0.2)], src=[1])
BEND(1, [LOCK("peronne", 0), dict(line(SOMME[10:18], 0.1, "#ffd400", on="휘어"), glow=True)], src=[1])
BEND(1, [LOCK("peronne", 0), red_a(F_OUT, on="바깥쪽", w=1.1), blue_a(R2B, on="지름길로", w=1.3)], src=[10], sfx=SW(0.3))
BEND(1, [LOCK("voyennes", on="부아옌"), blue_a(R2B, 0, 1.2)], date="1415. 10. 19", src=[1, 2])
A(1, "somme_crossing", "드디어 건넜다", "솜강의 얕은 여울", date="1415년 10월 19일", src=[1, 2])
BEND(1, [unit("voyennes", "잉글랜드군 · 건넘", "blue", 0.1, pulse=True)], counters=[cnt(11, "일", "아르플뢰르를 떠난 뒤", on="열하루")], src=[2])
A(2, "heralds_challenge", "프랑스 전령들의 도전", date="1415년 10월 20일", src=[9, 10])
NORTH(1, [blue_a(R3, on="북쪽으로", w=1.2)], date="1415. 10. 20", src=[1])
NORTH(1, [blue_a(R3, 0, 1.1), LOCK("azin_w", on="막히죠")], counters=[cnt(75, "km", "칼레까지 · 남짓", on="칠십오")], date="1415. 10. 24", src=[2])
WIDEF(1, [unit("maison", "잉글랜드군", "blue", 0.1), PHX(h(50.4690, 2.1330, 2.1470), "red", 1, (5, 6, 6, 5), on="프랑스")], date="1415. 10. 24", clock="저녁", sfx=PING(0.4), src=[1])
NORM(2, [blue_a(R1, 0, 1.0), blue_a(R2, 0.2, 1.0), blue_a(R2B, 0.3, 1.0), blue_a(R3, 0.4, 1.0), LOCK("harfleur", 0)], counters=[cnt(400, "km", "걸어온 길 · 약", on="사백"), cnt(17, "일째", "여드레면 된다던 길", on="열이레째")], src=[1])
WIDEF(2, [unit("maison", "잉글랜드군", "blue", 0), PHX(h(50.4690, 2.1330, 2.1470), "red", 1, (5, 6, 6, 5))], tone="night", clock="밤", sfx=[{"id": "wind", "at": 0.2, "db": -32}], src=[1, 3])
WIDEF(3, [unit("maison", "침묵하는 진영", "blue", 0), PHX(h(50.4690, 2.1330, 2.1470), "red", 1, (5, 6, 6, 5))], tone="night", clip=CLIP("헨리의 명령 · 요지 · 재구성", "밤새 [[아무 소리도]]\n내지 마라", on="밤새", pos="right"), src=[1, 9])
WIDEF(1, [unit("maison", "침묵하는 진영", "blue", 0), dash_r([[2.1395, 50.4675], [2.1415, 50.4510]], on="기습이"), PHX(h(50.4690, 2.1330, 2.1470), "red", 1, (5, 6, 6, 5))], tone="night", src=[1, 9])
A(2, "silent_camp", "침묵의 밤", "잉글랜드 진영", date="1415년 10월 24일", src=[1])
A(2, "french_camp", "프랑스 진영의 밤", date="1415년 10월 24일")
WIDEF(1, [unit("maison", "헨리 5세", "blue", 0), LOCK("frcamp", 0.1), badge("frcamp", "왕관을 쳐 떨어뜨리겠다", FRA_C, on="왕관을", dy=85)], tone="night", counters=[cnt(18, "명", "맹세한 기사", on="열여덟")], src=[9])
FIELD(1, [MUDZ(on="진흙밭", t="진흙밭"), FVAN()] + ENG(E1), tone="night")
next_act()

# ===== 제5막 · 삼백 미터의 진흙 =====
MID.append(nid())
FIELD(2, [], flight=["north", "wide_f", "field"], flightDur=3.2, pauseBefore=0.5, chapter={"num": "제5막", "title": "300미터의 진흙"}, date="1415. 10. 25", clock="아침", sfx=SW(0), src=[1])
FIELD(1, WOODS(0, "아쟁쿠르", "트람쿠르", True, 0.3), src=[1])
FIELD(1, [BOX(2.1351, 2.1449, 50.4611, 50.4613, "#ffd400", on="폭은")], counters=[cnt(700, "m", "들판의 폭 · 약", on="칠백")], src=[1])
A(2, "ploughed_mud", "갈아엎은 밭", "밤새 퍼부은 비", src=[1, 3])
FIELD(1, [MUDZ(0.1, t="진흙밭", op=0.55)], src=[1])
FIELD(2, ENG(E1, on="기사") + ARC(E1, on="궁수"), counters=[cnt(1000, "명", "말에서 내린 기사 · 약", on="기사"), cnt(5000, "명", "궁수 · 약", on="오천")], src=[1])
FIELD(2, ENA(E1) + [badge([2.1452, E1], "요크", ENG_C, on="요크", dy=-60), badge([2.1345, E1], "카모이스", ENG_C, on="카모이스", dy=-60), badge([2.1400, E1], "왕", "#b8860b", on="왕이", dy=-60)], src=[1])
PHO(1, "gilbert", "진흙 위에 선 왕", "진흙을", pos="50% 45%")
FIELD(2, ENA(E1), vil=False, clip=CLIP("부르고뉴 쪽 연대기 · 요지 · 재구성", "적은 너희 [[손가락을]]\n잘라 버리겠다고 한다", on="손가락을", pos="right"), src=[1])
A(1, "archers_resolve", "물러설 곳 없는 궁수들")
FIELD(3, ENA(E1) + [FVAN(on="앞"), FMAIN(on="삼천"), FREAR(on="말")], counters=[cnt(5000, "명", "제1대열 · 가까이", on="오천"), cnt(3000, "명", "제2대열", on="삼천")], src=[1])
sc(2, cmp("적게 보면", "1만 2천", "많이 보면", "2만 4천", "blue", "red"), src=[1])
FIELD(2, ENA(E1) + FRA() + [badge("frear", "왕이 없다", "#111", on="왕이", dy=-70)], src=[1])
FIELD(1, ENA(E1) + FRA() + [badge("frear", "달브레 · 부시코", FRA_C, on="달브레와", dy=-70)], src=[1])
FIELD(2, ENA(E1) + FRA() + [badge("frear", "내가 맨 앞이다", FRA_C, on="앞에", dy=-70), red_a([[2.1385, F3], [2.1385, F1]], on="공작과", w=0.8), red_a([[2.1415, F3], [2.1415, F1]], on="백작들은", w=0.8)])
FIELD(2, ENA(E1) + FRA() + [dash_r([[2.1425, F1], [2.1425, 50.4670]], on="밀려납니다"), badge([2.1400, 50.4664], "활·석궁은 맨 뒤", "#111", on="맨", dy=-60)], src=[1])
FIELD(2, ENA(E1) + FRA(), counters=[cnt(3, "시간", "움직이지 않은 시간 · 넘게", on="세 시간")], src=[12, 14])
FIELD(2, ENA(E1) + FRA() + [badge("frear", "기다릴수록 유리하다", FRA_C, on="기다릴수록", dy=-70)], src=[10, 15])
FIELD(2, ENA(E1) + FRA() + [badge([2.1400, E1], "말뚝을 뽑아라", ENG_C, on="말뚝을", dy=-60)], clock="오전 11시 무렵", src=[1, 14])
FIELD(1, [PHX(h(E1, 2.1354, 2.1446), "blue", -1, (3, 3, 3, 3, 3), at=0, run=250, runOn="진흙을", px=7)] + FRA(), sfx=SW(0.3), src=[1, 12])
A(1, "carrying_stakes", "가장 위험한 순간", "말뚝을 뽑아 든 궁수들", src=[1])
FIELD(2, ENA() + [FVAN(), FMAIN(), FREAR()] + [badge("frear", "자리를 비운 기병", CAV_C, on="비우고", dy=-70)], src=[1, 2])
CLOSE(1, ENA(px=9) + [FVAN(px=9), BOX(2.13985, 2.14015, 50.4609, 50.4634, "#ffd400", on="삼백")], counters=[cnt(300, "m", "두 군대 사이 · 이내", on="삼백")], src=[12, 14])
CLOSE(1, ENA(px=9) + [FVAN(px=9)] + STK(on="말뚝을") + [badge([2.1360, E2], "다시 박은 말뚝", "#8a5a2b", on="박았죠", dy=70)], src=[1])
CLOSE(1, ENA(px=9) + [FVAN(px=9)] + STK() + [swarm(VO_W, ARC_C, 110, 1.6, on="화살을"), swarm(VO_E, ARC_C, 110, 1.6, on="화살을")], src=[1])
sc(1, weapon([], shots=[{"from": [0.16, 0.6], "to": [0.82, 0.62], "n": 10, "gap": 0.28, "dur": 1.5, "kind": "arrow", "on": "열 발"}], title="1분에 화살 10발 넘게", count={"text": "10발 넘게", "on": "열 발"}), date="", clock="", src=[2])
A(1, "arrow_volley", "쏟아지는 화살", date="1415년 10월 25일", src=[1, 2])
CLOSE(1, ENA(px=9) + STK() + [FVAN(px=9)] + CAVS(px=9) + [arr(CH_W, CAV_C, w=1.0, on="달려들죠"), arr(CH_E, CAV_C, w=1.0, on="달려들죠")], date="1415. 10. 25", clock="오전", src=[1], sfx=FAR(0.2))
CLOSE(1, WOODS(0, None, None, False, 0.5) + ENA(px=9) + STK() + [FVAN(px=9), badge([2.1330, 50.4625], "막힌 옆길", WOOD_C, on="숲이라", dy=-40), badge([2.1470, 50.4625], "막힌 옆길", WOOD_C, on="숲이라", dy=-40)], src=[1, 2])
A(1, "stakes_horses", "말뚝 앞에 멈춘 말들", src=[1])
CLOSE(2, ENA(px=9) + STK() + [FVAN(px=9), swarm(VO_W, ARC_C, 80, 1.4, at=0.1), swarm(VO_E, ARC_C, 80, 1.4, at=0.1), arr(BK_W, CAV_C, w=0.9, on="뒤돌아"), arr(BK_E, CAV_C, w=0.9, on="뒤돌아")], src=[1])
CLOSE(1, ENA(px=9) + STK() + [FVAN(px=9), clash([2.1380, 50.4633], on="보병", size=0.8), clash([2.1420, 50.4633], on="보병", size=0.8)], src=[1])
CLOSE(1, ENA(px=9) + STK() + [FVAN(px=9, run=90, runOn="주력인"), FMAIN(0.1, px=9, run=40, runOn="주력인")], src=[1])
A(1, "armour_mud", "27kg이 넘는 강철", vis={"counters": [cnt(27, "kg", "갑옷 무게 · 넘게", on="이십칠")]}, src=[12])
CLOSE(1, ENA(px=9) + STK() + [PHX(h(50.4626, 2.1362, 2.1438), "red", 1, (4, 5, 5, 5, 4), px=9), dict(MUDZ(0, t="헤집어진 진흙", op=0.5), dy=62)], src=[1])
A(1, "visor", "투구의 좁은 틈", src=[1])
CLOSE(2, ENA(px=9) + STK() + [PHX(h(50.4626, 2.1362, 2.1438), "red", 1, (4, 5, 5, 5, 4), px=9, run=70, runOn="걷는"), swarm(VO_W, ARC_C, 80, 1.4, at=0.1), swarm(VO_E, ARC_C, 80, 1.4, at=0.1)], counters=[cnt(300, "m", "진흙을 걸은 거리", on="삼백")], src=[12, 14])
sc(1, punch("더 무서운 일"))
CLOSE(1, ENA(px=9) + STK() + [PHX(h(50.4617, 2.1366, 2.1434), "red", 1, (5, 6, 6, 6, 5), px=9), red_a([[2.1400, 50.4648], [2.1400, 50.4624]], on="밀고", w=1.3)], src=[1])
CLOSE(1, ENA(px=9) + STK() + [PHX(h(50.4617, 2.1366, 2.1434), "red", 1, (6, 7, 7, 7, 6), px=9), swarm([[2.1356, 50.4650], [2.1385, 50.4615]], "red", 120, 1.8, on="깔때기"), swarm([[2.1444, 50.4650], [2.1415, 50.4615]], "red", 120, 1.8, on="깔때기")], src=[1])
CLOSE(1, ENA(px=9) + STK() + [PHX(h(50.4613, 2.1368, 2.1432), "red", 1, (7, 8, 8, 8, 7), px=9), clash([2.1400, 50.4610], on="닿았을", size=0.9)], src=[1])
A(2, "crush", "밀려 넘어지는 대열", src=[1])
CLOSE(1, ENA(px=9) + [PHX(h(50.4613, 2.1368, 2.1432), "red", 1, (7, 8, 8, 8, 7), px=9), badge([2.1400, 50.4620], "칼보다 무거운 무게", "#111", on="무게에", dy=-60)], src=[1])
CLOSE(2, ENG(px=9) + [PHX(h(50.4613, 2.1368, 2.1432), "red", 1, (7, 8, 8, 8, 7), px=9), arr([[2.1360, 50.4607], [2.1376, 50.4617]], ARC_C, w=1.0, on="손도끼와"), arr([[2.1440, 50.4607], [2.1424, 50.4617]], ARC_C, w=1.0, on="손도끼와")] + ARC(px=9), src=[1])
A(1, "archers_melee", "활을 내려놓은 궁수들", src=[1])
PHO(1, "walsingham", "뒤집힌 세상", "뒤집힌", pos="50% 45%", src=[1])
CLOSE(2, ENA(px=9) + [PHX(h(50.4613, 2.1368, 2.1432), "red", 1, (7, 8, 8, 8, 7), px=9), LOCK("king", 0.2), badge("king", "쓰러진 동생을 지키다", ENG_C, on="동생", dy=80)], src=[1])
A(2, "king_fight", "왕의 투구를 내리친 도끼", "헨리 5세", src=[1, 14])
sc(1, punch("맹세가 이뤄질 뻔했다"), src=[9])
CLOSE(1, ENA(px=9) + [PHX(h(50.4613, 2.1368, 2.1432), "red", 1, (6, 7, 7, 6), px=9), LOCK("york", 0.1), badge("york", "요크 공작과 부하 90명", "#111", on="요크", dy=80)], src=[1, 16])
FIELD(2, ENA() + [badge([2.1400, 50.4636], "앞 두 대열이 무너지다", FRA_C, on="무너져", dy=-1), FREAR()], counters=[cnt(3, "시간", "싸움이 이어진 시간 · 약", on="세 시간")], clock="오후", src=[1, 16])
next_act()

# ===== 제6막 · 왕의 명령 =====
MID.append(nid())
WIDEF(2, ENA(px=5) + [LOCK("bag", on="짐수레가"), FREAR()], pauseBefore=0.5, chapter={"num": "제6막", "title": "왕의 명령"}, date="1415. 10. 25", clock="오후", sfx=SW(0), src=[1])
WIDEF(2, ENA(px=5) + [LOCK("bag", 0), red_a(RAID, on="덮친", w=1.1), FREAR()], counters=[cnt(600, "명", "농민 · 약", on="육백")], src=[1])
FIELD(1, ENA() + [FREAR(0), red_a([[2.1385, F3], [2.1390, 50.4640]], on="모이는", w=0.9), red_a([[2.1415, F3], [2.1410, 50.4640]], on="모이는", w=0.9)], src=[1])
FIELD(2, ENA() + [FREAR(0), ring([2.1400, 50.4577], 0.14, "붙잡아 둔 포로", "#ffd400", on="포로가")], src=[1])
FIELD(1, ENA() + [FREAR(0), ring([2.1400, 50.4577], 0.14, None, "#ffd400", 0), red_a([[2.1400, 50.4655], [2.1400, 50.4625]], on="앞뒤로", w=1.0), red_a([[2.1400, 50.4568], [2.1400, 50.4598]], on="앞뒤로", w=1.0)], src=[1])
sc(2, black("왕의 명령", "포로를 죽여라"), src=[1])
A(2, "refusing_knights", "따르지 않으려 한 기사들", src=[1])
FIELD(2, ENA() + [ring([2.1400, 50.4577], 0.14, "확인되지 않은 희생", "#111", on="목숨을")], src=[1])
FIELD(2, ENA() + [FREAR(0), dash_r([[2.1400, F3], [2.1395, 50.4680]], on="물러가자")], src=[1])
WIDEF(2, ENA(px=5) + [red_a([[2.1530, 50.4690], [2.1480, 50.4685], [2.1425, 50.4650]], on="소식을", w=1.0), badge([2.1530, 50.4690], "브라반트 공작", FRA_C, on="브라반트", dy=-65)], src=[1, 17])
A(1, "brabant_cloth", "깃발을 뒤집어쓴 공작", "전해지는 이야기", src=[17])
FIELD(1, ENA() + [ring([2.1400, 50.4577], 0.14, "알아보지 못한 공작", "#111", on="공작인")], src=[17])
WIDEF(2, ENA(px=5) + [badge("mid", "공작 3명 · 대원수 달브레", FRA_C, on="공작", dy=-80)], counters=[cnt(6000, "명", "프랑스 쪽 전사자 · 약", on="육천")], clock="해 질 무렵", src=[1])
WIDEF(2, ENA(px=5), counters=[cnt(112, "명", "이름이 확인된 잉글랜드 전사자", on="백열두"), cnt(600, "명", "많게 적은 기록", on="육백")], src=[1])
PHO(1, "monstrelet", "부시코 원수 · 포로", "부시코", pos="50% 50%", src=[1, 18])
FRAN(2, [LOCK("paris", 0.1, "파리 · 1407"), badge("paris", "살해된 공작의 아들 · 샤를", FRA_C, on="살해된", dy=85)], date="1415", clock="", src=[1, 7, 18])
CHAN(1, [LOCK("london", 0.1, "런던"), red_a([[1.86, 50.95], [0.9, 51.2], [-0.05, 51.45]], on="잉글랜드에서", w=0.9)], counters=[cnt(25, "년", "포로로 보낸 세월", on="이십오")], src=[2])
A(1, "duke_poet", "포로가 된 시인", "오를레앙 공작 샤를", src=[2])
CHAN(2, [LOCK("calais", 0), LOCK("london", 0.1, "런던"), blue_a([[1.82, 50.97], [1.2, 51.15], [0.0, 51.45]], on="돌아와", w=1.1)], date="1415. 11. 23", src=[1])
FRAN(3, [LOCK("paris", 0, "파리"), LOCK("dijon", 0.1, "부르고뉴파"), red_a([[4.9, 47.45], [2.6, 48.75]], on="향하죠", w=1.0)], date="1415. 11", src=[1])
NORM(1, [blue_a([[-1.2, 50.6], [-0.6, 49.9], [0.1, 49.45]], 0.1, 1.1), LOCK([0.35, 49.35], on="노르망디로", text="노르망디"), blue_a([[0.5, 49.35], [1.1, 49.4]], on="하나씩", w=0.9)], date="1417", src=[2])
FRAN(1, [LOCK("troyes", on="트루아"), badge("troyes", "프랑스 왕의 후계자 · 헨리", ENG_C, on="후계자", dy=75)], date="1420. 5", src=[2])
PHO(1, "marriage", "헨리와 카트린", "카트린", pos="50% 35%", src=[2])
CHAN(1, [LOCK("london", 0, "런던"), LOCK("paris", 0, "파리"), badge([0.9, 50.2], "두 나라의 왕관", "#b8860b", on="왕관이", dy=-40)])
next_act()

# ===== 제7막 · 답 =====
FIELD(2, ENA(E1) + [FVAN(), FMAIN()], flight=["europe", "norm", "field"], flightDur=3.0, pauseBefore=0.5, chapter={"num": "제7막", "title": "답"}, date="1415. 10. 25", clock="", sfx=SW(0))
sc(1, text("답은 세 가지", "yellow"), src=[1])
FIELD(3, [FVAN(y=50.4624), FMAIN(), MUDZ(0, op=0.5)] + ENA() + [badge("frear", "첫째 · 땅", FRA_C, on="첫째", dy=-20)], src=[1])
CLOSE(2, ENA(px=9) + STK(0.1) + [FVAN(px=9), badge([2.1400, E2], "둘째 · 말뚝", "#8a5a2b", on="둘째", dy=80)], src=[10])
FIELD(2, ENA() + [FVAN(), FMAIN(), badge([2.1400, E2], "셋째 · 하나의 명령", ENG_C, on="셋째", dy=80)], src=[1])
FIELD(2, ENA() + [FVAN(), FMAIN(), FREAR(), badge("frear", "명령할 왕이 없다", "#111", on="명령할", dy=-70)], src=[1])
sc(1, punch("진흙이 이긴 게 아니다"))
CLOSE(2, ENA(px=9) + [FVAN(px=9, run=90, runOn="다만"), dict(MUDZ(0, t="똑같은 진흙", op=0.45), dy=-150)])
A(1, "mud_between", "그 땅을 읽은 쪽", "걸어 들어간 쪽")
PHO(2, "vigils", "몇 배를 이긴 기적?", "기적으로", src=[1])
sc(2, cmp("잉글랜드", "9천", "프랑스", "1만 2천"), src=[1])
WIDEF(1, [LOCK("mid", 0.1, "알려진 싸움터"), ring([2.1230, 50.4600], 0.5, "서쪽이라는 주장", "#ffd400", on="논쟁")], date="오늘날", src=[1])
A(1, "theatre", "무대 위의 아쟁쿠르", "셰익스피어 『헨리 5세』", src=[1])
FRAN(2, [LOCK("azin_w", 0.1, "아쟁쿠르 · 1415"), badge("france_c", "한꺼번에 사라진 귀족들", FRA_C, on="귀족들이", dy=30)], date="1415", src=[1])
PHO(2, "henry5", "1422년 세상을 떠나다", "세상을", pos="50% 25%", date="1422", src=[2])
NORM(2, [LOCK("harfleur", on="아르플뢰르에서")], date="1422", src=[2, 8])
A(2, "empty_crown", "끝내 오르지 못한 왕관", src=[2])
FRAN(1, [LOCK("orleans", on="잔", text="오를레앙 · 잔 다르크")], date="1429", src=[2])
FRAN(2, [LOCK("calais", on="칼레뿐이었습니다", text="칼레 · 마지막 땅")], date="1453", src=[2])
FIELD(1, [LOCK("mid", 0.1, "아쟁쿠르 들판")], date="오늘날", src=[1])
sc(1, {"type": "endcard", "title": "아쟁쿠르 들판에 쓰러진 모든 이들을 기억하며", "q": pin("vigils")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))


# ===== 재연 그림 — 실사풍 시네마틱 재연 (Cloudflare FLUX 무료 엔진) =====
RE = "Cinematic photorealistic historical reenactment, October 1415 northern France, flat autumn farmland and bare woods, overcast natural light, natural film color, 35mm documentary still, "
NOFLAG = ", no flags, no banners, no pennants, no crosses or emblems on any cloth or shield"
ENM = "early 15th century English men-at-arms in plate armour standing on foot, plain armour without symbols"
ENB = "early 15th century English longbowmen in muddy simple wool clothes and steel caps with tall yew longbows"
FRM = "early 15th century French men-at-arms on foot in full shining plate armour with visored bascinets, plain armour without symbols"
END = ", people seen from behind or at a distance, faces not identifiable, no blood, no gore, no modern national flags, no Union Jack, no tricolor, no text, no letters, no captions, no logos, no readable symbols, no religious figures depicted."
AI = {
    "muddy_field": RE + "early morning after a night of heavy rain, a wide freshly ploughed muddy field with water standing in the furrows between two dark woods, seen from low above the ground, no people" + END,
    "knights_stumble": RE + "a dense mass of " + FRM + " struggling knee-deep through thick mud in a ploughed field, some stumbling, seen from a distance" + NOFLAG + END,
    "steel_armour": RE + "rows of " + FRM + " waiting in the morning light, close view of polished steel shoulders and helmets from behind" + NOFLAG + END,
    "glass_king": "Cinematic photorealistic historical reenactment, about 1400, a richly dressed medieval king sitting alone and very still in a tall chair in a dim stone chamber, wrapped in thick blankets, cold window light on his back, seen from behind, 35mm documentary still" + END,
    "iron_rods": "Cinematic photorealistic still life, about 1400, thin iron rods laid beside a heavy medieval velvet robe on a wooden table with needle and thread, candlelight, 35mm documentary still, no people" + END,
    "fleet": "Cinematic photorealistic historical reenactment, August 1415, hundreds of wooden cog ships with plain undyed sails crossing a grey-blue sea, seen from a high distance, 35mm documentary still" + NOFLAG + END,
    "siege_camp": "Cinematic photorealistic historical reenactment, September 1415, a crowded medieval army camp of plain canvas tents in hot marshland beside a river estuary, exhausted soldiers lying in the shade, walled town far away, seen from a distance" + NOFLAG + END,
    "harfleur_gate": "Cinematic photorealistic historical reenactment, September 1415, the battered gate of a walled medieval harbour town opening, broken stone walls, a small group of townsmen walking out toward waiting soldiers, seen from far behind" + NOFLAG + END,
    "henry_ride": RE + "a young king in plate armour and a plain dark red cloak on horseback leading a long thin column of soldiers along a country road, seen from behind" + NOFLAG + END,
    "rain_march": RE + "a long column of tired " + ENB + " trudging along a muddy road in cold rain, leaning on each other, seen from behind" + NOFLAG + END,
    "cutting_stakes": RE + ENB + " at the edge of a wood sharpening long wooden stakes with axes, piles of wood chips on the ground, seen from behind" + NOFLAG + END,
    "somme_crossing": RE + "soldiers and horses wading across a shallow marshy river on a broken causeway of earth and branches, reeds and grey sky, seen from a distance" + NOFLAG + END,
    "heralds_challenge": RE + "three mounted medieval heralds in plain cloaks riding up to a small group of armoured soldiers on an open road, seen from behind at a distance" + NOFLAG + END,
    "silent_camp": RE + "night, heavy rain, soldiers sitting silently under trees and dripping hedges near an orchard village, very few small fires, dark blue light, seen from a distance" + NOFLAG + END,
    "french_camp": RE + "night, a huge medieval army camp with many bright campfires and large plain tents across a field, crowds of armoured men around the fires, seen from a distance" + NOFLAG + END,
    "ploughed_mud": RE + "close low view of deep wet plough furrows filled with rainwater and heavy clay mud with boot prints, two dark woods on the horizon, no people" + END,
    "archers_resolve": RE + "a line of " + ENB + " standing shoulder to shoulder in a muddy field facing a distant army, seen from behind" + NOFLAG + END,
    "carrying_stakes": RE + ENB + " walking forward across a muddy ploughed field carrying long sharpened wooden stakes on their shoulders, seen from behind" + NOFLAG + END,
    "arrow_volley": RE + "a dense volley of thousands of arrows arcing through a grey sky over a narrow muddy field between two woods, seen from the side at a great distance" + NOFLAG + END,
    "stakes_horses": RE + "war horses with armoured riders halting and rearing in front of a hedge of sharpened wooden stakes set at an angle in mud, seen from a distance" + NOFLAG + END,
    "armour_mud": RE + "close view of steel plate leg armour sinking in thick brown mud while walking, only legs visible" + END,
    "visor": RE + "close view of the narrow eye slit of a closed steel bascinet helmet wet with rain, head bowed, mud splashes, face not visible" + END,
    "crush": RE + "an extremely crowded mass of " + FRM + " pressed together in a narrow muddy field, men in front falling, seen from a high distance" + NOFLAG + END,
    "archers_melee": RE + ENB + " with hatchets and wooden mallets running lightly over mud toward slow armoured men, seen from behind at a distance" + NOFLAG + END,
    "king_fight": RE + "a king in plate armour with a thin gold crown around his helmet standing over a fallen companion and raising his sword against several armoured men, seen from behind at a distance" + NOFLAG + END,
    "refusing_knights": RE + "a group of " + ENM + " standing with lowered swords and turned away, heavy silence, late afternoon light on a muddy field, seen from behind" + NOFLAG + END,
    "brabant_cloth": RE + "an armoured rider on a galloping horse wearing a piece of plain dark cloth with a hole cut for the head over his armour, a few riders far behind him, seen from behind" + NOFLAG + END,
    "duke_poet": "Cinematic photorealistic historical reenactment, about 1430, a nobleman in a plain dark robe writing with a quill at a wooden table beside a narrow stone castle window, seen from behind, soft window light, 35mm documentary still" + END,
    "mud_between": RE + "high aerial view of a narrow muddy ploughed field between two woods, a thin line of soldiers at one end and a huge dense mass of armoured men at the other end" + NOFLAG + END,
    "theatre": "Cinematic photorealistic historical reenactment, about 1600, a round open-air wooden playhouse full of spectators seen from the back row, an actor in armour on the stage far away, afternoon light" + NOFLAG + END,
    "empty_crown": "Cinematic photorealistic still life, 1422, a medieval gold crown resting on a dark velvet cushion in an empty dim stone hall, a single beam of window light, 35mm documentary still, no people" + END,
    # 썸네일 배경: 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright daylight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Agincourt 1415. High aerial angle: a huge dense mass of French knights in shining steel plate armour on foot stuck in a wide brown muddy ploughed field between two green woods, a thin line of English longbowmen behind sharpened wooden stakes shooting a volley of arrows at them. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags, no flags or banners, no crosses.",
    "thumb_bg2": "Epic historical war illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: medieval English longbowmen in the foreground seen from behind, standing behind a row of sharpened wooden stakes and drawing tall bows, French knights in shining steel armour struggling knee-deep in brown mud toward them, blue sky. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags, no flags or banners, no crosses.",
    "thumb_bg3": "Epic historical war illustration, bright afternoon light, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a medieval king in shining plate armour with a thin gold crown on his helmet standing in a muddy battlefield and pointing with his arm, seen from behind, groups of disarmed armoured knights sitting on the ground in front of him, blue sky with white clouds. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags, no flags or banners, no crosses.",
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
# target_sec: 승현 eleven_v3 실측(EP16 7,951자 = 19:31 → 초당 약 6.79자) → 미리보기 실측으로 갱신
board = {"title": "굶주린 군대가 이긴 날: 아쟁쿠르 전투", "subtitle": "굶고 병든 군대가 프랑스 귀족들을 진흙 속에 멈춰 세운 날 · 1415년",
         "lang": "ko", "sub_max": 18, "sub_ideal": 14, "voice": "0mlAtfsvMzFpppUuNWkV", "tts_model": "eleven_v3", "tempo": 1.0, "max_pause": 0.65,
         "look": "archive", "sub_style": "dark", "map_tone": "day", "card_max": 0.25,
         "tts_mode": "act", "style": 2, "sfx_policy": "doc", "bgm_rel_db": -24, "sync_limit": 0.5,
         "target_sec": round(chars / 6.79), "midrolls": MID, "land": LAND, "places": P, "views": V, "music": music, "ai_images": AI, "scenes": S}
(HERE / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
types = collections.Counter(s["visual"]["type"] for s in S)
CARD = {"text", "black", "document", "compare", "bars", "checklist", "reasons", "punch", "quotes"}
print("scenes", len(S), "chars", chars, "target", board["target_sec"], "mid", MID, "chap", [sid(i) for i in chap],
      "ai", len(AI), "pins", len(PINS), dict(types))
print("map %.0f%% · card %.0f%%" % (100 * types["map"] / len(S), 100 * sum(types[k] for k in CARD) / len(S)))
