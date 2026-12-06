# EP11 (한국어 《격전의 세계사》) 만지케르트 전투 (1071) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식(look archive · sub_style dark · map_tone day · date/clock/legend/scale · clip · 지도 60%↑ · 글자 카드 25%↓)
#       + DocuKit(research.md · src · globe · punch · counters · ring) + 승현 eleven_v3 · tempo 1.0 · max_pause 0.65 + 롱폼·후킹·말투 표준
# 막 번호: Act 1 = 콜드 오프닝(0~60초), Act 2~7 = 본편 → 장면 "act" 1~7 = act1.mp3~act7.mp3
# 전장: 만지케르트(말라즈기르트) 남쪽 평원 — 근접 지도의 전열·진영·예비대 위치는 모식(추정). 실제 전장 위치는 학자마다 다름
#       반 호수는 개략 다각형(zone) — 지형 래스터의 바다 판정(해발 0 미만)으로는 호수가 칠해지지 않음
# EP09·10 교훈: 화면 세로 범위 = span×0.5625×cos(위도) — 항목은 뷰 세로 범위 가운데 70% 안에 · 근접 지도 장면마다 scale · 인용 카드는 장면 필드 clip
# 색: 동로마군 빨강 · 셀주크군 파랑
# 재연 그림은 실사풍 시네마틱 재연(지도사 표준 4-5항) — 얼굴이 알아보이지 않게, 글자 없음, 피 표현 없음, 종교 인물 묘사 없음

# 자막 표기(숫자) ← 낭독 문장(단어) — 긴 것부터 (사용자 지시: 자막 숫자는 숫자로)
SUBS_EP = [
    ("천칠십일년 팔월 이십육일", "1071년 8월 26일"), ("천칠십일년", "1071년"), ("천칠십이년", "1072년"), ("천칠십칠년", "1077년"),
    ("천이백구십칠년", "1297년"), ("천육십팔년 일월 일일", "1068년 1월 1일"), ("천육십팔년", "1068년"), ("천육십칠년", "1067년"), ("천육십사년", "1064년"),
    ("천오십오년", "1055년"), ("천오십삼년", "1053년"), ("천이십오년", "1025년"),
    ("팔월 이십육일", "8월 26일"), ("팔월 이십사일", "8월 24일"), ("팔월 이십삼일", "8월 23일"),
    ("팔백여 년", "800여 년"), ("이십오 일", "25일"), ("천백 킬로미터", "1,100km"), ("사십 킬로미터", "40km"),
    ("삼십만", "30만"), ("사만에서 칠만", "4만에서 7만"), ("삼만 명", "3만 명"), ("세 군데", "3군데"), ("세 번", "3번"),
    ("이천에서 팔천 명", "2천에서 8천 명"), ("금화 천만 닢", "금화 1천만 닢"), ("백오십만 닢", "150만 닢"), ("삼십육만 닢", "36만 닢"),
    ("일주일", "1주일"), ("유월", "6월"), ("팔월", "8월"), ("두 기", "2기"),
]

import collections
import json
import re
import pathlib

HERE = pathlib.Path(__file__).parent
EP = HERE.name
raw = (HERE / "script.md").read_text(encoding="utf-8")
ACTS = []
for a in raw.split("\n## ")[1:]:
    body = [l for l in a.split("\n")[1:] if l and not l.startswith((">", "#"))]
    ACTS.append([s for l in body for s in re.split(r"(?<=[.?])\s+", l.strip()) if s])

# 자막 표기(숫자) ← 낭독 문장(단어) — 긴 것부터 (사용자 지시: 자막 숫자는 숫자로)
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
    """정면 전열 대열 (Hook.tsx PhalanxTroops) — profile: 열마다 대열 깊이 · gr = 앞쪽(파랑 = 이슬람군) · pe = 상대(빨강 = 동로마군)"""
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



# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-06)
PH = {
    "mini": ("File:131 Bataille de Malazgirt.jpg", "만지케르트 전투 · 15세기 프랑스 필사본 삽화 (갑옷은 그린 시대의 것)", ("15세기 필사본", "만지케르트 전투")),
    "coin": ("File:Romanus IV histamenon with co-rulers.jpg", "로마노스 4세의 히스타메논 금화 · 두카스 가문의 공동 황제들과 함께 (1068~1071)", ("로마노스 4세", "금화")),
    "ani": ("File:Ani Walls Between inner and outer wall 5482.jpg", "아니의 성벽 · 오늘날 튀르키예 카르스", ("아니 성벽", "오늘날")),
    "manz1901": ("File:Манзікерт 1901 Lynch, Armenia. Travels and Studies, Vol. II, London.jpg", "만지케르트와 쉬판산 · 1901년 린치의 여행기", ("만지케르트", "1901년")),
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
per_a = lambda path, at=0.3, w=1.0, on=None: arr(path, PER_C, at, w, on)
dash_r = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "red", "dash": True}, **({"on": on} if on else {"at": at}))
dash_b = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "blue", "dash": True}, **({"on": on} if on else {"at": at}))
dash_p = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": PER_C, "dash": True}, **({"on": on} if on else {"at": at}))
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

# ===== 좌표 (경도, 위도) =====
P = {
    # --- 제국 ---
    "const": [28.98, 41.01, "콘스탄티노폴리스"], "nicaea": [29.72, 40.43, "니케아"], "prote": [29.05, 40.87, "프로티섬"],
    "caesarea": [35.48, 38.73, "카이사레이아"], "melitene": [38.31, 38.35, "멜리테네"], "cappadocia": [34.9, 38.45, "카파도키아"],
    "erzurum": [41.27, 39.9, "테오도시우폴리스 · 오늘날 에르주룸"], "ani": [43.57, 40.51, "아니"], "khnus": [41.7, 39.36, "흐누스"],
    "manz": [42.545, 39.147, "만지케르트"], "khliat": [42.49, 38.75, "흘라트"], "van_c": [42.95, 38.62, "반 호수"],
    "iberia": [42.3, 40.4, "이베리아 지방"], "aleppo": [37.16, 36.2, "알레포"], "mosul": [43.13, 36.34, "모술"], "baghdad": [44.36, 33.31, "바그다드"],
    "hierapolis": [37.95, 36.53, "히에라폴리스"], "antioch": [36.16, 36.2, "안티오키아"], "edessa": [38.79, 37.16, "에데사"],
    "anatolia_c": [33.0, 39.0, "아나톨리아"], "syria_c": [38.6, 35.2, "시리아"], "bulgaria": [26.5, 41.6, "불가리아"],
    # --- 전장 (모식 · 만지케르트 남쪽 평원 · 동로마는 북쪽에서 남쪽을, 셀주크는 남쪽에서 북쪽을 봄 → 동로마 왼쪽 = 동쪽) ---
    "byz_camp": [42.55, 39.104, "동로마 진영"], "byz_c": [42.55, 39.088, "가운데 · 황제"], "byz_left": [42.597, 39.088, "왼쪽 · 브리엔니오스"],
    "byz_right": [42.503, 39.088, "오른쪽 · 알리아테스"], "reserve": [42.55, 39.098, "예비대 · 안드로니코스 두카스"],
    "sel_c": [42.55, 39.062, "셀주크군"], "sel_camp": [42.55, 39.047, "셀주크 진영"], "hills": [42.55, 39.036, "낮은 언덕"],
    "byz_adv": [42.55, 39.06, "동로마 가운데"], "plain": [42.55, 39.07, "만지케르트 남쪽 평원"],
}
V = {
    "region": {"center": [38.5, 37.0], "span": 26.0}, "anatolia": {"center": [35.5, 39.0], "span": 16.0},
    "east": {"center": [41.2, 39.3], "span": 8.0}, "van": {"center": [42.55, 38.95], "span": 1.6},
    "field": {"center": [42.55, 39.07], "span": 0.24},
}
LAND = {"home": ["792"], "foreign": ["760", "368", "364", "051", "268", "031", "300", "100", "196", "422"]}

BYZ_C = "#c9242c"
SEL_C = "#1f5fbf"

# --- 반 호수 (개략 다각형) ---
VANZ = [[42.3, 38.55], [42.42, 38.7], [42.5, 38.75], [42.73, 38.79], [43.0, 38.86], [43.3, 39.0], [43.55, 38.9], [43.6, 38.7], [43.35, 38.45],
        [43.15, 38.3], [42.95, 38.35], [42.7, 38.45], [42.5, 38.45], [42.3, 38.55]]
# --- 영역 (개략) ---
BYZZ = [[26.0, 41.9], [28.0, 42.2], [31.5, 41.3], [36.0, 41.7], [41.5, 41.2], [43.8, 41.0], [44.0, 39.6], [42.8, 39.4], [41.5, 39.0], [40.0, 38.2],
        [38.8, 37.4], [37.5, 36.6], [36.0, 36.0], [33.5, 36.1], [30.0, 36.3], [27.0, 37.0], [26.0, 39.5], [26.0, 41.9]]
SELZ = [[43.8, 41.0], [47.0, 41.5], [52.0, 40.0], [52.0, 31.0], [47.0, 30.0], [44.0, 31.0], [41.0, 34.0], [40.5, 36.2], [41.5, 37.3], [42.8, 38.3],
        [44.0, 39.6], [43.8, 41.0]]
# --- 진군로 (개략) ---
MARCH = [[28.98, 41.01], [30.5, 40.6], [32.9, 39.9], [35.5, 39.6], [38.0, 39.7], [40.0, 39.8], [41.27, 39.9]]
MARCH2 = [[41.27, 39.9], [41.7, 39.36], [42.2, 39.2], [42.545, 39.147]]
TO_KH = [[41.7, 39.36], [42.1, 39.0], [42.49, 38.75]]
KH_WEST = [[42.49, 38.75], [41.9, 38.75], [41.4, 38.75]]
RAIDS = [[[43.57, 40.51], [41.0, 39.4], [38.31, 38.35]], [[43.0, 39.8], [39.0, 39.0], [35.48, 38.73]]]
ALP = [[37.16, 36.2], [38.8, 37.2], [40.6, 37.9], [42.0, 38.5], [42.5, 38.85]]
MOSUL_R = [[43.13, 36.34], [42.9, 37.4], [42.6, 38.4], [42.55, 38.9]]
EAST_GO = [[28.98, 41.01], [32.0, 39.5], [35.5, 38.0], [37.95, 36.53]]
RELEASE = [[42.545, 39.147], [41.27, 39.9], [38.0, 39.7]]
CIVIL = [[38.0, 39.6], [36.0, 38.9], [34.9, 38.45]]
FLOOD = [[[43.5, 39.5], [39.0, 39.3], [35.0, 39.1]], [[42.5, 38.0], [38.5, 38.3], [33.5, 38.4]], [[44.0, 40.5], [39.5, 40.4], [33.0, 40.2], [29.72, 40.43]]]

# --- 전장 전열·화살표 (모식) ---
# phalanx face: 경로가 서→동이면 face 1 = 남쪽(화면 아래) · face -1 = 북쪽(화면 위)
BYZ_P = [[42.493, 39.088], [42.607, 39.088]]
BYZ_A = [[42.493, 39.062], [42.607, 39.062]]  # 진영 앞까지 밀고 든 뒤
BYZ_RW = [[42.493, 39.062], [42.528, 39.062]]  # 오른쪽 날개(서쪽)
RES_P = [[42.532, 39.098], [42.568, 39.098]]
SEL_P = [[42.485, 39.062], [42.615, 39.062]]
SEL_B = [[42.475, 39.045], [42.625, 39.045]]  # 물러난 뒤
ADV = [[42.55, 39.084], [42.55, 39.066]]
ADV2 = [[42.55, 39.08], [42.55, 39.052]]
RET = [[42.55, 39.058], [42.55, 39.08], [42.55, 39.096]]
DOUK = [[42.55, 39.1], [42.553, 39.106]]
CR_W = [[42.47, 39.042], [42.478, 39.058], [42.497, 39.07]]
CR_E = [[42.63, 39.042], [42.622, 39.058], [42.603, 39.07]]
CR_C = [[42.55, 39.038], [42.55, 39.054]]
SHOT_W = [[42.49, 39.064], [42.505, 39.08]]
SHOT_E = [[42.61, 39.064], [42.595, 39.08]]
FEINT = [[42.55, 39.064], [42.55, 39.046], [42.53, 39.044], [42.515, 39.056]]
BAS = [[42.53, 39.1], [42.51, 39.075], [42.5, 39.05]]
CIRCLE = [[42.52, 39.106], [42.58, 39.107], [42.585, 39.096], [42.515, 39.096], [42.52, 39.106]]
DESERT = [[42.53, 39.1], [42.52, 39.075], [42.52, 39.05]]
LEFT_TRY = [[42.597, 39.07], [42.575, 39.066], [42.565, 39.064]]
SCATTER = [[[42.55, 39.062], [42.52, 39.09], [42.5, 39.105]], [[42.55, 39.062], [42.58, 39.09], [42.6, 39.105]], [[42.55, 39.062], [42.55, 39.1]]]
ENVOY = [[42.55, 39.05], [42.55, 39.098]]
SOUTH = [[42.6, 38.6], [42.58, 38.85], [42.56, 39.03]]

BYZ = lambda path=BYZ_P, run=0, on=None, at=0, **kw: dict({"k": "phalanx", "path": path, "depth": [6, 7, 8, 8, 8, 7, 6], "face": 1, "px": 4, "color": "red", "at": at},
                                                         **({"run": run, **({"runOn": on} if on else {"runAt": at + 0.2})} if run else {}), **kw)
RES = lambda on=None, at=0, **kw: dict({"k": "phalanx", "path": RES_P, "depth": [4, 5, 5, 4], "face": 1, "px": 4, "color": "red"}, **({"on": on} if on else {"at": at}), **kw)


def SEL(path=SEL_P, bend=0, on=None, at=0, wrap=0, wrapOn=None, **kw):
    d = {"k": "phalanx", "path": path, "depth": [5, 4, 3, 2, 2, 3, 4, 5], "face": -1, "px": 4, "color": "blue", "at": at}
    if bend:
        d.update(bend=bend, **({"bendOn": on} if on else {"bendAt": at + 0.2}))
    if wrap:
        d.update(wrap=wrap, **({"wrapOn": wrapOn} if wrapOn else {"wrapAt": at + 0.4}))
    d.update(kw)
    return d


FIELD = lambda items, tilt=14, **kw: m("field", "field", items, tilt=tilt, **kw)
VAN = lambda items, tilt=10, **kw: m("van", "van", [zone(VANZ, None, 0, color="#5aa0d8")] + items, tilt=tilt, **kw)
EAST = lambda items, tilt=8, **kw: m("east", "east", [zone(VANZ, None, 0, color="#5aa0d8")] + items, tilt=tilt, **kw)
ANA = lambda items, tilt=6, **kw: m("anatolia", "anatolia", [zone(VANZ, None, 0, color="#5aa0d8")] + items, tilt=tilt, **kw)
REG = lambda items, tilt=6, **kw: m("region", "region", [zone(VANZ, None, 0, color="#5aa0d8")] + items, tilt=tilt, **kw)
ZB = lambda at=0, text=None, on=None: zone(BYZZ, text, at, on, color=BYZ_C)
ZS = lambda at=0, text=None, on=None: zone(SELZ, text, at, on, color=SEL_C)
LEG = [{"icon": "enemy", "text": "동로마군", "color": BYZ_C}, {"icon": "ally", "text": "셀주크군", "color": SEL_C}]
LEG_V = LEG + [{"icon": "line", "text": "반 호수", "color": "#5aa0d8"}]
FSCALE = "2 km"
QUESTION = "하루 종일 물러나던 군대가\n어떻게 해 질 녘\n황제를 사로잡았을까"

# ===== 제1막 · 콜드 오프닝 (사건 직격 → 모순 3단 → X 반전 → 중앙 질문 카드 → 타이틀) =====
sc(1, m("anatolia", "field", [BYZ(), SEL(), LOCK("byz_c", 2.2, "황제의 자리")], flight=["anatolia", "east", "van", "field"], flightDur=5.0, hud=True, tilt=14),
   date="1071. 8. 26", clock="해 질 녘", legend=LEG, scale=FSCALE,
   hook={"hud": [HUD("1071년 8월 26일", "해 질 녘 · 만지케르트 들판", "오늘날 튀르키예 동쪽 끝", on="만지케르트")]}, sfx=SW(0) + PING(2.2), src=[1])
sc(1, ai("emperor_fall"), label=DRAMA, src=[2])
sc(1, ph("coin", pos="50% 50%", marks=[mk("로마노스 디오게네스", 0.5, 0.1, "로마노스")]), label=plabel("coin"), src=[1])
sc(1, punch("팔백여 년 만에", "로마 황제가 적에게 산 채로 붙잡히다"), src=[1])
sc(2, FIELD([BYZ(run=40, on="하루"), SEL(bend=30, on="물러나기만")]), legend=LEG, scale=FSCALE,
   hook={"hud": [HUD("하루 종일", "셀주크군은", "맞서지 않고 물러나기만", color="#FF3B30", on="하루")]}, src=[1, 2])
sc(1, ai("empty_camp"), label=DRAMA, hook={"hud": [HUD("해 질 녘", "황제의 군대", "셀주크 진영까지", color="#FF3B30", on="진영까지")]}, src=[7])
sc(1, FIELD([BYZ(), SEL(), dash_b(ENVOY, on="평화를"), badge("sel_c", "평화 제안", SEL_C, on="평화를", dy=60)]), legend=LEG, scale=FSCALE,
   hook={"hud": [HUD("전날", "먼저 평화를 청한 쪽", "셀주크의 술탄", color="#FF3B30", on="술탄이었습니다")]}, src=[1, 2])
sc(2, black("화살 비에 몰살당한 대군?", "죽은 병사는 생각보다 적었다"), hook={"neg": {"text": "몰살당한 패배", "on": "몰살당한", "xOn": "생각보다"}}, src=[1])
sc(1, FIELD([BYZ(), SEL(), LOCK("byz_c", 0, "황제")]), legend=LEG, scale=FSCALE, hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "황제를 사로잡았다", "sub": "만지케르트 전투 · 1071년", "at": 0, "q": pin("mini")}, flash=True)
next_act()

# ===== 제2막 · 흔들리는 제국 =====
sc(2, ANA([ZB(0.1, "동로마"), LOCK("const", on="바실레이오스가"), LOCK("bulgaria", on="불가리아를")]),
   chapter={"num": "제2막", "title": "흔들리는 제국"}, date="1025", legend=LEG, scale="300 km", sfx=SW(0), src=[1])
sc(2, ANA([ZB(), LOCK("const", 0, "콘스탄티노폴리스"), badge("const", "황제 자리가 쉴 새 없이", BYZ_C, on="쉴 새", dy=60), badge("anatolia_c", "군대는 돈만 먹는 하마?", "#111", on="하마로", dy=-60)]), src=[1])
sc(3, EAST([ZB(), LOCK("iberia", on="이베리아"), badge("iberia", "지방 군대를 흩다", BYZ_C, on="흩어", dy=-60)]), date="1053", legend=LEG, scale="100 km", src=[1])
sc(2, ai("mercenaries", lower={"date": "11세기", "title": "돈으로 산 군대", "sub": "노르만인 · 프랑크인 · 튀르크계 부족"}), label=DRAMA, src=[2])
sc(2, globe([62.0, 40.0], [44.4, 33.3], [[62.0, 40.0], [55.0, 37.5], [50.0, 35.0], [44.36, 33.31]],
            [{"ll": [62.0, 40.0], "text": "중앙아시아 초원"}, {"ll": [44.36, 33.31], "text": "바그다드", "on": "셀주크"}], on="셀주크", dur=3.6))
sc(2, REG([ZS(on="술탄이라는", text="셀주크"), LOCK("baghdad", on="바그다드에"), badge("baghdad", "술탄", SEL_C, on="술탄이라는", dy=60)]), date="1055", legend=LEG, scale="500 km")
sc(2, ai("alp_arslan", lower={"date": "1063년~", "title": "알프 아르슬란", "sub": "용감한 사자"}), label=DRAMA, src=[3, 5])
sc(2, ph("ani", pos="50% 55%", marks=[mk("아니의 성벽", 0.5, 0.12, "아니를")], counters=[cnt(25, "일", "아니 포위", on="이십오", fmt="0")]), label=plabel("ani"), date="1064", src=[1])
sc(1, EAST([ZB(), LOCK("ani", 0, "아니"), dash_b(RAIDS[0], on="쳐들어옵니다"), dash_b(RAIDS[1], on="깊숙이")]), legend=LEG, scale="100 km", src=[2])
sc(2, ANA([ZB(), LOCK("caesarea", on="카이사레이아까지"), clash("caesarea", on="약탈당했죠", size=0.8)]), date="1067", legend=LEG, scale="300 km", src=[2])
sc(2, ANA([ZB(), LOCK("const", on="수도"), badge("const", "어린 아들들만", BYZ_C, on="어린", dy=60)]), src=[6])
sc(1, ai("palace_news", lower={"date": "1067년", "title": "콘스탄티노폴리스", "sub": "동쪽에서 들어오는 나쁜 소식"}), label=DRAMA, src=[6])
sc(2, ph("coin", pos="50% 50%", kb="out", marks=[mk("로마노스 디오게네스", 0.5, 0.1, "카파도키아")]), label=plabel("coin"), src=[6])
sc(2, text("용감하고 너그러운 장군", "yellow", "다만 성미가 급하다는 평"))
sc(3, ai("wedding", lower={"date": "1068년 1월 1일", "title": "황제가 된 장군", "sub": "에우도키아와의 결혼"}), label=DRAMA, date="1068", src=[6])
sc(2, ANA([ZB(), LOCK("const", 0, "콘스탄티노폴리스"), badge("const", "학자가 아니라 장군", BYZ_C, on="장군이다", dy=60)]), legend=LEG, scale="300 km")
sc(3, doc("두카스 가문", ["죽은 황제의 가문", "죽은 황제의 동생 · 요안니스 두카스", "조카들의 자리를 빼앗겼다"], "정적", "research.md [6] 요지"), src=[6])
sc(2, ph("coin", pos="50% 50%", marks=[mk("금화 앞면 · 두카스 가문의 공동 황제들", 0.5, 0.88, "사위", "white")]), label=plabel("coin"), src=[2])
sc(2, REG([ZB(), ZS(), red_a(EAST_GO, on="동쪽으로", w=1.2)]), legend=LEG, scale="500 km")
sc(1, REG([ZB(), ZS(), LOCK("hierapolis", on="히에라폴리스를")]), src=[1])
sc(2, ai("phantom_riders", lower={"date": "1068~1070년", "title": "잡히지 않는 적", "sub": "늘 사라지는 튀르크 기마병"}), label=DRAMA)
next_act()

# ===== 제3막 · 둘로 나눈 군대 =====
sc(2, ANA([ZB(), dash_r(MARCH, on="떠나")]), pauseBefore=0.5, chapter={"num": "제3막", "title": "둘로 나눈 군대"}, date="1071 봄", legend=LEG, scale="300 km", sfx=SW(0), src=[1, 2])
sc(2, ANA([ZB(), red_a(MARCH + MARCH2[1:], on="곧장", w=1.2), LOCK("manz", on="만지케르트까지")], counters=[cnt(1100, "km", "콘스탄티노폴리스 → 만지케르트 (직선)", on="천백", fmt="0")]),
   legend=LEG, scale="300 km")
sc(2, ai("baggage_train", lower={"date": "1071년 여름", "title": "동쪽으로", "sub": "끝없는 짐수레 행렬"}), label=DRAMA, src=[7])
sc(2, VAN([LOCK("manz", on="만지케르트와"), LOCK("khliat", on="흘라트였죠"), LOCK("van_c", on="반 호수")]), legend=LEG_V, scale="20 km", src=[1])
sc(2, cmp("일부 기록", "30만", "오늘날 학자", "4만~7만", "red", "red"), src=[1, 2, 7])
sc(3, ai("multinational_army", lower={"date": "1071년", "title": "하나가 아닌 군대", "sub": "그리스인 · 아르메니아인 · 조지아인 · 불가르인 · 노르만인"}), label=DRAMA, src=[1, 2])
sc(2, {"type": "troops", "side": "pe", "profile": [6] * 14, "title": "동로마 원정군",
       "labels": [{"text": "튀르크계 기병 · 우즈 · 페체네그", "x": 0.5, "y": 0.42, "color": "yellow", "on": "우즈인과"}]}, src=[1, 2])
sc(1, punch("이 사람들을 기억해 두세요", "우즈인 · 페체네그인 기병"))
sc(3, EAST([ZB(), unit("erzurum", "예비대 · 안드로니코스 두카스", "red", 0.2, pulse=True)]), legend=LEG, scale="100 km", src=[1])
sc(1, EAST([ZB(), unit("erzurum", "예비대", "red", 0), badge("erzurum", "정적의 아들에게 등 뒤를", BYZ_C, on="정적의", dy=60)]), legend=LEG, scale="100 km")
sc(2, REG([ZB(), ZS(), LOCK("aleppo", on="시리아에"), badge("aleppo", "관심은 남쪽", SEL_C, on="이집트였거든요", dy=60)]), legend=LEG, scale="500 km", src=[1, 2, 3])
sc(3, REG([ZB(), ZS(), mark("aleppo", "blue", text="술탄", on="술탄에게"), dash_b(ALP, on="북쪽으로")]), src=[1])
sc(2, REG([ZB(), ZS(), blue_a(ALP, 0, 1.2), blue_a(MOSUL_R, on="모술에서", w=1.2)], counters=[cnt(30000, "기", "알레포 · 모술의 기병", on="삼만")]), src=[1])
sc(2, EAST([ZB(), LOCK("erzurum", on="테오도시우폴리스에"), dash_r(MARCH[-3:], 0.1)]), date="1071. 6", legend=LEG, scale="100 km", src=[1])
sc(3, ai("emperor_tent", lower={"date": "1071년 여름", "title": "테오도시우폴리스", "sub": "술탄은 아직 멀리 있다"}), label=DRAMA, src=[1])
sc(2, VAN([red_a(MARCH2, on="둘로", w=1.2), red_a(TO_KH, on="흘라트로", w=1.2), badge("khliat", "타르카네이오테스 · 절반 가까이", BYZ_C, on="절반", dy=-60)]),
   legend=LEG_V, scale="20 km", src=[1, 2])
sc(3, VAN([line([[42.545, 39.147], [42.49, 38.75]], on="사십"), LOCK("khliat", 0, "흘라트"), LOCK("manz", 0, "만지케르트")],
          counters=[cnt(40, "km", "만지케르트 → 흘라트", on="사십", fmt="0")]), legend=LEG_V, scale="20 km")
sc(2, VAN([dash_r(TO_KH, on="노르만"), red_a(MARCH2, on="만지케르트로", w=1.2)]), legend=LEG_V, scale="20 km", src=[1])
sc(2, ph("manz1901", pos="50% 55%", marks=[mk("만지케르트 · 1901년 모습", 0.5, 0.12, "만지케르트")]), label=plabel("manz1901"), date="1071. 8. 23", src=[1])
sc(1, VAN([LOCK("manz", 0, "만지케르트 · 황제"), dash_b(SOUTH, on="가까이")]), legend=LEG_V, scale="20 km", src=[1])
sc(2, VAN([unit("manz", "황제", "red", 0), ring("manz", 6, "다 알고 있었다", "#ffd400", on="다 알고"), badge("khliat", "술탄은 어디에?", BYZ_C, on="전혀", dy=60)]), src=[1])
sc(1, VAN([unit("manz", "황제", "red", 0), badge("manz", "눈을 가린 채 씨름판에", "#111", on="눈을", dy=-60)]), legend=LEG_V, scale="20 km")
next_act()

# ===== 제4막 · 사라진 절반 =====
MID = [nid()]
sc(1, FIELD([unit("byz_camp", "동로마 진영", "red", 0), clash("byz_right", on="습격을", size=0.7)]), pauseBefore=0.5,
   chapter={"num": "제4막", "title": "사라진 절반"}, date="1071. 8. 24", legend=LEG, scale=FSCALE, sfx=SW(0), src=[1])
sc(3, FIELD([unit("byz_camp", "동로마 진영", "red", 0), red_a(BAS, on="바실라케스에게", w=1.1)]), legend=LEG, scale=FSCALE, src=[1])
sc(2, ai("basilakes_ambush", lower={"date": "8월 24일", "title": "바실라케스", "sub": "돌아오지 못한 기병"}), label=DRAMA, src=[1])
sc(1, FIELD([unit("byz_camp", "동로마 진영", "red", 0), badge("byz_camp", "브리엔니오스 · 상처 세 군데", BYZ_C, on="브리엔니오스도", dy=-60)]), date="8. 25", legend=LEG, scale=FSCALE, src=[2])
sc(2, ai("night_arrows", lower={"date": "8월 25일 밤", "title": "잠들지 못한 진영", "sub": "어둠 속의 화살"}), label=DRAMA)
sc(2, FIELD([unit("byz_camp", "동로마 진영", "red", 0), dash_b(CIRCLE, on="쫓겨"), badge("byz_camp", "적인가 아군인가", "#111", on="가려내지", dy=-60)], tone="night"),
   legend=LEG, scale=FSCALE)
sc(2, FIELD([unit("byz_camp", "동로마 진영", "red", 0), blue_a(DESERT, on="넘어간", w=1.0), badge("hills", "우즈 용병 일부", SEL_C, on="넘어간", dy=-50)], tone="night"),
   legend=LEG, scale=FSCALE, src=[1, 2])
sc(3, FIELD([unit("byz_camp", "동로마 진영", "red", 0), badge("byz_camp", "싸늘해진 눈길", BYZ_C, on="싸늘해졌죠", dy=-60), badge("byz_c", "믿을 수 없는 전우", "#111", on="전우를", dy=60)], tone="night"), legend=LEG, scale=FSCALE)
sc(2, VAN([LOCK("khliat", on="흘라트로"), ring("khliat", 5, "돌아오지 않는 절반", "#ffd400", on="돌아오지")]), legend=LEG_V, scale="20 km", src=[1])
sc(2, VAN([LOCK("khliat", 0, "흘라트"), badge("khliat", "이슬람 쪽 기록 · 술탄이 무찔렀다", SEL_C, on="무찔렀다고", dy=60)]), src=[1])
sc(2, VAN([LOCK("khliat", 0, "흘라트"), dash_r(KH_WEST, on="서쪽으로"), badge("khliat", "동로마 쪽 기록 · 싸움 없음", BYZ_C, on="나오지", dy=60)]), src=[1])
sc(1, FIELD([BYZ(path=[[42.52, 39.088], [42.58, 39.088]], on="절반을"), badge("byz_camp", "절반만 남은 군대", BYZ_C, on="절반을", dy=-60)]), legend=LEG, scale=FSCALE, src=[1, 2])
sc(2, ai("seljuk_envoy", lower={"date": "8월 25일", "title": "술탄의 사자", "sub": "평화를 맺자"}), label=DRAMA, src=[1, 2])
sc(3, REG([ZB(), ZS(), LOCK("aleppo", 0, "알레포"), badge("syria_c", "여전히 남쪽을 보는 술탄", SEL_C, on="남쪽을", dy=60), badge("baghdad", "병사들 급여 부족", SEL_C, on="돈도", dy=60)]),
   legend=LEG, scale="500 km", src=[2, 3])
sc(3, doc("평화 제안과 대답", ["술탄 · 평화를 맺자", "황제 · 진영을 비우고 물러나라", "사실상 싸우자는 대답"], "거절", "research.md [1][2] 요지"), src=[1, 2])
sc(3, ph("coin", pos="50% 50%", marks=[mk("빈손으로 돌아갈 수 없다", 0.5, 0.1, "빈손으로")]), label=plabel("coin"))
sc(2, FIELD([BYZ(), SEL(at=0.1), badge("sel_c", "드디어 눈앞에", SEL_C, on="눈앞에", dy=60)]), legend=LEG, scale=FSCALE)
sc(2, ai("white_robe", lower={"date": "8월 26일 아침", "title": "알프 아르슬란", "sub": "수의 같은 흰 옷"}), label=DRAMA, date="8. 26", src=[1])
sc(2, FIELD([SEL(), badge("sel_c", "죽을 각오", SEL_C, on="각오다", dy=60)]), legend=LEG, scale=FSCALE)
next_act()

# ===== 제5막 · 물러서는 초승달 =====
MID.append(nid())
sc(1, FIELD([BYZ(on="늘어섭니다", at=0.1), unit("byz_camp", "동로마 진영", "red", 0)]), pauseBefore=0.5,
   chapter={"num": "제5막", "title": "물러서는 초승달"}, date="1071. 8. 26", clock="아침", legend=LEG, scale=FSCALE, sfx=SW(0), src=[1, 2])
sc(2, VAN([LOCK("manz", 0, "만지케르트"), ring("plain", 5, "남쪽 평원", "#ffd400", on="평원이었는데요"), badge("plain", "낮은 언덕", "#111", on="언덕들이", dy=70)]),
   legend=LEG_V, scale="20 km", src=[7])
sc(2, FIELD([BYZ(), mark("byz_c", "red", text="황제", on="황제가"), mark("byz_left", "red", text="브리엔니오스", on="브리엔니오스가"),
             mark("byz_right", "red", text="알리아테스", on="알리아테스가")]), legend=LEG, scale=FSCALE, src=[1])
sc(3, FIELD([BYZ(), RES(on="예비대가"), ring("reserve", 0.9, "열쇠", "#ffd400", on="열쇠입니다")]), legend=LEG, scale=FSCALE, sfx=PING(2.0), src=[1, 7])
sc(2, FIELD([BYZ(), RES(), SEL(on="초승달", bend=-25)]), legend=LEG, scale=FSCALE, src=[1, 2])
sc(1, FIELD([BYZ(run=40, on="나아갑니다"), RES(), SEL()]), legend=LEG, scale=FSCALE)
sc(2, FIELD([BYZ(run=40), RES(), SEL(bend=50, on="물러납니다"), dash_b(SHOT_W, on="화살이"), dash_b(SHOT_E, on="화살이")]), legend=LEG, scale=FSCALE, src=[1, 2])
sc(2, ai("horse_archers", lower={"date": "8월 26일 오후", "title": "셀주크 기마궁수", "sub": "다가가면 물러나고 멈추면 쏜다"}), label=DRAMA, src=[1])
sc(1, FIELD([BYZ(run=40), RES(), SEL(bend=50), badge("byz_c", "한 번도 맞붙지 못하다", BYZ_C, on="맞붙지", dy=-60)]), legend=LEG, scale=FSCALE, src=[1])
sc(2, ai("cataphract", lower={"date": "11세기", "title": "동로마 중기병", "sub": "쇠미늘 갑옷과 긴 창"}), label=DRAMA)
sc(2, FIELD([BYZ(run=40), RES(), SEL(bend=50), badge("byz_c", "망치", BYZ_C, on="망치는", dy=-60), badge("sel_c", "내리칠 곳을 주지 않는다", SEL_C, on="내주지", dy=70)]), legend=LEG, scale=FSCALE)
sc(3, FIELD([BYZ(path=BYZ_A, at=0), RES(), SEL(path=SEL_B, bend=40), red_a(ADV2, on="멈추지", w=1.2), badge("byz_c", "조금만 더", BYZ_C, on="조금만", dy=-60)]), legend=LEG, scale=FSCALE)
sc(2, FIELD([BYZ(path=BYZ_A), SEL(path=SEL_B, bend=40), dash_b(FEINT, on="쫓아오게"), badge("sel_c", "쫓게 하고 지치게 하고", SEL_C, on="지치게", dy=70)]), legend=LEG, scale=FSCALE)
sc(2, doc("동로마 병법서의 가르침", ["말 탄 유목민을 함부로 쫓지 말 것", "쫓다 보면 대열이 흩어진다"], "경고", "요지 · 확인 안 된 사실 목록"))
sc(2, ph("coin", pos="50% 50%", kb="out", marks=[mk("오늘 이기지 못하면 내일이 없다", 0.5, 0.1, "내일이")]), label=plabel("coin"))
sc(2, FIELD([BYZ(path=BYZ_A), RES(), SEL(path=SEL_B, bend=40), LOCK("sel_camp", on="셀주크 진영까지")]), clock="해 질 무렵", legend=LEG, scale=FSCALE, src=[7])
sc(2, ai("empty_camp", kb="out", lower={"date": "8월 26일 저녁", "title": "셀주크 진영", "sub": "텅 비어 있었다"}), label=DRAMA, src=[7])
sc(1, punch("자 황제의 처지는?", "해 질 녘 · 텅 빈 적 진영 앞"))
sc(2, FIELD([BYZ(path=BYZ_A), RES(), badge("byz_c", "아침부터 갑옷을 입고", BYZ_C, on="아침부터", dy=-60), badge("byz_adv", "목은 타고 다리는 무겁고", "#111", on="목은", dy=70)]), legend=LEG, scale=FSCALE)
sc(2, FIELD([BYZ(path=BYZ_A), RES(), LOCK("byz_camp", on="진영은"), badge("byz_camp", "지키는 병사 거의 없음", BYZ_C, on="거의", dy=-50), dash_b([[42.63, 39.09], [42.58, 39.103]], on="덮칠")]),
   legend=LEG, scale=FSCALE)
sc(2, FIELD([BYZ(path=BYZ_A), RES(), SEL(path=SEL_B, bend=40), badge("byz_c", "진영을 잃는다", BYZ_C, on="잃는다", dy=-60)]), legend=LEG, scale=FSCALE)
sc(2, FIELD([BYZ(path=BYZ_A), RES(), dash_r(RET, on="되돌아가라"), mark("byz_adv", "red", text="황제의 깃발", on="깃발이")]), legend=LEG, scale=FSCALE, src=[1, 2])
sc(1, FIELD([BYZ(path=BYZ_A), RES(), unit("hills", "셀주크군", "blue", 0.1, pulse=True), badge("hills", "기다리던 순간", SEL_C, on="기다리던", dy=40)]), legend=LEG, scale=FSCALE)
next_act()

# ===== 제6막 · 해 질 녘 =====
MID.append(nid())
sc(2, FIELD([BYZ(path=BYZ_A), RES(), badge("byz_right", "보이는 건 돌아선 깃발뿐", BYZ_C, on="깃발뿐이었죠", dy=-60)]), pauseBefore=0.5,
   chapter={"num": "제6막", "title": "해 질 녘"}, clock="해 질 녘", legend=LEG, scale=FSCALE, sfx=SW(0), src=[1])
sc(2, FIELD([BYZ(path=[[42.528, 39.062], [42.607, 39.062]]), BYZ(path=BYZ_RW, run=-60, on="벗어나기"), RES()]), legend=LEG, scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(path=BYZ_A), RES(), SEL(path=SEL_B, on="말을", at=0.1), blue_a(CR_W, on="말을", w=1.3), blue_a(CR_E, on="말을", w=1.3), blue_a(CR_C, on="덮쳐", w=1.3)]),
   legend=LEG, scale=FSCALE, sfx=FAR(0.5), src=[1, 2])
sc(1, ai("arrow_dusk", lower={"date": "8월 26일 해 질 녘", "title": "돌아선 군대", "sub": "등 뒤로 쏟아지는 화살"}), label=DRAMA, src=[2])
sc(2, FIELD([BYZ(path=BYZ_A), RES(), ring("reserve", 0.9, "예비대", "#ffd400", on="예비대였죠")]), legend=LEG, scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(path=BYZ_A), RES(), red_a(DOUK, on="물러나", w=1.2), badge("reserve", "싸우러 오지 않다", BYZ_C, on="싸우러", dy=-60)]), legend=LEG, scale=FSCALE, src=[1, 2])
sc(1, FIELD([BYZ(path=BYZ_A), unit("byz_camp", "예비대 · 진영으로", "red", 0), badge("byz_camp", "황제가 죽었다?", "#111", on="소문을", dy=-50)]), legend=LEG, scale=FSCALE, src=[2])
sc(1, punch("등 뒤를 지킬 사람이", "먼저 등을 돌렸다"))
sc(3, doc("안드로니코스의 계산?", ["황제가 이기면 · 두카스 가문의 길이 끊긴다", "황제가 사라지면 · 사촌 미카엘이 홀로 황제"], "의문", "research.md 요지"), src=[1, 2])
sc(1, FIELD([BYZ(path=BYZ_A), unit("byz_camp", "예비대", "red", 0), badge("reserve", "배신인가 겁인가", "#111", on="배신을", dy=-60)]), legend=LEG, scale=FSCALE)
sc(2, FIELD([BYZ(path=[[42.528, 39.062], [42.607, 39.062]], run=-30, on="왼쪽"), BYZ(path=BYZ_RW, run=-80, on="무너집니다"), SEL(path=SEL_B, wrap=60, wrapOn="흩어지고"),
             clash("byz_right", on="흩어지고")]), legend=LEG, scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(path=[[42.54, 39.062], [42.56, 39.062]]), red_a(LEFT_TRY, on="달려가려", w=1.0), blue_a(CR_E, on="막혀", w=1.3)]), legend=LEG, scale=FSCALE, src=[2])
sc(1, FIELD([BYZ(path=[[42.54, 39.062], [42.56, 39.062]]), ring("byz_adv", 0.8, "황제와 곁의 병사들", "#ffd400", on="가운데에는"), blue_a(CR_W, 0.1), blue_a(CR_E, 0.1), blue_a(CR_C, 0.1)]),
   legend=LEG, scale=FSCALE)
sc(3, ai("emperor_fighting", lower={"date": "8월 26일 해 질 녘", "title": "로마노스 디오게네스", "sub": "달아나지 않은 황제"}), label=DRAMA, src=[2])
sc(3, FIELD([clash("byz_adv", 0.1, 1.1), LOCK("byz_adv", on="사로잡힙니다", text="황제 사로잡힘")], tone="night"), legend=LEG, scale=FSCALE, src=[1, 2])
sc(2, FIELD([unit("byz_adv", "황제 사로잡힘", "red", 0)], tone="night"), legend=LEG, scale=FSCALE,
   clip=CLIP("미카엘 아탈레이아테스 『역사』 · 영어 번역 인용에서 재구성", "온 군대가 달아나고\n황제는 [[지켜 줄 이 없이]] 홀로 남았다", on="온"), src=[2])
sc(1, FIELD([unit("byz_adv", "황제 사로잡힘", "red", 0), badge("byz_camp", "무너진 건 군대만이 아니었다", "#111", on="군대만이", dy=-50)], tone="night"), legend=LEG, scale=FSCALE)
sc(1, ai("abandoned_field", lower={"date": "8월 26일 밤", "title": "만지케르트 들판", "sub": "주인 잃은 방패와 짐수레"}), label=DRAMA)
sc(2, FIELD([unit("byz_adv", "만지케르트 들판", "red", 0)], counters=[cnt(8000, "명", "동로마 사망 추정 · 2천~8천", on="팔천")], tone="night"), legend=LEG, scale=FSCALE, src=[1])
sc(2, FIELD([dash_r(SCATTER[0], on="흩어졌거든요"), dash_r(SCATTER[1], on="흩어졌거든요"), dash_r(SCATTER[2], on="흩어져")], tone="night"), legend=LEG, scale=FSCALE, src=[1])
sc(1, punch("황제 한 사람이 사라졌다", "1071년 8월 26일 밤"))
next_act()

# ===== 제7막 · 답 =====
sc(2, ai("captive_night", lower={"date": "8월 26일 밤", "title": "셀주크 진영", "sub": "먼지투성이 포로"}), label=DRAMA, pauseBefore=0.5,
   chapter={"num": "제7막", "title": "답"}, date="1071. 8. 26", clock="밤", sfx=SW(0), src=[1])
sc(2, ph("mini", pos="50% 45%", marks=[mk("술탄과 황제 · 15세기 프랑스 필사본", 0.5, 0.1, "발을")]), label=plabel("mini"), src=[1, 2])
sc(3, ai("sultan_tent", lower={"date": "1071년 8월", "title": "술탄의 천막", "sub": "사슬을 풀어 준 술탄"}), label=DRAMA, src=[2])
sc(4, doc("스킬리체스가 전하는 대화", ["술탄 · 내가 당신 손에 잡혔다면 어떻게 했겠소?", "황제 · 아마 매질해 죽였을 것이오"], "대화", "research.md [2] 요지"), src=[2])
sc(2, black("나는 당신을 따라 하지 않겠소", "술탄 알프 아르슬란 · 스킬리체스의 기록"), src=[2])
sc(2, ph("mini", pos="50% 45%", kb="out", marks=[mk("뒷날 다듬어진 이야기?", 0.5, 0.1, "다듬어진")]), label=plabel("mini"))
sc(3, cmp("처음 부른 몸값", "금화 1천만 닢", "줄여 준 몸값", "150만 닢", "blue", "blue"), src=[1])
sc(1, REG([ZB(), ZS()], counters=[cnt(1500000, "닢", "몸값", on="백오십만"), cnt(360000, "닢", "해마다", on="삼십육만")]), legend=LEG, scale="500 km", src=[1, 2])
sc(2, REG([ZB(), ZS(), LOCK("antioch", on="안티오키아와"), LOCK("edessa", on="에데사"), LOCK("manz", on="만지케르트"), badge("syria_c", "국경 정리", SEL_C, on="국경을", dy=60)]), src=[1, 2, 3])
sc(1, EAST([ZB(), dash_r(RELEASE, on="풀려납니다")]), legend=LEG, scale="100 km", src=[1])
sc(2, ANA([ZB(), LOCK("const", on="콘스탄티노폴리스에서"), badge("const", "미카엘 · 홀로 황제", BYZ_C, on="미카엘을", dy=60)]), date="1071 가을", legend=LEG, scale="300 km", src=[1, 2])
sc(2, ANA([ZB(), dash_r(CIVIL, on="맞서다"), LOCK("cappadocia", on="항복하죠", text="항복")]), src=[1])
sc(1, ANA([ZB(), LOCK("cappadocia", 0, "항복"), badge("cappadocia", "목숨만은 살려 준다는 약속", BYZ_C, on="목숨만은", dy=60)]), legend=LEG, scale="300 km", src=[1])
sc(2, ANA([ZB(), LOCK("prote", on="프로티에서")]), date="1072", legend=LEG, scale="300 km", src=[4, 8])
sc(1, ANA([ZB(), ZS(), LOCK("prote", 0, "프로티섬"), badge("anatolia_c", "술탄과의 약속도 사라지다", "#111", on="약속도", dy=-60)]), legend=LEG, scale="300 km")
sc(2, globe([42.5, 39.1], [64.5, 39.0], [[42.53, 39.14], [52.0, 38.5], [64.5, 39.0]],
            [{"ll": [42.53, 39.14], "text": "만지케르트"}, {"ll": [64.5, 39.0], "text": "동쪽 원정길 · 1072년 말", "on": "원정길에서"}], on="원정길에서", dur=3.6), src=[5])
sc(1, ANA([ZB(), ZS()] + [dash_b(f, on="밀려들기") for f in FLOOD]), legend=LEG, scale="300 km", src=[1, 2])
sc(1, ANA([ZS(), LOCK("nicaea", on="니케아가"), LOCK("const", 0, "콘스탄티노폴리스")]), date="1077 무렵", src=[1, 2])
sc(2, globe([29.0, 41.0], [12.5, 41.9], [[28.98, 41.01], [21.0, 40.5], [12.48, 41.9]],
            [{"ll": [28.98, 41.01], "text": "콘스탄티노폴리스"}, {"ll": [12.48, 41.9], "text": "로마 · 교황", "on": "교황에게"}], on="교황에게", dur=3.6))
sc(2, m("van", "field", [BYZ(), SEL(), LOCK("byz_c", 0.2, "황제")], flight=["van", "field"], flightDur=3.0, tilt=14), legend=LEG, scale=FSCALE)
sc(2, FIELD([BYZ(path=BYZ_A), SEL(path=SEL_B, bend=40), badge("sel_c", "답은 화살 비가 아니다", SEL_C, on="화살", dy=70)]), legend=LEG, scale=FSCALE)
sc(1, FIELD([BYZ(path=BYZ_A, run=-40, on="등을"), dash_r(RET, on="늘어지고"), SEL(path=SEL_B, wrap=60, wrapOn="등을")]), legend=LEG, scale=FSCALE)
sc(2, checklist("황제를 무너뜨린 세 가지", [{"text": "둘로 나눈 군대", "on": "둘로"}, {"text": "믿을 수 없는 용병", "on": "용병이었습니다"}, {"text": "먼저 돌아선 예비대", "on": "예비대였죠"}]))
sc(2, ANA([ZB(), LOCK("const", on="수도에서"), badge("const", "진짜 패배는 수도에서", BYZ_C, on="수도에서", dy=60)]), legend=LEG, scale="300 km")
sc(2, globe([42.5, 39.1], [-3.9, 56.1], [[42.53, 39.14], [20.0, 48.0], [-3.94, 56.12]],
            [{"ll": [42.53, 39.14], "text": "만지케르트 · 1071"}, {"ll": [-3.94, 56.12], "text": "스털링 다리 · 1297", "on": "스코틀랜드"}], on="스코틀랜드", dur=3.6))
sc(1, ai("next_bridge", lower={"date": "다음 이야기", "title": "1297년 스코틀랜드", "sub": "좁은 다리 앞에서"}), label=DRAMA)
sc(1, {"type": "endcard", "title": "만지케르트 들판에 쓰러진 모든 이들을 기억하며", "q": pin("manz1901")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))

# ===== 재연 그림 — 실사풍 시네마틱 재연 (지도사 표준 4-5항 · Cloudflare FLUX 무료 엔진) =====
RE = "Cinematic photorealistic historical reenactment, 1071 AD, Byzantine Empire and Seljuk Turks in eastern Anatolia near Lake Van, wide dry summer steppe plain with low hills, natural film color, 35mm documentary still, "
BYZS = "Byzantine Roman soldiers in iron helmets, mail and lamellar armor with kite and round shields and dark red banners"
SELS = "11th century Seljuk Turkic horse archers in quilted coats, fur-trimmed caps and light mail with composite bows on small steppe horses, plain dark blue banners"
END = ", people seen from behind or at a distance, faces not identifiable, no blood, no gore, no text, no letters, no captions, no logos, no readable symbols, no religious figures depicted."
AI = {
    "emperor_fall": RE + "dusk, orange sky, a fallen warhorse on the grass and a lone Byzantine emperor in a dark purple cloak and gilded armor on one knee holding his wounded hand, a sword dropped beside him, distant horsemen closing in, seen from behind at a distance" + END,
    "empty_camp": RE + "late afternoon, " + BYZS + " walking into an abandoned steppe camp with empty felt tents and cold campfires, low hills beyond, seen from a high distance" + END,
    "mercenaries": RE + "a mixed mercenary army camp, Norman knights with kite shields, Frankish soldiers and Turkic steppe horsemen side by side, tents and horses, seen from a distance" + END,
    "alp_arslan": RE + "a Seljuk sultan in a white turban and long dark coat riding a grey horse at the head of a column of " + SELS + ", seen from behind on a dusty road" + END,
    "palace_news": RE + "inside a Byzantine palace hall with gold mosaics and marble columns, a messenger kneeling before a crowned empress on a throne surrounded by courtiers, seen from far behind" + END,
    "wedding": RE + "inside a great domed Byzantine church lit by candles, a crowned couple standing before an altar with clergy and courtiers, seen from far behind" + END,
    "phantom_riders": RE + "a column of " + BYZS + " marching through an empty valley while far away a band of Turkic horsemen disappears over a ridge in a cloud of dust, seen from a high distance" + END,
    "baggage_train": RE + "an endless line of ox carts, pack mules and marching " + BYZS + " crossing the Anatolian plateau, dust in the air, seen from a hill far away" + END,
    "multinational_army": RE + "a vast multinational Byzantine army drawn up on a plain, Greek, Armenian, Georgian and Bulgarian soldiers with different shields, Norman knights and Turkic horsemen, many banners, seen from a high distance" + END,
    "emperor_tent": RE + "inside a large Byzantine command tent at night, generals in armor standing around a table with a map, an emperor in a purple cloak pointing, oil lamps, seen from behind" + END,
    "basilakes_ambush": RE + "Byzantine cavalry riding into a scattered ambush of " + SELS + " shooting arrows from the low hills, dust, seen from a high distance" + END,
    "night_arrows": RE + "night, a Byzantine army camp with campfires surrounded in the dark by riding horse archers shooting arrows, soldiers sheltering behind shields, moonlight, seen from far away" + END,
    "seljuk_envoy": RE + "a small group of Seljuk envoys on horseback under a white flag riding toward a Byzantine camp with red banners, seen from a distance" + END,
    "white_robe": RE + "morning, a Seljuk sultan in a plain white robe on a grey horse before rows of " + SELS + ", seen from behind and far away" + END,
    "horse_archers": RE + SELS + " galloping in a wide crescent and shooting arrows while turning back on their saddles, a heavy Byzantine line in the distance, dust, seen from a high distance" + END,
    "cataphract": RE + "heavy Byzantine armored cavalry in mail and lamellar with long lances and red pennants advancing at a walk across the plain, seen from the side at a distance" + END,
    "arrow_dusk": RE + "dusk, a Byzantine army turning back toward its camp while a sky full of arrows falls from Seljuk horsemen sweeping down from low hills, seen from a high distance" + END,
    "emperor_fighting": RE + "dusk, a Byzantine emperor in a purple cloak fighting on foot with a sword among a small ring of guards with red banners, surrounded by horsemen, dust, seen from far away" + END,
    "abandoned_field": RE + "night after a battle, an empty plain covered with abandoned shields, spears and overturned carts under a dark blue sky, distant campfires, no people" + END,
    "captive_night": RE + "night, torchlight, Seljuk guards leading a dusty captive in a torn purple cloak into a large felt tent camp, seen from behind" + END,
    "sultan_tent": RE + "inside a large Seljuk felt tent with carpets, a sultan in white and a captive emperor in a purple cloak seated across from each other at a low table, seen from far behind" + END,
    "next_bridge": "Cinematic photorealistic historical reenactment, 1297 AD Scotland, a narrow wooden bridge over a winding river below a rocky castle hill, green marshy fields, armored knights gathering on the far bank, overcast light, seen from a high distance, no text, no letters, no logos.",
    # 썸네일 배경: 2026-11-28 사용자 지시 — 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright late afternoon sunlight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Manzikert 1071. Seen from a high aerial angle: a Byzantine emperor in a purple cloak on a white horse with red banners surrounded in the middle of a golden steppe plain by a huge crescent of Seljuk Turkic horse archers with blue banners closing in from both sides, arrows in the air, low hills and a fortress in the distance. No text, no letters, no logos, no watermark, no frame, no borders.",
    "thumb_bg2": "Epic historical war illustration, bright daylight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a captured Byzantine emperor in a torn purple cloak and golden armor kneeling before a Seljuk sultan in a white robe seated on a horse, Seljuk horsemen with blue banners all around, golden steppe plain. No text, no letters, no logos, no watermark, no frame, no borders.",
    "thumb_bg3": "Epic historical war illustration, bright late afternoon light, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a long Byzantine army with red banners turning back toward its camp while Seljuk horse archers with blue banners pour down from low hills behind them in a wide crescent, the rear guard riding away in the opposite direction. No text, no letters, no logos, no watermark, no frame, no borders.",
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
         {"id": "tension", "from": sid(chap[2]), "to": sid(chap[3] - 1), "volume": 0.17},
         {"id": "tension", "from": sid(chap[3]), "to": sid(chap[4] - 1), "volume": 0.17},
         {"id": "march", "from": sid(chap[4]), "to": sid(chap[5] - 1), "volume": 0.17},
         {"id": "somber", "from": sid(chap[5]), "to": ids[-1], "volume": 0.16}]
(HERE / "photo_pins.json").write_text(json.dumps(PINS, ensure_ascii=False, indent=1), encoding="utf-8")
chars = sum(len(say(l)) for s in S for l in s["lines"])
# target_sec: 승현 eleven_v3 실측(EP05~09) 초당 약 6.5자 → 미리보기 실측으로 갱신
board = {"title": "황제를 사로잡았다: 만지케르트 전투", "subtitle": "하루 종일 물러나던 군대가 황제를 사로잡은 이유 · 1071년",
         "lang": "ko", "sub_max": 28, "voice": "0mlAtfsvMzFpppUuNWkV", "tts_model": "eleven_v3", "tempo": 1.0, "max_pause": 0.65,
         "look": "archive", "sub_style": "dark", "map_tone": "day", "card_max": 0.25,
         "tts_mode": "act", "style": 2, "sfx_policy": "doc", "bgm_rel_db": -24, "sync_limit": 0.5,
         "target_sec": round(chars / 6.5), "midrolls": MID, "land": LAND, "places": P, "views": V, "music": music, "ai_images": AI, "scenes": S}
(HERE / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
types = collections.Counter(s["visual"]["type"] for s in S)
CARD = {"text", "black", "document", "compare", "bars", "checklist", "reasons", "punch", "quotes"}
print("scenes", len(S), "chars", chars, "target", board["target_sec"], "mid", MID, "chap", [sid(i) for i in chap],
      "ai", len(AI), "pins", len(PINS), dict(types))
print("map %.0f%% · card %.0f%%" % (100 * types["map"] / len(S), 100 * sum(types[k] for k in CARD) / len(S)))

