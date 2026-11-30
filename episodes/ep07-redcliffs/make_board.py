# EP07 (한국어 《격전의 세계사》) 적벽대전 (208) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식(look archive · sub_style dark · map_tone day · date/clock/legend · clip · 지도 60%↑ · 글자 카드 25%↓)
#       + DocuKit(research.md · src · globe · weapon · punch · counters · stamp · ring) + 승현 eleven_v3 · tempo 1.0 · max_pause 0.65 + 롱폼·후킹·말투 표준
# 막 번호: Act 1 = 콜드 오프닝(0~60초), Act 2~7 = 본편 → 장면 "act" 1~7 = act1.mp3~act7.mp3
# 전장: 적벽(후베이성 츠비시 · 남쪽 기슭) ↔ 오림(북쪽 기슭) — 위치 자체가 논쟁 중이라 근접 지도는 모식 (강폭 약 1.8km · 강 방향은 남서→북동)
# 조조 함대·진영·화공선 출발점·화용도 경로 좌표는 개략 — 추정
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
    ("이백팔년", "208년"), ("이백구년", "209년"), ("이백십년", "210년"), ("이백년", "200년"),
    ("수군 팔십만", "수군 80만"), ("팔십만", "80만"), ("정예병 오만만", "정예병 5만만"), ("오만이 아니라 삼만", "5만이 아니라 3만"),
    ("약 오만 명", "약 5만 명"), ("이 삼만", "이 3만"), ("이만이", "2만이"), ("십오만", "15만"), ("칠팔만", "7~8만"), ("이십만", "20만"),
    ("화살 십만 개", "화살 10만 개"), ("십만 명", "10만 명"), ("각각 만 명쯤", "각각 1만 명쯤"),
    ("열여섯 배", "16배"), ("열 척", "10척"), ("배 스무 척", "배 20척"), ("기병 오천 명", "기병 5천 명"),
    ("삼백 리", "300리"), ("십여 리", "10여 리"), ("유월", "6월"), ("팔 년 전", "8년 전"),
    ("백육십 킬로미터", "160km"), ("천 년", "1천 년"),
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


def checklist(title, items):
    return {"type": "checklist", "title": title, "items": items}


def ranks(profile, vs=None, title=None, labels=None, **kw):
    """정면 전열 대열 (Hook.tsx PhalanxTroops) — profile: 열마다 대열 깊이 · gr = 앞쪽(파랑 = 연합군) · pe = 상대(빨강 = 조조군)"""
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


def weapon(units, shots=None, title=None, sub=None, count=None, bg="sea"):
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
    "chibi": ("File:Chibi.jpg", "츠비시 근처 장강 가 절벽의 '적벽' 글씨 · 적벽 전장의 유력 후보지", ("적벽 절벽 글씨", "후베이성 츠비시")),
    "caocao": ("File:Cao Cao scth.jpg", "조조 초상 · 명나라 『삼재도회』 (약 1607년)", ("조조 초상", "1607년 무렵")),
    "sunquan": ("File:Sun Quan Tang.jpg", "손권 · 당나라 염립본 전 『역대제왕도』 부분", ("손권", "7세기 그림")),
    "poem": ("File:Long Corridor-曹操赋诗.JPG", "이화원 장랑의 그림 · 소설 속 적벽 전야의 조조", ("소설 속 조조", "청나라 장랑 그림")),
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
NOVEL = "소설 속 장면 · 재연 일러스트"

# ===== 좌표 (경도, 위도) =====
B0 = (113.60, 29.89)            # 근접 지도 한가운데 (적벽 ↔ 오림 사이 장강 · 모식 · 추정)
KX, KY = 1 / 96.5, 1 / 111.0    # km → 도 (위도 29.9도)
SLOPE = 0.5                     # 근접 지도에서 강 방향 (남서 → 북동)


def km(dx, dy):
    return [round(B0[0] + dx * KX, 5), round(B0[1] + dy * KY, 5)]


def bank(x, off):
    """강 가운데 선에서 수직으로 off km (양수 = 북쪽 기슭 · 조조 / 음수 = 남쪽 기슭 · 연합군)"""
    return km(x, SLOPE * x + off)


XS = [i * 0.5 for i in range(-18, 19)]
BAND = [bank(x, 0.9) for x in XS] + [bank(x, -0.9) for x in reversed(XS)] + [bank(XS[0], 0.9)]
CAO_CAMP = [bank(x, 1.05) for x in XS[5:-12]] + [bank(x, 3.0) for x in reversed(XS[5:-12])] + [bank(XS[5], 1.05)]
ALLY_CAMP = [bank(x, -1.05) for x in XS[19:-4]] + [bank(x, -2.8) for x in reversed(XS[19:-4])] + [bank(XS[19], -1.05)]
FLEET_X = [-4.0 + 0.5 * i for i in range(11)]
FLEET = [bank(x, 0.4) for x in FLEET_X] + [bank(x, 0.7) for x in FLEET_X]
FIRE_X = [2.6 + 0.2 * i for i in range(10)]
FIRESHIPS = [bank(x, -0.45 + (0.12 if i % 2 else 0)) for i, x in enumerate(FIRE_X)]
FIRE_DX, FIRE_DY = round(-3.4 * KX, 5), round(-0.7 * KY, 5)   # 불배가 묶인 함대까지 미끄러져 가는 거리
FIRE_FLEET = [bank(x, 0.2) for x in FLEET_X] + [bank(x, 0.9) for x in reversed(FLEET_X)] + [bank(FLEET_X[0], 0.2)]
FIRE_CAMP = [bank(x, 1.05) for x in XS[7:-13]] + [bank(x, 2.2) for x in reversed(XS[7:-13])] + [bank(XS[7], 1.05)]
P = {
    # --- 중국 전역 ---
    "ye": [114.38, 36.3, "업 · 조조의 본거지"], "xuchang": [113.82, 34.03, "허도 · 황제가 있던 곳"], "guandu": [114.06, 34.72, "관도"],
    "yuan": [115.5, 36.6, "원소의 땅"], "hebei": [115.5, 38.2, "황하 북쪽"],
    "wan": [112.53, 33.0, "완"], "xinye": [112.36, 32.52, "신야"], "xiangyang": [112.14, 32.04, "양양"], "jing": [112.6, 30.9, "형주"],
    "changban": [111.79, 30.82, "장판"], "jiangling": [112.19, 30.35, "강릉"], "xiakou": [114.27, 30.56, "하구 · 오늘날 우한"],
    "chaisang": [115.99, 29.71, "시상 · 오늘날 주장"], "jiangdong": [119.0, 31.0, "강동 · 손권의 땅"], "wu": [120.6, 31.3, "오"],
    "chibi_c": [113.63, 29.86, "적벽 · 오늘날 츠비시"], "wulin_c": [113.56, 29.93, "오림"], "huarong": [112.85, 30.38, "화용 (추정)"],
    "marsh": [113.2, 30.12, "호수와 늪"], "dongting": [112.75, 29.25, "동정호"], "yiling": [111.29, 30.7, "이릉"], "nanjun": [112.19, 30.35, "남군 · 강릉"],
    "huangzhou": [114.88, 30.45, "황주 · 소동파의 적벽"], "xiangyang_n": [112.14, 32.04, "양양"],
    "changsha": [112.98, 28.2, "장사"], "wuling": [111.7, 29.03, "무릉"], "lingling": [111.6, 26.4, "영릉"], "guiyang": [113.0, 25.8, "계양"],
    "wei": [114.5, 35.5, "조조 · 훗날 위"], "wuk": [118.5, 30.2, "손권 · 훗날 오"], "shu": [108.0, 30.2, "유비 · 훗날 촉"],
    "feishui": [116.8, 32.6, "비수 · 다음 편"],
    # --- 근접 지도 (모식) ---
    "fleet": bank(-1.5, 0.55) + ["조조의 묶인 함대"], "wulin": bank(-2.0, 2.0) + ["오림 · 조조 진영 (추정)"],
    "chibi": bank(3.5, -1.9) + ["적벽 · 연합군 진영 (추정)"], "cliff": bank(2.8, -1.0) + ["붉은 절벽"],
    "fire0": bank(3.5, -0.45) + ["황개의 배 10척"], "mid": bank(1.2, -0.1) + ["강 한가운데"], "shore_n": bank(-0.5, 1.2) + ["구경하는 조조군"],
    "camp_fire": bank(-1.0, 1.6) + ["기슭의 진영"],
}
V = {
    "china": {"center": [113.5, 32.5], "span": 17.0}, "north": {"center": [114.3, 34.8], "span": 6.5}, "jing": {"center": [113.6, 30.9], "span": 5.6},
    "east": {"center": [115.8, 30.6], "span": 8.5}, "chibi": {"center": [113.55, 29.95], "span": 0.9}, "field": {"center": [B0[0], B0[1]], "span": 0.135},
    "huarong": {"center": [112.95, 30.2], "span": 1.9}, "south": {"center": [112.6, 28.4], "span": 7.5},
}
LAND = {"home": ["156"], "foreign": ["408", "410", "392", "704", "418", "104", "496", "158"]}

# --- 강 (개략) ---
YANGTZE = [[104.6, 28.8], [106.5, 29.55], [108.4, 30.8], [110.4, 31.0], [111.29, 30.7], [111.75, 30.42], [112.2, 30.3], [112.4, 29.73], [112.88, 29.82],
           [113.13, 29.47], [113.4, 29.67], [113.6, 29.89], [113.92, 29.99], [114.05, 30.17], [114.28, 30.57], [114.89, 30.4], [115.08, 30.22],
           [115.55, 29.85], [116.0, 29.72], [116.22, 29.74], [117.05, 30.52], [118.0, 31.3], [118.78, 32.06], [119.45, 32.2], [120.5, 31.95], [121.5, 31.4]]
HAN = [[110.3, 32.75], [111.5, 32.6], [112.14, 32.04], [112.26, 31.72], [112.58, 31.17], [112.95, 30.65], [113.45, 30.37], [113.9, 30.45], [114.27, 30.56]]
YELLOW = [[110.3, 34.6], [112.4, 34.85], [113.6, 34.9], [114.8, 35.0], [116.0, 35.9], [117.0, 36.7], [118.9, 37.7]]
DONGTING = [[112.3, 29.0], [112.9, 28.85], [113.15, 29.1], [113.13, 29.45], [112.85, 29.45], [112.4, 29.35], [112.3, 29.0]]
RIVER = lambda path, at=0, on=None: dict({"k": "line", "path": path, "color": "#5aa0d8", "glow": bool(on)}, **({"on": on} if on else {"at": at}))
LAKE = lambda at=0: {"k": "zone", "path": DONGTING, "color": "#5aa0d8", "at": at}
RIVS = lambda: [RIVER(YANGTZE), RIVER(HAN), RIVER(YELLOW), LAKE()]
BAND_Z = lambda at=0: {"k": "zone", "path": BAND, "color": "#5aa0d8", "at": at}
# --- 진군·퇴각로 (개략) ---
CAO_SOUTH = [[114.38, 36.3], [113.82, 34.03], [112.53, 33.0], [112.36, 32.52], [112.14, 32.04]]
TO_JIANGLING = [[112.14, 32.04], [111.95, 31.4], [111.79, 30.82], [112.19, 30.35]]
LIUBEI_FLEE = [[112.36, 32.52], [112.14, 32.04], [111.98, 31.4], [111.79, 30.82]]
LIUBEI_EAST = [[111.79, 30.82], [112.6, 30.72], [113.5, 30.62], [114.27, 30.56]]
TIGER = [[112.14, 32.04], [111.93, 31.45], [111.8, 30.9]]
LUSU = [[115.99, 29.71], [115.0, 30.2], [114.27, 30.56], [113.2, 30.65]]
LETTER = [[112.19, 30.35], [114.5, 30.5], [117.0, 30.6], [120.6, 31.3]]
ZHUGE = [[114.27, 30.56], [115.0, 30.3], [115.99, 29.71]]
ALLY_UP = [[115.99, 29.71], [115.08, 30.22], [114.27, 30.57], [113.92, 29.99], [113.68, 29.88]]
CAO_DOWN = [[112.19, 30.33], [112.4, 29.73], [112.88, 29.82], [113.13, 29.5], [113.4, 29.67], [113.55, 29.86]]
HUARONG = [[113.56, 29.93], [113.35, 30.05], [113.1, 30.2], [112.85, 30.38], [112.5, 30.37], [112.2, 30.34]]
PURSUE = [[113.65, 29.9], [113.3, 30.1], [112.9, 30.36], [112.35, 30.33]]
NORTH_BACK = [[112.19, 30.35], [112.14, 32.04], [112.53, 33.0], [113.82, 34.03]]
GANNING = [[112.19, 30.33], [111.75, 30.42], [111.3, 30.68]]
MARSH = [[112.9, 29.98], [113.5, 29.95], [113.55, 30.25], [113.1, 30.4], [112.85, 30.3], [112.9, 29.98]]
# --- 근접 지도 화살표 (모식) ---
FIRST_CLASH = [bank(1.5, -0.6), bank(0.5, 0.1)]
CAO_BACK = [bank(0.0, 0.2), bank(-1.2, 1.2)]
WIND = [[bank(6.5, -3.4), bank(3.0, -0.7)], [bank(5.5, -1.5), bank(2.3, 0.6)], [bank(4.0, -3.6), bank(1.0, -1.0)]]
FIRE_RUN = [bank(3.5, -0.45), bank(1.6, -0.1), bank(0.1, 0.25)]
ALLY_CROSS = [bank(3.2, -1.3), bank(1.2, 0.0), bank(-0.6, 1.0)]

LOCK = lambda p, at=0.3, text=None, on=None: dict({"k": "lock", "p": p, "text": text if text is not None else P[p][2]}, **({"on": on} if on else {"at": at}))
badge = lambda p, t, c="#111", at=0.3, dy=-70, on=None: dict({"k": "badge", "p": p, "text": t, "color": c, "dy": dy}, **({"on": on} if on else {"at": at}))
red_a = lambda path, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": "red", "width": w}, **({"on": on} if on else {"at": at}))
blue_a = lambda path, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": "blue", "width": w}, **({"on": on} if on else {"at": at}))
dash_r = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "red", "dash": True}, **({"on": on} if on else {"at": at}))
dash_b = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "blue", "dash": True}, **({"on": on} if on else {"at": at}))
wind_a = lambda at=0.2, on=None: [dict({"k": "arrow", "path": p, "color": "#ffd400", "width": 1.1, "dash": True}, **({"on": on} if on and i == 0 else {"at": at + 0.15 * i}))
                                  for i, p in enumerate(WIND)]
mark = lambda p, color="red", at=0, text=None, on=None: dict({"k": "marker", "p": p, "color": color}, **({"text": text} if text else {}), **({"on": on} if on else {"at": at}))
unit = lambda p, t, color="red", at=0.1, pulse=False: dict({"k": "unit", "p": p, "text": t, "color": color, "at": at}, **({"pulse": True} if pulse else {}))
clash = lambda p, at=0.3, size=1.0, on=None: dict({"k": "clash", "p": p, "period": 0.9, "size": size}, **({"on": on} if on else {"at": at}))
line = lambda path, at=0.1, color="#ffd400", on=None: dict({"k": "line", "path": path, "color": color, "glow": True}, **({"on": on} if on else {"at": at}))
zone = lambda path, text=None, at=0, on=None, color="#d8b46a": dict({"k": "zone", "path": path, "color": color}, **({"text": text} if text else {}), **({"on": on} if on else {"at": at}))
ring = lambda p, kmr, text=None, color="#ffd400", at=0.2, on=None: dict({"k": "ring", "p": p, "km": kmr, "color": color}, **({"text": text} if text else {}), **({"on": on} if on else {"at": at}))
SW = lambda at=0: [{"id": "whoosh", "at": at}]
PING = lambda at=0.6: [{"id": "ping", "at": at}]
WINDS = lambda at=0: [{"id": "wind", "at": at}]
FAR = lambda at=0: [{"id": "artillery_far", "at": at, "db": -32}]
HUD = lambda big, sub=None, sub2=None, at=0.0, color=None, on=None: dict({"big": big, "count": False}, **({"sub": sub} if sub else {}), **({"sub2": sub2} if sub2 else {}),
                                                                         **({"on": on} if on else {"at": at}), **({"color": color} if color else {}))
CLIP = lambda source, t, on=None, at=0.3, pos=None, rec=True: dict({"source": source, "text": t, "recreated": rec}, **({"on": on} if on else {"at": at}), **({"pos": pos} if pos else {}))

# 근접 지도 부품
CAO_C = "#c9242c"
ALLY_C = "#1f5fbf"
FIRE_C = "#ff6a1a"
FLEET_S = lambda at=0: {"k": "ships", "pts": FLEET, "at": at, "rot": -27, "color": "#8a2a22", "size": 0.62}
CHAIN = lambda at=0, on=None: [line([bank(x, 0.4) for x in FLEET_X], at, "#e8d9a0", on), line([bank(x, 0.7) for x in FLEET_X], at, "#e8d9a0", on)]
FIRE_S = lambda at=0, sail=None, **kw: dict({"k": "ships", "pts": FIRESHIPS, "at": at, "rot": 153, "color": ALLY_C, "size": 0.62},
                                             **({"sailOn": sail, "dx": FIRE_DX, "dy": FIRE_DY, "sailDur": 3.4} if sail else {}), **kw)
FIRE_Z = lambda at=0, on=None: zone(FIRE_FLEET, None, at, on, FIRE_C)
FIRE_CZ = lambda at=0, on=None: zone(FIRE_CAMP, None, at, on, FIRE_C)
FLAMES = lambda at=0, on=None: dict({"k": "shock", "pts": [bank(x, 0.55) for x in FLEET_X[::2]], "period": 0.8, "size": 0.9}, **({"on": on} if on else {"at": at}))
CAMPS = lambda: [zone(CAO_CAMP, None, 0, color=CAO_C), zone(ALLY_CAMP, None, 0, color=ALLY_C)]
FBASE = lambda: [BAND_Z()] + CAMPS()
FIELD = lambda items, tilt=34, **kw: m("field", "field", FBASE() + items, tilt=tilt, **kw)
FLEETF = lambda items, tilt=34, **kw: FIELD([FLEET_S()] + CHAIN() + items, tilt, **kw)
CHIBI = lambda items, tilt=22, **kw: m("chibi", "chibi", [RIVER(YANGTZE)] + items, tilt=tilt, **kw)
JING = lambda items, tilt=16, **kw: m("jing", "jing", RIVS() + items, tilt=tilt, **kw)
CHINA = lambda items, tilt=10, **kw: m("china", "china", RIVS() + items, tilt=tilt, **kw)
NORTH = lambda items, tilt=12, **kw: m("north", "north", RIVS() + items, tilt=tilt, **kw)
EAST = lambda items, tilt=12, **kw: m("east", "east", RIVS() + items, tilt=tilt, **kw)
HUAR = lambda items, tilt=20, **kw: m("huarong", "huarong", RIVS() + items, tilt=tilt, **kw)
SOUTH = lambda items, tilt=12, **kw: m("south", "south", RIVS() + items, tilt=tilt, **kw)
LEG = [{"icon": "enemy", "text": "조조군", "color": CAO_C}, {"icon": "ally", "text": "손권 · 유비 연합군", "color": ALLY_C}]
LEG_R = LEG + [{"icon": "line", "text": "장강 · 한수", "color": "#5aa0d8"}]
LEG_F = LEG + [{"icon": "civil", "text": "불길 · 남동풍", "color": FIRE_C}]
QUESTION = "북방 최강 조조의 대군은\n어떻게 하룻밤 사이에\n무너졌을까"
JIANGDONG = [[116.3, 29.2], [121.8, 29.2], [121.8, 32.3], [117.5, 32.3], [115.6, 30.6], [116.3, 29.2]]
JINGZ = [[110.6, 29.5], [113.9, 29.3], [114.3, 31.0], [112.9, 32.9], [110.8, 32.6], [110.6, 29.5]]
NORTHZ = [[110.0, 33.2], [114.3, 32.6], [117.5, 33.3], [120.5, 36.5], [119.5, 40.5], [111.0, 40.5], [110.0, 33.2]]
SOUTH4 = [[110.6, 25.4], [114.2, 25.4], [114.2, 29.25], [110.8, 29.4], [110.6, 25.4]]

# ===== 제1막 · 콜드 오프닝 (0~10초 사건 직격 → 모순 3단 → X 반전 → 중앙 질문 카드 → 타이틀) =====
# 레이어 교차: 3D 비행 → 재연 그림 → 지도(사료 인용) → 병력 대열 → 펀치 → 지도(불배) → 재연 그림 → 지도(구경) → 재연 그림 → 지도(바람) → 재연 그림 → 지도(불바다) → X → 질문 카드 → 타이틀
sc(2, m("china", "field", FBASE() + [FLEET_S(0.5)] + CHAIN(0.8) + [LOCK("fleet", 2.0)], flight=["china", "jing", "chibi", "field"], flightDur=5.0, hud=True, tilt=30),
   date="208. 겨울", legend=LEG_F, scale="1 km",
   hook={"hud": [HUD("208년 겨울", "중국 장강 · 적벽", "오늘날 후베이성 츠비시 근처 (추정)", on="장강입니다")]}, sfx=SW(0) + PING(2.0), src=[1])
sc(1, ai("chained_fleet"), label=DRAMA, src=[1])
sc(2, FLEETF([LOCK("wulin", 0.1)], clip=CLIP("조조가 손권에게 보낸 편지 · 『강표전』", "수군 [[팔십만]]을 거느리고\n오에서 장군과 사냥을 하려 한다", on="수군")),
   hook={"hud": [HUD("80만", "조조가 말한 병력", "편지 속 숫자 · 실제와 다름", color="#FF3B30", on="팔십만을")]}, src=[1])
sc(1, ranks([3] * 5, [9] * 14, title="연합군 대 조조군", labels=[{"text": "약 5만", "x": 0.5, "y": 0.45, "color": "blue", "on": "오만"}]),
   hook={"hud": [HUD("약 5만", "손권 · 유비 연합군", "주유 3만 + 유비 쪽 2만", color="#1f5fbf", on="오만")]}, src=[1])
sc(1, punch("16배", "조조가 말한 숫자로 따지면"), src=[1])
sc(1, FLEETF([FIRE_S(0.2), LOCK("fire0", on="열 척")]), src=[2])
sc(2, ai("huang_gai_torch"), label=DRAMA, src=[3])
sc(1, FLEETF([FIRE_S(0), badge("shore_n", "구경하는 조조군", CAO_C, on="구경했죠", dy=-70)]), src=[2])
sc(1, ai("fire_ships"), label=DRAMA, sfx=FAR(0.3))
sc(1, FLEETF([FIRE_S(0, sail="바람은")] + wind_a(0.1)), sfx=WINDS(0), src=[1])
sc(1, ai("river_fire"), label=DRAMA)
sc(1, FIELD([FLEET_S(), FIRE_Z(0.1), FIRE_CZ(0.5), FLAMES(0.2)]), sfx=FAR(0), src=[6])
sc(2, black("대군이 바람 한 번에 무너졌다?", "정말 그랬을까"), hook={"neg": {"text": "바람 한 번에 무너졌다", "on": "바람", "xOn": "그랬을까요"}})
sc(1, FIELD([FLEET_S(), FIRE_Z(0)], tilt=30), hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "바람이 바뀌었다", "sub": "적벽대전 · 208년", "at": 0, "q": pin("chibi")}, flash=True)
next_act()

# ===== 제2막 · 북방의 주인 =====
sc(2, NORTH([LOCK("guandu", 0.4), dash_r([[115.5, 36.6], [114.3, 35.0]], 0.2), red_a([[113.82, 34.03], [114.06, 34.6]], 0.6)]),
   chapter={"num": "제2막", "title": "북방의 주인"}, date="200", legend=LEG_R, scale="200 km", sfx=SW(0), src=[8])
sc(2, CHINA([zone(NORTHZ, "조조의 북방", on="집어삼킵니다", color=CAO_C), badge("hebei", "황하 북쪽까지", CAO_C, on="황하", dy=-60)]), date="200~207")
sc(1, ph("caocao", pos="50% 30%", marks=[mk("조조", 0.5, 0.1, "승상이")]), label=plabel("caocao"), date="208. 6", src=[11])
sc(1, NORTH([LOCK("xuchang", on="황제는", text="허도 · 한나라 황제")]))
sc(2, globe([114.0, 35.0], [112.5, 31.5], CAO_SOUTH + [[112.19, 30.35]], [{"ll": [114.38, 36.3], "text": "업 · 208년 7월"}, {"ll": [112.6, 30.9], "text": "형주", "on": "형주였습니다"}],
            on="내려옵니다", dur=3.6), date="208. 7", src=[11])
sc(2, JING([RIVER(YANGTZE, on="장강과"), RIVER(HAN, on="한수가"), zone(JINGZ, "형주", on="길목이었는데요", color="#8a7a5a")]))
sc(1, JING([LOCK("xiangyang", on="유표가", text="양양 · 유표의 도시")]))
sc(2, JING([zone(JINGZ, None, 0, color=CAO_C), badge("xiangyang", "유종의 항복", CAO_C, on="항복해", dy=-60)]), date="208. 9", src=[1, 11])
sc(1, JING([zone(JINGZ, None, 0, color=CAO_C), LOCK("jiangling", on="함대와", text="강릉 · 형주 함대")]), src=[1])
sc(1, punch("형주 함대", "북방 군대에 없던 것"))
sc(2, JING([unit("xinye", "유비", "blue", 0.2, pulse=True), LOCK("xinye", on="유비였죠", text="유비")]))
sc(1, JING([unit("xinye", "유비", "blue", 0, pulse=True), badge("xinye", "조조와 여러 번 맞선 오랜 적", ALLY_C, at=0.3, dy=-60)]))
sc(1, JING([dash_b(LIUBEI_FLEE, on="달아납니다")]))
sc(2, ai("refugees", lower={"date": "208년 가을", "title": "유비를 따른 백성", "sub": "10만 명이 넘었다고 전한다"}), label=DRAMA, counters=[cnt(100000, "명 넘게", "유비를 따른 백성", on="십만")], src=[10])
sc(2, JING([dash_b(LIUBEI_FLEE, 0), badge("changban", "하루 10여 리", ALLY_C, on="십여", dy=60)]), src=[10])
sc(1, JING([dash_b(LIUBEI_FLEE, 0), unit("xiangyang", "정예 기병 5천", "red", 0.1, pulse=True)], counters=[cnt(5000, "명", "조조의 정예 기병", on="오천")]), src=[10])
sc(1, JING([dash_b(LIUBEI_FLEE, 0), red_a(TIGER, on="삼백", w=1.3)], counters=[cnt(300, "리", "하루 밤낮에 달린 거리", on="삼백")]), src=[10])
sc(1, JING([red_a(TIGER, 0, 1.3), clash("changban", on="장판에서")]), sfx=FAR(0), src=[1, 10])
sc(3, JING([clash("changban", 0, 0.8), dash_b([[111.79, 30.82], [112.3, 30.85]], on="빠져나가죠"), badge("changban", "조운이 아들을 구하다", ALLY_C, on="조운이", dy=-60)]), src=[10])
sc(2, JING([dash_b(LUSU, on="노숙이라는"), blue_a(LIUBEI_EAST, on="하구로"), LOCK("xiakou", on="하구로")]), src=[10])
sc(1, JING([red_a(TO_JIANGLING, 0.2, 1.2), LOCK("jiangling", on="강릉까지")]), src=[1])
sc(2, EAST([zone(JIANGDONG, "강동", on="강동뿐이다", color=ALLY_C)]))
sc(2, ph("sunquan", pos="50% 35%", marks=[mk("손권", 0.5, 0.1, "손권의")]), label=plabel("sunquan"), src=[13])
sc(2, JING([LOCK("jiangling", 0.1, "강릉 · 조조"), badge("jiangling", "가후: 서두르지 말자", "#111", on="가후는", dy=-70), badge("jing", "형주를 다독이고 병사를 쉬게", "#111", on="다독이고", dy=60)]), src=[1, 11])
sc(3, JING([red_a(TO_JIANGLING, 0, 1.0), dash_r([[112.19, 30.35], [114.3, 30.4]], on="기세라면"), badge("jiangling", "이 기세라면", CAO_C, on="그렇게", dy=-60)]))
sc(2, EAST([LOCK("jiangling", 0.1), dash_r(LETTER, on="편지"), LOCK("wu", on="사냥을", text="오 · 손권의 땅")],
           clip=CLIP("『강표전』 · 조조의 편지", "수군 [[팔십만]]을 거느리고\n오에서 장군과 사냥을 하려 한다", on="수군")), src=[1])
sc(2, EAST([dash_r(LETTER, 0), LOCK("wu", 0.1, "오"), badge("wu", "사냥 = 항복하라", CAO_C, on="항복하라는", dy=-70)]))
sc(2, EAST([zone(JIANGDONG, None, 0, color=ALLY_C), dash_r(LETTER, 0), badge("jiangdong", "편지 한 장이면?", CAO_C, on="편지", dy=-70)]))
next_act()

# ===== 제3막 · 항복이냐 싸움이냐 =====
MID = [nid()]
sc(2, EAST([LOCK("chaisang", 0.4)]), pauseBefore=0.5, chapter={"num": "제3막", "title": "항복이냐 싸움이냐"}, date="208. 겨울", legend=LEG_R, scale="100 km", sfx=SW(0), src=[1, 10])
sc(2, EAST([dash_b(ZHUGE, on="찾아옵니다"), LOCK("chaisang", on="제갈량이었는데요", text="제갈량 도착")]), src=[1])
sc(2, JING([unit("xiakou", "유비 약 1만", "blue", 0.1), unit("jiangling", "", "red", 0), LOCK("xiakou", on="강하를", text="유기 약 1만 · 강하")],
           counters=[cnt(10000, "명쯤", "유비 · 유기 각각", on="만 명쯤")]), src=[1])
sc(2, cmp("혼자서는", "못 막는다", "둘이 합치면", "해 볼 만하다", "blue", "blue"))
sc(2, EAST([LOCK("chaisang", 0.1, "시상 · 손권"), badge("chaisang", "80만이라는 숫자", CAO_C, on="팔십만이라는", dy=-70), dash_r(LETTER, 0)]), src=[1])
sc(2, black("싸우면 질 것이고", "항복하면 목숨은 건진다"))
sc(2, ai("zhou_yu", lower={"date": "208년 겨울", "title": "주유", "sub": "손권의 장수"}), label=DRAMA, src=[4])
sc(1, doc("주유의 계산", ["조조가 말한 80만은 허세", "북쪽에서 온 병사 많아야 15만 · 지쳐 있다", "형주 항복병 7~8만 · 마음을 주지 않았다"], "허세", "『강표전』 · 주유의 말"), src=[4])
sc(4, {"type": "bars", "note": "주유가 본 조조군 (『강표전』)", "items": [{"label": "조조가 말한 병력", "value": 800000, "color": "red", "on": "팔십만은"},
                                                                 {"label": "북쪽에서 온 병사", "value": 150000, "color": "red", "on": "십오만"},
                                                                 {"label": "형주 항복병", "value": 80000, "color": "red", "on": "칠팔만은"}]}, src=[1, 4])
sc(2, CHINA([zone(NORTHZ, None, 0, color=CAO_C), zone(JINGZ, None, 0, color="#e08a8a"), badge("jing", "약 20만 남짓", CAO_C, on="이십만", dy=-60)]), src=[1, 4])
sc(2, ai("northern_horses", lower={"date": "208년 겨울", "title": "말을 버리고 배에 오른 북방군", "sub": "기병의 나라"}), label=DRAMA)
sc(1, ranks([8] * 12, title="북방 군대의 힘 · 기병", labels=[{"text": "강 위에서는?", "x": 0.5, "y": 0.4, "color": "red", "on": "강 위에서는"}]))
sc(1, text("씨름 장사를 물속에", "yellow", "가장 센 힘을 쓸 수 없는 곳"))
sc(4, checklist("주유가 본 약점", [{"text": "말을 버리고 배에 오르다", "at": 0}, {"text": "한겨울 · 말 먹일 풀 부족", "on": "한겨울이었습니다"},
                                  {"text": "남쪽 물과 땅이 낯설다", "on": "남쪽의"}, {"text": "병이 돌기 쉽다", "on": "병이"}]), src=[4])
sc(3, ai("zhou_yu", kb="out"), label=DRAMA, clip=CLIP("『강표전』 · 주유의 말", "정예병 [[오만]]만 주시면\n반드시 깨뜨리겠습니다", on="정예병", pos="right"), src=[4])
sc(1, EAST([LOCK("chaisang", 0.1, "손권")]))
sc(2, ai("sun_quan_desk", lower={"date": "208년 겨울", "title": "칼로 벤 책상", "sub": "『강표전』"}), label=DRAMA, src=[4])
sc(2, black("항복 논쟁 끝", "남은 길은 싸움뿐"))
sc(2, EAST([blue_a([[115.99, 29.71], [115.08, 30.22], [114.3, 30.5]], 0.3, 1.2), LOCK("chaisang", 0.1, "주유 · 정보 · 노숙")],
           counters=[cnt(30000, "명", "손권이 내준 병사", on="삼만이었습니다")]), src=[1])
sc(3, JING([unit("xiakou", "연합군 약 5만", "blue", 0.1, pulse=True), badge("xiakou", "주유 3만 + 유비 쪽 2만", ALLY_C, on="이만이", dy=-60)],
           counters=[cnt(50000, "명", "연합군 (약)", on="오만 명이었습니다")]), src=[1])
sc(1, ranks([3] * 5, [9] * 14, title="연합군 약 5만 대 조조가 말한 80만"), src=[1])
sc(1, CHIBI([LOCK("chibi_c", on="강이었으니까요", text="싸움터는 강")]))
next_act()

# ===== 제4막 · 묶인 함대 =====
sc(2, JING([blue_a(ALLY_UP, on="거슬러", w=1.2), red_a(CAO_DOWN, on="내려오고", w=1.2)]), pauseBefore=0.5, chapter={"num": "제4막", "title": "묶인 함대"},
   date="208. 겨울", legend=LEG_R, scale="100 km", sfx=SW(0), src=[1])
sc(2, CHIBI([LOCK("chibi_c", on="적벽이라는"), badge("chibi_c", "붉은 절벽", ALLY_C, on="붉은", dy=60)]), src=[1])
sc(2, FIELD([red_a(CAO_BACK, 0.1), blue_a(FIRST_CLASH, 0.1), clash("mid", on="첫 싸움은")]), legend=LEG_R, scale="1 km", sfx=FAR(0), src=[1, 6])
sc(1, CHIBI([red_a([[113.6, 29.88], [113.56, 29.93]], 0.1), LOCK("wulin_c", on="오림으로")]), src=[1])
sc(1, FIELD([LOCK("chibi", on="진을")]))
sc(3, FIELD([LOCK("wulin", 0.1), LOCK("chibi", 0.4), badge("mid", "누가 먼저 건너나", "#111", on="누가", dy=-60)]))
sc(1, CHIBI([LOCK("wulin_c", 0.1, "오림 · 조조 진영"), LOCK("chibi_c", 0.5, "적벽 · 연합군")]))
sc(2, FLEETF([LOCK("wulin", 0)], clip=CLIP("정사 『삼국지』 무제기", "크게 [[돌림병]]이 돌아\n관리와 병사가 많이 죽었다", on="크게")), src=[6])
sc(1, ai("sick_camp", lower={"date": "208년 겨울", "title": "돌림병", "sub": "싸움보다 먼저 온 적"}), label=DRAMA, src=[1, 6])
sc(2, ai("seasick", lower={"date": "208년 겨울", "title": "뱃멀미", "sub": "평생 말을 타던 북방 병사들"}), label=DRAMA, src=[1])
sc(2, FIELD([FLEET_S(0.1), badge("fleet", "흔들리는 배", CAO_C, on="흔들리는데", dy=-70)]))
sc(2, FLEETF([LOCK("fleet", on="묶어")], stamp={"text": "묶인 함대", "on": "묶어", "x": 0.5, "y": 0.42, "rot": -8}), sfx=PING(1.2), src=[1])
sc(2, weapon([{"kind": "galley", "x": 0.2 + 0.2 * i, "y": 0.62, "w": 360, "at": 0.1 * i} for i in range(4)], title="배와 배를 잇다", sub="흔들림을 줄이려는 계산"), src=[1])
sc(2, FLEETF([zone(FIRE_FLEET, "물 위의 나무 마당", on="땅 위에서처럼", color="#b08a5a")]))
sc(1, ph("poem", pos="50% 50%", marks=[mk("소설 속 적벽 전야의 조조", 0.5, 0.1, "삼국지연의에서")]), label=plabel("poem"), src=[7])
sc(2, cmp("소설", "방통의 연환계", "정사", "그런 계략 없음 · 조조 군의 사정", "red", "blue"), src=[7])
sc(2, FLEETF([LOCK("chibi", on="지켜본", text="황개")]), src=[2])
sc(2, ai("huang_gai", lower={"date": "208년 겨울", "title": "황개", "sub": "손권의 아버지 때부터 싸운 노장"}), label=DRAMA, src=[13])
sc(2, FLEETF([LOCK("fleet", 0.1)], clip=CLIP("정사 『삼국지』 황개전 · 주유전", "적은 많고 우리는 적으니\n[[오래 버티기]]는 어렵습니다", on="적은")), src=[2])
sc(2, FLEETF(CHAIN(0, on="이어져") + [badge("fleet", "불을 지르면", FIRE_C, on="불을", dy=-70)]), src=[2])
sc(1, FLEETF([ring("fleet", 0.6, "도망칠 수 없다", FIRE_C, on="도망칠")]))
sc(1, FLEETF([dict(FLAMES(0.1), pts=[bank(x, 0.55) for x in FLEET_X[4:7]]), {"k": "shock", "pts": [bank(x, 0.55) for x in FLEET_X[::2]], "period": 0.8, "size": 0.7, "at": 0.55}]))
sc(1, text("처마가 맞붙은 판잣집 골목", "yellow", "한 집에 불이 나면"))
sc(1, FLEETF(CHAIN(0) + [badge("fleet", "묶은 줄 = 달아날 길을 막는 줄", FIRE_C, on="달아날", dy=-70)]))
sc(2, FIELD([FLEET_S(0), blue_a(FIRE_RUN, 0.2), ring("mid", 0.5, "화살이 쏟아지는 강 한가운데", CAO_C, on="화살이")]))
sc(2, punch("적이 스스로 문을 열게", "황개의 생각"))
next_act()

# ===== 제5막 · 항복 편지 =====
MID.append(nid())
sc(2, ai("huang_gai_letter", lower={"date": "208년 겨울", "title": "거짓 항복 편지", "sub": "황개가 조조에게"}), label=DRAMA, pauseBefore=0.5,
   chapter={"num": "제5막", "title": "항복 편지"}, sfx=SW(0), src=[8])
sc(4, doc("황개의 편지", ["손씨 집안의 큰 은혜를 입었으나", "강동 6고을로 중원의 대군을 막기는 계란으로 바위 치기", "승상께 가서 주유를 깨뜨리겠다"], "항복", "『강표전』 · 황개가 조조에게"), src=[8])
sc(1, FLEETF([LOCK("wulin", 0.1, "오래 캐물은 조조"), dash_b([bank(3.0, -1.4), bank(-1.5, 1.6)], 0.2)]), src=[8])
sc(3, ph("caocao", pos="50% 30%"), label=plabel("caocao"), clip=CLIP("『강표전』 · 조조의 말", "다만 네가 나를 [[속일까]] 두렵다", on="다만"), src=[8])
sc(2, black("의심은 했다", "그런데 왜 믿었을까"))
sc(3, CHINA([zone(NORTHZ, None, 0, color=CAO_C), zone(JINGZ, None, 0, color=CAO_C), badge("jing", "압도적 대군", CAO_C, on="압도적으로", dy=-60)]))
sc(2, NORTH([LOCK("guandu", on="관도에서", text="관도 · 200년"), dash_r([[115.0, 35.4], [114.1, 34.8]], on="허유가")]), date="200", src=[8])
sc(1, ai("guandu_raid", lower={"date": "200년", "title": "관도의 밤", "sub": "허유가 알려 준 원소의 식량 창고"}), label=DRAMA, src=[8])
sc(2, cmp("관도 · 200년", "허유가 넘어왔다 → 승리", "적벽 · 208년", "황개가 넘어온다?", "red", "red"), date="208. 겨울", src=[8])
sc(1, punch("가장 듣고 싶던 말", "황개의 편지"))
sc(2, weapon([{"kind": "galley", "x": 0.18 + 0.16 * i, "y": 0.62 + (0.04 if i % 2 else 0), "w": 300, "at": 0.08 * i} for i in range(5)],
             title="몽충 · 투함", sub="황개가 고른 큰 싸움배", count={"text": "10척", "on": "열 척을"}), src=[2])
sc(2, FIELD([FIRE_S(0.1), LOCK("fire0", on="몽충과"), badge("fire0", "다른 기록: 수십 척", "#111", on="수십", dy=70)]), src=[1, 2])
sc(2, ai("loading_reeds", lower={"date": "208년 겨울", "title": "갈대 · 땔감 · 기름", "sub": "불배 만들기"}), label=DRAMA, src=[1])
sc(1, FIELD([FLEET_S(), FIRE_S(0), badge("fire0", "항복하러 가는 배처럼", ALLY_C, on="항복하러", dy=70)]))
sc(2, ai("small_boats", lower={"date": "208년 겨울", "title": "배 뒤의 작은 배", "sub": "불을 붙인 뒤 빠져나올 배"}), label=DRAMA, src=[1])
sc(2, FIELD([FLEET_S(), FIRE_S(0), badge("chibi", "남은 것은 바람", "#111", on="바람이었습니다", dy=-70)]))
sc(2, FIELD([FLEET_S(), FIRE_S(0), dict({"k": "arrow", "path": [bank(-3.0, 3.2), bank(1.5, -1.6)], "color": "#9fc4e8", "width": 1.2, "dash": True}, on="북쪽에서"),
             badge("chibi", "불길이 연합군 쪽으로", FIRE_C, on="오히려", dy=-70)]), src=[16])
sc(1, FIELD([FLEET_S(), FIRE_S(0), badge("mid", "남 → 북 바람이 필요", "#111", at=0.2, dy=-60)]))
sc(2, FIELD([FLEET_S(), FIRE_S(0), badge("chibi", "지금 불을 놓으면 우리가 탄다", ALLY_C, on="우리가", dy=-70)]))
sc(2, FIELD([FLEET_S(), FIRE_S(0)] + wind_a(0.1, on="바람이")), sfx=WINDS(0), clock="남동풍", src=[1, 6])
sc(1, ai("zhuge_altar", lower={"date": "소설 『삼국지연의』", "title": "바람을 부르는 제갈량", "sub": "소설 속 장면"}), label=NOVEL, src=[15])
sc(1, FIELD([FLEET_S(), FIRE_S(0)] + wind_a(0)), clip=CLIP("정사 · 『강표전』", "그때 [[남동풍]]이 세차게 불었다", on="남동풍이"), src=[1, 7])
sc(2, cmp("소설", "바람을 부른 사람", "정사", "바람을 기다린 사람", "red", "blue"), src=[7])
next_act()

# ===== 제6막 · 불타는 강 =====
MID.append(nid())
sc(1, FLEETF([FIRE_S(0, sail="떠납니다")] + wind_a(0)), pauseBefore=0.5, chapter={"num": "제6막", "title": "불타는 강"}, date="208. 겨울", clock="남동풍", legend=LEG_F,
   scale="1 km", sfx=SW(0) + WINDS(0.5), src=[1])
sc(1, FLEETF([FIRE_S(0), badge("mid", "강 한가운데에서 돛을", ALLY_C, on="돛을", dy=-60)]), src=[3])
sc(2, FLEETF([FIRE_S(0), LOCK("fire0", on="횃불을", text="황개의 횃불"), badge("fire0", "항복하러 간다", ALLY_C, on="항복하러", dy=70)]), src=[3])
sc(1, FLEETF([FIRE_S(0), badge("shore_n", "구경하는 조조군", CAO_C, on="지켜봤습니다", dy=-70)]), src=[2])
sc(2, ai("watching_soldiers", lower={"date": "208년 겨울", "title": "구경하는 조조군", "sub": "황개가 항복하러 온다"}), label=DRAMA, src=[2])
sc(1, FLEETF([FIRE_S(0, sail="가까이")]), src=[1])
sc(1, weapon([{"kind": "galley", "x": 0.25 + 0.18 * i, "y": 0.6, "w": 300, "color": FIRE_C, "at": 0.05 * i, "move": {"to": [0.05 + 0.18 * i, 0.6], "dur": 3.0}} for i in range(4)],
             title="한꺼번에 치솟은 불길", sub="열 척이 동시에", count={"text": "불배 10척", "on": "한꺼번에"}), sfx=FAR(0.2), src=[6])
sc(1, FIELD([FLEET_S(), FIRE_S(0), dash_b([bank(1.0, -0.2), bank(2.2, -1.3)], on="작은")]), src=[1])
sc(1, FLEETF([FIRE_S(0, sail="달려듭니다")] + wind_a(0)), src=[1])
sc(2, black("어 저 배가 왜 불타고 있지?", "알아챘을 때는 이미 늦었다"))
sc(1, FIELD([FLEET_S(), FIRE_Z(0.1), FLAMES(0.2)]), sfx=FAR(0))
sc(1, FIELD([FLEET_S(), FIRE_Z(0), FLAMES(0), {"k": "shock", "pts": [bank(x, 0.55) for x in FLEET_X[1::2]], "period": 0.8, "size": 0.9, "on": "번져"}]))
sc(1, FIELD([FLEET_S(), FIRE_Z(0), FLAMES(0), FIRE_CZ(on="진영까지"), LOCK("camp_fire", on="진영까지")]), src=[6])
sc(2, ai("river_fire", kb="out"), label=DRAMA, clip=CLIP("정사 『삼국지』 주유전", "연기와 불꽃이 [[하늘을 덮었고]]\n타고 빠져 죽은 사람과 말이 매우 많았다", on="연기와", pos="right"), src=[6])
sc(2, black("불길 속의 사람들", "멀리 북쪽에서 온 평범한 병사들"))
sc(2, FIELD([FLEET_S(), FIRE_Z(0), FIRE_CZ(0), blue_a(ALLY_CROSS, on="날랜", w=1.3), clash("shore_n", on="밀려들었죠")]), sfx=FAR(0.5), src=[1])
sc(2, ai("huang_gai_river", lower={"date": "208년 겨울", "title": "화살에 맞은 황개", "sub": "강물에 떨어지다"}), label=DRAMA, src=[2])
sc(2, FIELD([FLEET_S(), FIRE_Z(0), mark("mid", "blue", 0.1, "황개"), badge("mid", "한당이 목소리를 알아듣다", ALLY_C, on="한당이", dy=-60)]), src=[2])
sc(2, FIELD([FLEET_S(), FIRE_Z(0), FIRE_CZ(0), red_a(CAO_BACK, on="물립니다")]), src=[1, 5])
sc(1, punch("진짜 고생은 이제부터", "화용도"))
sc(2, HUAR([zone(MARSH, "호수와 늪", on="늪이", color="#5a7a5a"), red_a(HUARONG, on="화용도라는", w=1.2), LOCK("huarong", on="화용도라는")]), legend=LEG_R, scale="20 km", src=[1, 17])
sc(2, ai("mud_road", lower={"date": "208년 겨울", "title": "화용도의 진흙탕", "sub": "『산양공재기』"}), label=DRAMA, sfx=WINDS(0), src=[17])
sc(2, ai("grass_bundles", lower={"date": "208년 겨울", "title": "풀을 지고 진흙을 메운 병사들", "sub": "약하고 병든 병사들"}), label=DRAMA, src=[17])
sc(2, HUAR([zone(MARSH, None, 0, color="#5a7a5a"), red_a(HUARONG, 0, 1.0), badge("marsh", "밟히고 빠져 목숨을 잃은 이 매우 많음", "#111", on="목숨을", dy=60)]), src=[17])
sc(2, HUAR([red_a(HUARONG, 0, 1.0), LOCK("huarong", on="기뻐했다고", text="진흙탕을 빠져나온 조조")]), src=[17])
sc(3, ph("caocao", pos="50% 30%"), label=plabel("caocao"), clip=CLIP("『산양공재기』 · 조조의 말", "유비는 나와 맞먹는 사람이다\n다만 [[꾀가 조금 늦었다]]", on="유비는"), src=[17])
sc(1, HUAR([red_a(HUARONG, 0, 1.0), dash_b(PURSUE, on="뒤늦게"), zone(MARSH, "뒤늦게 놓은 불", on="뒤늦게", color=FIRE_C)]), src=[17])
sc(3, cmp("소설", "관우가 조조를 놓아주다", "정사 · 『산양공재기』", "관우는 나오지 않는다", "red", "blue"), src=[9, 17])
sc(2, HUAR([dash_b(PURSUE, on="뒤쫓았습니다"), LOCK("nanjun", on="남군까지")]), src=[1])
sc(2, JING([dash_b(PURSUE, 0), badge("jiangling", "나루와 배가 모자라다", ALLY_C, on="나루와", dy=60)]), src=[1])
sc(1, JING([blue_a(GANNING, on="이릉을"), LOCK("yiling", on="이릉을", text="감녕 · 이릉")]), src=[1])
sc(2, JING([unit("jiangling", "조인", "red", 0.1, pulse=True), red_a(NORTH_BACK, on="돌아가죠", w=1.1)]), src=[1])
next_act()

# ===== 제7막 · 답 =====
sc(2, FIELD([FLEET_S(), FIRE_Z(0)], tilt=30), hook={"question": {"text": QUESTION, "on": "어떻게", "kicker": "■ 답 ■"}}, pauseBefore=0.5,
   chapter={"num": "제7막", "title": "답"}, legend=LEG_F, scale="1 km", sfx=SW(0))
sc(2, FIELD([FLEET_S(), FIRE_S(0)] + wind_a(0) + [badge("mid", "바람은 마지막 한 조각", "#111", on="마지막", dy=-60)]))
sc(2, CHINA([zone(NORTHZ, "기병의 북방", 0, color=CAO_C), red_a(CAO_SOUTH + TO_JIANGLING[1:], on="기병의", w=1.1), badge("chibi_c", "강 위의 기병", CAO_C, on="강 위로", dy=60)]))
sc(2, FLEETF([badge("wulin", "돌림병 · 뱃멀미", CAO_C, on="병이었습니다", dy=-60)]), src=[6])
sc(2, FLEETF(CHAIN(0, on="묶었습니다") + [FIRE_Z(on="다리가")]), src=[1])
sc(2, cmp("관도 · 허유", "넘어와서 이겼다", "적벽 · 황개", "넘어오는 척 불을 질렀다", "red", "blue"), src=[8])
sc(1, FIELD([FLEET_S(), FIRE_S(0)] + wind_a(0.2)), clock="남동풍")
sc(1, FIELD([FLEET_S(), FIRE_Z(0), FIRE_CZ(0)], stamp={"text": "몇 달 동안 쌓인 불쏘시개", "on": "불쏘시개는", "x": 0.5, "y": 0.42, "rot": -6}))
sc(2, ph("caocao", pos="50% 30%", marks=[mk("훗날 손권에게 보낸 편지", 0.5, 0.1, "편지를")]), label=plabel("caocao"))
sc(2, black("병이 돌아 스스로 물러났을 뿐", "주유가 헛되이 이름을 얻었다"), src=[5])
sc(1, punch("자존심 센 변명", "조조의 편지"))
sc(2, FIELD([FLEET_S(), FIRE_Z(0), FIRE_CZ(0), LOCK("camp_fire", 0.2, "기슭의 진영까지 불탔다 · 주유전")]), src=[6])
sc(3, ai("sick_camp", kb="in", lower={"date": "가설", "title": "조조 군의 병은 무엇이었나", "sub": "물속 기생충 병이라는 견해도"}), label=DRAMA, src=[5])
sc(2, ai("straw_boats", lower={"date": "소설 『삼국지연의』", "title": "짚단 배로 화살 얻기", "sub": "소설 속 장면"}), label=NOVEL, src=[14])
sc(1, weapon([{"kind": "galley", "x": 0.2 + 0.2 * i, "y": 0.62, "w": 320, "color": "#c9a86a", "at": 0.1 * i} for i in range(4)],
             [{"from": [0.95, 0.3], "to": [0.5, 0.6], "n": 8, "gap": 0.18, "dur": 1.4, "kind": "arrow", "hit": True, "at": 0.2}],
             title="소설 속 이야기", sub="배 20척 · 화살 10만 개", count={"text": "배 20척", "on": "스무"}), src=[14])
sc(2, cmp("소설", "짚단 배 · 고육계", "정사", "기록 없음", "red", "blue"), src=[7])
sc(3, checklist("기록과 소설", [{"text": "남동풍 · 기록에 있다", "on": "남동풍과"}, {"text": "거짓 항복 · 기록에 있다", "on": "거짓"},
                              {"text": "바람을 빌린 제단 · 소설", "on": "제단과"}, {"text": "짚단 배 · 화용도의 관우 · 소설", "on": "관우는"}]), src=[7, 9])
sc(1, ph("poem", pos="50% 50%", marks=[mk("진짜 뼈대 위의 화려한 옷", 0.5, 0.1, "뼈대")]), label=plabel("poem"), src=[7])
sc(2, JING([LOCK("jiangling", on="강릉을", text="주유 · 강릉 점령"), zone(JINGZ, None, 0, color=CAO_C)]), date="209 말", src=[1])
sc(2, JING([red_a([[112.19, 30.35], [112.14, 32.04]], 0.1), LOCK("xiangyang", on="양양", text="양양까지 밀려난 조조")],
           counters=[cnt(160, "km", "남쪽에서 내준 땅 (약)", on="백육십")]), src=[1])
sc(2, JING([LOCK("xiakou", on="유기는", text="유기 · 세상을 떠나다"), badge("jing", "형주의 주인을 자처한 유비", ALLY_C, on="자처합니다", dy=-60)]), src=[1])
sc(2, SOUTH([zone(SOUTH4, "형주 남쪽 4고을", on="네", color=ALLY_C)] + [mark(k, "blue", 0.2 + 0.15 * i) for i, k in enumerate(["changsha", "wuling", "lingling", "guiyang"])]), src=[1])
sc(1, JING([LOCK("jiangling", 0.1, "주유 · 210년 세상을 떠나다")]), date="210", src=[1])
sc(2, CHINA([zone(NORTHZ, "조조", on="북쪽의", color=CAO_C), zone(JIANGDONG, "손권", on="동쪽의", color=ALLY_C), zone([[103.5, 27.5], [110.6, 27.5], [110.6, 33.0], [103.5, 33.0]], "유비", on="서쪽의", color="#2e8b57")]),
   src=[1])
sc(1, punch("삼국시대의 문", "적벽의 불길로 열리다"))
sc(2, CHIBI([LOCK("chibi_c", on="츠비시인데요", text="츠비시 · 가장 유력한 후보")]), src=[1])
sc(2, ph("chibi", pos="50% 50%", marks=[mk("붉은 '적벽' 두 글자", 0.5, 0.12, "붉은")]), label=plabel("chibi"), src=[1, 12])
sc(2, EAST([LOCK("chibi_c", 0.1, "싸움의 적벽"), LOCK("huangzhou", on="황주의", text="글의 적벽 · 황주")]), src=[1, 18])
sc(1, ai("zhuge_altar", kb="out"), label=NOVEL)
sc(3, FIELD([FLEET_S(), FIRE_S(0)] + wind_a(0.2)), clock="남동풍")
sc(1, CHINA([LOCK("chibi_c", 0.1, "적벽"), RIVER([[115.8, 31.6], [116.5, 32.3], [116.8, 32.6], [117.0, 32.8]], on="또 다른"), LOCK("feishui", on="또 다른", text="또 다른 강")]))
sc(1, EAST([LOCK("chibi_c", 0.1, "적벽"), LOCK("feishui", on="비수의", text="비수 · 다음 편")]))
sc(1, {"type": "endcard", "title": "적벽의 강물 위에서 쓰러진 모든 이들을 기억하며", "q": pin("chibi")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))

# ===== 재연 그림 — 실사풍 시네마틱 재연 (지도사 표준 4-5항 · Cloudflare FLUX 무료 엔진) =====
# ⚠️ EP05 교훈: "calm uncluttered darker area in the upper right" 문구는 검은 상자를 그리게 하므로 넣지 않음
RE = "Cinematic photorealistic historical reenactment, 208 AD late Eastern Han dynasty China, Yangtze River in winter, natural film color, 35mm documentary still, "
SHIP = "ancient Chinese wooden warships of the Han dynasty with tall flat sails, plank decks, red and black banners"
CAOS = "northern Han dynasty soldiers in lamellar armor and dark red tunics"
WUS = "southern Han dynasty soldiers in lamellar armor and dark blue tunics"
END = ", people seen from behind or at a distance, faces not identifiable, no blood, no gore, no text, no letters, no captions, no logos, no readable symbols, no chinese characters."
AI = {
    "chained_fleet": RE + "a vast fleet of " + SHIP + " moored side by side and lashed together with ropes and planks along the north bank of a very wide river, a huge army camp of tents on the shore behind, grey winter sky" + END,
    "huang_gai_torch": RE + "an old veteran general in armor standing on the bow of a warship raising a burning torch high, the sails full of wind, the wide river and a distant enemy fleet ahead, dusk light" + END,
    "fire_ships": RE + "a line of ancient Chinese warships with sails up suddenly bursting into huge orange flames on a wide river, small boats pulling away behind them, strong wind blowing smoke forward" + END,
    "river_fire": RE + "a whole fleet of chained ancient Chinese warships burning on a wide river at dusk, towering flames and black smoke covering the sky, the riverbank camp also on fire, seen from far across the water" + END,
    "refugees": RE + "a huge column of ancient Chinese refugees, families, ox carts and baggage crowding a muddy country road for miles, autumn, soldiers walking among them" + END,
    "zhou_yu": RE + "a young handsome Han dynasty commander in armor and a red cloak standing on the deck of a warship, looking across a wide winter river, seen from behind" + END,
    "northern_horses": RE + "northern Han dynasty cavalrymen leading their horses onto wooden warships at a river pier, uneasy horses, wide grey river" + END,
    "sun_quan_desk": RE + "a young lord in a hall drawing his sword and striking off the corner of a wooden desk in front of him, officials kneeling in shock, seen from behind" + END,
    "sick_camp": RE + "a winter army camp of tents in fog, exhausted and sick soldiers lying wrapped in blankets on straw mats, attendants carrying water, gloomy light" + END,
    "seasick": RE + CAOS + " clinging to the rails of a rocking wooden warship on a choppy grey river, pale and exhausted, horses tied on deck" + END,
    "huang_gai": RE + "an old veteran general in armor with a grey beard standing on a riverbank looking across the water at a huge chained enemy fleet, seen from behind" + END,
    "huang_gai_letter": RE + "an old general in armor writing a letter by lamplight in a tent at night, a brush and silk scroll, seen from behind" + END,
    "guandu_raid": RE + "a night raid on a huge grain depot, storehouses burning, ancient Chinese cavalry with torches, smoke and fire, seen from a distance" + END,
    "loading_reeds": RE + WUS + " loading bundles of dry reeds and kindling and clay jars of oil into wooden warships at night by torchlight, riverbank" + END,
    "small_boats": RE + "small rowing boats tied behind large wooden warships on a river, soldiers climbing down into the small boats" + END,
    "zhuge_altar": RE + "a Taoist strategist in a white crane-feather robe with a feather fan standing on a tall three-tiered earthen altar with many colored flags blowing in the wind, night sky, theatrical legend scene" + END,
    "watching_soldiers": RE + CAOS + " crowding on the riverbank outside their camp and pointing at a line of approaching sailing ships on the river" + END,
    "huang_gai_river": RE + "an old armored general falling from a burning warship into the cold river, arrows in the air, flames and smoke behind, seen from a distance" + END,
    "mud_road": RE + "a defeated ancient Chinese army struggling along a narrow muddy road through reed marshes in wind and rain, horses stuck in mud" + END,
    "grass_bundles": RE + "weak exhausted soldiers carrying bundles of grass and reeds on their backs to fill a deep muddy road in a marsh, cavalry waiting behind, wind and rain" + END,
    "straw_boats": RE + "twenty small boats lined with straw bales on a foggy river at night, many arrows stuck in the straw, drums on deck, theatrical legend scene" + END,
    # 썸네일 배경: 2026-11-28 사용자 지시 — 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright sunny daytime, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: the battle of Red Cliffs 208 AD on the wide blue Yangtze river. A huge fleet of ancient Chinese warships with red banners lashed together side by side is bursting into bright orange flames. Ten burning fire ships with white sails full of wind rush into them across the water. Red rocky cliffs on the near riverbank. Seen from a high aerial angle so the chained fleet and the fire ships are clear. No text, no letters, no logos, no watermark, no frame, no borders.",
    "thumb_bg2": "Epic historical war illustration, bright sunny daytime, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Red Cliffs 208 AD. In the foreground a burning ancient Chinese fire ship with sails full of wind and huge orange flames charges across the blue Yangtze toward a long wall of chained enemy warships with red banners in the middle distance. White wakes on the water. No text, no letters, no logos, no watermark, no frame, no borders.",
    "thumb_bg3": "Epic historical war illustration, bright sunny daytime, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Red Cliffs 208 AD seen from almost straight above. The wide blue Yangtze river runs diagonally. Along one bank a long block of ancient Chinese warships tied together in rows, the first ones catching orange fire, and a line of ten burning boats sailing across the blue water toward them with white wakes. Red cliffs on the other bank. No text, no letters, no logos, no watermark, no frame, no borders.",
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
NUMW = re.compile(r"[0-9]|만 명|천 명|척|리를|만이")
nosrc = [s["id"] for s in S if not s.get("src") and any(NUMW.search(disp(l)) for l in s["lines"]) and s["visual"]["type"] not in ("titlecard", "endcard")]
print("숫자 문장 src 없음:", nosrc)

ids = [s["id"] for s in S]
chap = [i for i, s in enumerate(S) if s.get("chapter")]
sid = lambda i: S[i]["id"]
music = [{"id": "drone", "from": "s001", "to": sid(chap[0] - 1), "volume": 0.2},
         {"id": "theme", "from": sid(chap[0]), "to": sid(chap[1] - 1), "volume": 0.16},
         {"id": "analysis", "from": sid(chap[1]), "to": sid(chap[2] - 1), "volume": 0.16},
         {"id": "tension", "from": sid(chap[2]), "to": sid(chap[3] - 1), "volume": 0.17},
         {"id": "march", "from": sid(chap[3]), "to": sid(chap[4] - 1), "volume": 0.16},
         {"id": "somber", "from": sid(chap[4]), "to": sid(chap[5] - 1), "volume": 0.17},
         {"id": "analysis", "from": sid(chap[5]), "to": ids[-1], "volume": 0.16}]
(HERE / "photo_pins.json").write_text(json.dumps(PINS, ensure_ascii=False, indent=1), encoding="utf-8")
# target_sec: 승현 eleven_v3 실측(EP05·EP06) 초당 약 6.55자 → 약 7,770자 · timeline 추정 20:26 (미리보기 실측으로 갱신)
board = {"title": "바람이 바뀌었다: 적벽대전", "subtitle": "배 10척이 북방 최강 함대를 태운 날 · 208년",
         "lang": "ko", "sub_max": 28, "voice": "0mlAtfsvMzFpppUuNWkV", "tts_model": "eleven_v3", "tempo": 1.0, "max_pause": 0.65,
         "look": "archive", "sub_style": "dark", "map_tone": "day", "card_max": 0.25,
         "tts_mode": "act", "style": 2, "sfx_policy": "doc", "bgm_rel_db": -24, "sync_limit": 0.5,
         "target_sec": 1226, "midrolls": MID, "land": LAND, "places": P, "views": V, "music": music, "ai_images": AI, "scenes": S}
(HERE / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
types = collections.Counter(s["visual"]["type"] for s in S)
CARD = {"text", "black", "document", "compare", "bars", "checklist", "reasons", "punch", "quotes"}
print("scenes", len(S), "chars", sum(len(say(l)) for s in S for l in s["lines"]), "mid", MID, "chap", [sid(i) for i in chap],
      "ai", len(AI), "pins", len(PINS), dict(types))
print("map %.0f%% · card %.0f%%" % (100 * types["map"] / len(S), 100 * sum(types[k] for k in CARD) / len(S)))
