# EP09 (한국어 《격전의 세계사》) 살수대첩 (612) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식(look archive · sub_style dark · map_tone day · date/clock/legend · clip · 지도 60%↑ · 글자 카드 25%↓)
#       + DocuKit(research.md · src · globe · punch · counters · stamp · ring) + 승현 eleven_v3 · tempo 1.0 · max_pause 0.65 + 롱폼·후킹·말투 표준
# 막 번호: Act 1 = 콜드 오프닝(0~60초), Act 2~7 = 본편 → 장면 "act" 1~7 = act1.mp3~act7.mp3
# 전장: 살수(오늘날 청천강으로 보는 것이 통설) — 근접 지도의 강 모양·진영·대열 위치는 모식(추정), 안주 부근 나루로 가정
# EP08 교훈 반영: 근접(field) 지도는 span을 넓히고 phalanx를 짧게(span의 약 4분의 1) · 근접 지도 장면마다 scale 다시 지정 · 콜드 오프닝 60초 안 · 지도 60% 이상
# 재연 그림은 실사풍 시네마틱 재연(지도사 표준 4-5항) — 얼굴이 알아보이지 않게, 글자 없음, 피 표현 없음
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
SUBS = [
    ("칠월 이십사일", "7월 24일"), ("육백십이년", "612년"), ("오백팔십구년", "589년"), ("오백구십팔년", "598년"), ("육백사년", "604년"), ("육백칠년", "607년"),
    ("육백십사년", "614년"), ("육백십팔년", "618년"), ("칠월", "7월"), ("삼월", "3월"), ("정월", "1월"),
    ("백십삼만 삼천팔백 명", "113만 3,800명"), ("백십삼만", "113만"), ("삼백만", "300만"), ("삼십만 오천 명", "30만 5천 명"), ("삼십만 오천이", "30만 5천이"),
    ("삼십만 대군", "30만 대군"), ("삼십만 군대", "30만 군대"), ("삼십만이면", "30만이면"), ("이천칠백 명", "2,700명"), ("육십만", "60만"), ("백만", "100만"),
    ("백 명 가운데 한 명도", "100명 가운데 1명도"), ("일곱 번", "7번"), ("두 번이나", "2번이나"), ("백 일치", "100일치"), ("백 일을", "100일을"),
    ("세 섬", "3섬"), ("구백육십 리", "960리"), ("사백오십 리", "450리"), ("삼십 리", "30리"), ("사십 일", "40일"), ("열두 개 군", "12개 군"),
    ("아홉 개 군", "9개 군"), ("아홉 군", "9군"), ("삼백 년", "300년"), ("천사백 년", "1,400년"), ("삼십여 년", "30여 년"), ("삼십 년", "30년"),
    ("이십여 년", "20여 년"), ("다섯 달", "5달"), ("한 군씩", "1군씩"), ("배다리 세 줄", "배다리 3줄"),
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
    """정면 전열 대열 (Hook.tsx PhalanxTroops) — profile: 열마다 대열 깊이 · gr = 앞쪽(파랑 = 고구려군) · pe = 상대(빨강 = 수나라군)"""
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


# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-02)
PH = {
    "yangdi": ("File:Sui Yangdi Tang.jpg", "수 양제 · 『역대제왕도권』 (당나라 염립본 그림으로 전함)", ("수 양제", "당나라 그림")),
    "wendi": ("File:Sui Wendi Tang.jpg", "수 문제 · 『역대제왕도권』 (당나라 염립본 그림으로 전함)", ("수 문제", "당나라 그림")),
    "armor": ("File:Goguryeo armor.jpg", "고구려 고분 벽화 속 갑옷 입은 무사와 말", ("고구려 벽화", "중무장 기병")),
    "ulmil": ("File:Ulmil Pavilion.jpg", "평양 모란봉 을밀대 · 고구려 평양성 북쪽 장대 자리 (오늘날 건물은 다시 지은 것)", ("을밀대", "오늘날 평양")),
    "anju": ("File:Anjucity.jpg", "오늘날 안주 · 청천강이 흐르는 도시", ("안주", "오늘날")),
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
P = {
    # --- 동아시아 ---
    "daxing": [108.94, 34.27, "대흥성 · 수나라 서울"], "luoyang": [112.45, 34.62, "낙양"], "jiangdu": [119.42, 32.39, "강도 · 오늘날 양저우"],
    "zhuo": [116.0, 39.6, "탁군 · 오늘날 베이징 근처"], "turk": [110.8, 40.7, "돌궐 칸의 천막 · 607"], "liaoxi": [120.6, 41.3, "요서"],
    "laizhou": [119.95, 37.2, "동래 · 수군 출발"], "gog_c": [126.8, 41.6, "고구려"], "sui_c": [113.0, 35.5, "수나라"],
    # --- 요동 ---
    "liao_x": [122.4, 41.5, "요하"], "liaodong": [123.17, 41.27, "요동성 · 오늘날 랴오양"], "wuli": [121.85, 41.8, "무려라"],
    "huaiyuan": [122.05, 41.2, "노하진 · 회원진 (추정)"], "yalu_w": [124.2, 40.22, "압록강 서쪽 · 수 진영"], "yalu_x": [124.45, 40.1, "압록강"],
    # --- 한반도 서북 ---
    "salsu": [125.66, 39.625, "살수 · 오늘날 청천강"], "pyongyang": [125.75, 39.02, "평양성"], "camp30": [125.79, 39.15, "평양성 30리 밖 · 수 진영"],
    "taedong_m": [125.05, 38.7, "대동강 어귀"], "temple": [125.7, 39.0, "바깥 성 · 빈 절"],
    # --- 살수 나루 (모식) ---
    "ford": [125.655, 39.631, "살수 나루 (추정)"], "rear": [125.655, 39.619, "후군 · 신세웅"], "front": [125.656, 39.645, "먼저 건넌 앞쪽 대열"],
    "gog_f": [125.655, 39.605, "고구려군"], "nbank": [125.656, 39.656, "북쪽 · 압록강 방향"],
}
V = {
    "east": {"center": [117.0, 37.0], "span": 24.0}, "liaodong": {"center": [123.6, 40.55], "span": 7.2},
    "sea": {"center": [122.7, 38.4], "span": 7.4}, "nw": {"center": [125.0, 39.63], "span": 3.6},
    "pyong": {"center": [125.76, 39.08], "span": 0.62}, "field": {"center": [125.656, 39.627], "span": 0.2},
}
LAND = {"home": ["408", "410", "156"], "foreign": ["392", "496"]}

# --- 강 (개략) ---
LIAO = [[123.6, 43.2], [123.2, 42.6], [122.8, 42.1], [122.5, 41.6], [122.35, 41.2], [122.3, 40.9], [122.2, 40.68]]
YALU = [[126.9, 41.75], [126.3, 41.4], [125.7, 40.95], [125.3, 40.65], [124.9, 40.45], [124.6, 40.25], [124.4, 40.1], [124.25, 39.95], [124.15, 39.82]]
CHONG = [[126.7, 40.4], [126.3, 40.05], [126.05, 39.85], [125.85, 39.7], [125.72, 39.64], [125.66, 39.625], [125.58, 39.61], [125.43, 39.58]]
TAEDONG = [[126.6, 39.75], [126.25, 39.45], [125.95, 39.2], [125.82, 39.07], [125.75, 39.0], [125.6, 38.93], [125.45, 38.85], [125.2, 38.73], [125.0, 38.7]]
FRIVER = [[125.55, 39.6], [125.573, 39.611], [125.59, 39.619], [125.61, 39.626], [125.628, 39.626], [125.659, 39.631], [125.684, 39.637], [125.709, 39.645], [125.737, 39.655], [125.761, 39.663]]  # OSM 청천강 본류에 맞춤
CANAL = [[119.42, 32.39], [118.3, 33.6], [117.2, 34.8], [116.6, 36.6], [116.3, 38.3], [116.0, 39.6]]
RIVER = lambda path, at=0, on=None, color="#5aa0d8": dict({"k": "line", "path": path, "color": color, "glow": bool(on)}, **({"on": on} if on else {"at": at}))
RIVS = lambda: [RIVER(LIAO), RIVER(YALU), RIVER(CHONG), RIVER(TAEDONG)]
# --- 진군·행렬 (개략) ---
MARCH = [[116.0, 39.6], [117.5, 39.95], [119.0, 40.2], [120.5, 41.0], [121.6, 41.4], [122.3, 41.5]]
TO_LD = [[122.3, 41.5], [122.75, 41.42], [123.1, 41.3]]
TO_YALU = [[122.05, 41.2], [122.8, 41.0], [123.5, 40.7], [124.0, 40.4], [124.2, 40.22]]
SOUTH = [[124.45, 40.1], [124.8, 39.95], [125.2, 39.82], [125.5, 39.7], [125.66, 39.625], [125.72, 39.4], [125.79, 39.16]]
NORTH_BACK = [[125.79, 39.16], [125.72, 39.4], [125.66, 39.625], [125.4, 39.78], [125.0, 39.92], [124.45, 40.1]]
FLEE = [[125.66, 39.63], [125.3, 39.8], [124.8, 39.97], [124.45, 40.1], [124.0, 40.45], [123.5, 40.85], [123.17, 41.27]]
NAVY = [[119.95, 37.2], [121.5, 37.75], [123.4, 38.3], [124.6, 38.6], [125.05, 38.7], [125.45, 38.85], [125.68, 38.98]]
NAVY_BACK = [[125.6, 38.93], [125.1, 38.72], [124.0, 38.45]]
GOG598 = [[124.0, 41.8], [122.6, 41.5], [121.3, 41.3]]
SUI598 = [[116.0, 39.6], [118.5, 40.0], [120.4, 40.9]]
SUI598N = [[119.95, 37.2], [121.2, 37.9], [122.3, 38.4]]
TO_TURK = [[108.94, 34.27], [109.8, 37.0], [110.8, 40.7]]
UNIFY = [[108.94, 34.27], [112.5, 32.5], [116.0, 31.0], [118.8, 32.05]]
# --- 평양 일대 (모식) ---
PY_Z = [[125.72, 38.995], [125.775, 38.995], [125.79, 39.04], [125.75, 39.055], [125.715, 39.03], [125.72, 38.995]]
CAMP_Z = [[125.765, 39.14], [125.815, 39.14], [125.82, 39.165], [125.77, 39.17], [125.765, 39.14]]
TEMPLE_IN = [[125.6, 38.93], [125.68, 38.975], [125.71, 38.995]]
SQUARE_BACK = [[125.79, 39.16], [125.77, 39.28], [125.74, 39.42]]
# --- 일곱 번의 싸움 (모식 · 압록강 → 살수 → 평양) ---
SEVEN = [[124.75, 39.98], [125.05, 39.86], [125.35, 39.75], [125.6, 39.66], [125.7, 39.5], [125.74, 39.35], [125.77, 39.24]]

LOCK = lambda p, at=0.3, text=None, on=None: dict({"k": "lock", "p": p, "text": text if text is not None else P[p][2]}, **({"on": on} if on else {"at": at}))
badge = lambda p, t, c="#111", at=0.3, dy=-70, on=None: dict({"k": "badge", "p": p, "text": t, "color": c, "dy": dy}, **({"on": on} if on else {"at": at}))
red_a = lambda path, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": "red", "width": w}, **({"on": on} if on else {"at": at}))
blue_a = lambda path, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": "blue", "width": w}, **({"on": on} if on else {"at": at}))
dash_r = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "red", "dash": True}, **({"on": on} if on else {"at": at}))
dash_b = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "blue", "dash": True}, **({"on": on} if on else {"at": at}))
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

SUI_C = "#c9242c"
GOG_C = "#1f5fbf"

# --- 살수 나루 대열 (모식 · 강은 동서로 흐름, 수나라는 남쪽 기슭에서 북쪽으로 건넘) ---
# phalanx face: 경로가 서→동이면 face 1 = 남쪽(화면 아래) · face -1 = 북쪽(화면 위)
SUI_S = [[125.638, 39.62], [125.672, 39.623]]   # 남쪽 기슭 · 아직 건너지 않은 쪽(후군)
SUI_N = [[125.64, 39.643], [125.674, 39.648]]   # 북쪽 기슭 · 먼저 건넌 앞쪽
GOG_L = [[125.64, 39.606], [125.67, 39.607]]   # 뒤쫓는 고구려군


def SUI(path=SUI_S, face=-1, run=0, on=None, at=0, depth=None, **kw):
    d = {"k": "phalanx", "path": path, "depth": depth or [5, 7, 8, 8, 7, 5], "face": face, "px": 4, "color": "red", "at": at}
    if run:
        d.update(run=run, **({"runOn": on} if on else {"runAt": at + 0.2}))
    d.update(kw)
    return d


def GOG(run=0, on=None, at=0, **kw):
    d = {"k": "phalanx", "path": GOG_L, "depth": [3, 4, 4, 4, 3], "face": -1, "px": 4, "color": "blue", "at": at}
    if run:
        d.update(run=run, **({"runOn": on} if on else {"runAt": at + 0.2}))
    d.update(kw)
    return d


FBASE = lambda: [RIVER(FRIVER)]
FIELD = lambda items, tilt=20, **kw: m("field", "field", FBASE() + items, tilt=tilt, **kw)
NW = lambda items, tilt=8, **kw: m("nw", "nw", RIVS() + items, tilt=tilt, **kw)
LD = lambda items, tilt=8, **kw: m("liaodong", "liaodong", RIVS() + items, tilt=tilt, **kw)
EAST = lambda items, tilt=10, **kw: m("east", "east", RIVS() + items, tilt=tilt, **kw)
SEA = lambda items, tilt=10, **kw: m("sea", "sea", RIVS() + items, tilt=tilt, **kw)
PY = lambda items, tilt=12, **kw: m("pyong", "pyong", [RIVER(TAEDONG), zone(PY_Z, None, 0, color="#8a7a5a")] + items, tilt=tilt, **kw)
LEG = [{"icon": "enemy", "text": "수나라군", "color": SUI_C}, {"icon": "ally", "text": "고구려군", "color": GOG_C}]
LEG_R = LEG + [{"icon": "line", "text": "강", "color": "#5aa0d8"}]
FSCALE = "2 km"
QUESTION = "일곱 번을 모두 이긴\n30만 대군이 왜\n2,700명만 돌아갔을까"
# 영역 (개략)
SUIZ = [[98.0, 30.0], [102.0, 25.0], [110.0, 21.0], [116.0, 22.5], [121.0, 28.0], [122.0, 31.0], [120.5, 34.5], [119.5, 37.0], [118.0, 38.5], [119.8, 40.0],
        [121.8, 41.0], [122.2, 42.5], [118.5, 42.5], [112.0, 41.5], [105.0, 40.5], [100.0, 38.0], [98.0, 30.0]]
GOGZ = [[122.3, 40.7], [122.6, 42.5], [124.5, 44.5], [127.5, 45.0], [130.5, 43.5], [129.8, 41.5], [129.0, 40.0], [128.0, 38.6], [127.0, 37.3], [126.2, 37.6],
        [125.0, 38.0], [124.6, 39.6], [123.5, 40.0], [122.3, 40.7]]
TURKZ = [[100.0, 41.0], [112.0, 41.6], [118.0, 43.0], [116.0, 47.0], [104.0, 47.0], [100.0, 41.0]]
NORTHZ = [[100.0, 33.5], [110.0, 33.0], [119.0, 33.5], [121.0, 37.0], [119.0, 41.0], [110.0, 41.0], [100.0, 38.0], [100.0, 33.5]]
SOUTHZ = [[100.0, 33.0], [110.0, 32.5], [119.0, 33.0], [121.5, 30.0], [118.0, 24.0], [108.0, 22.0], [100.0, 26.0], [100.0, 33.0]]
BASE_E = lambda: [zone(SUIZ, None, 0, color=SUI_C), zone(GOGZ, None, 0, color=GOG_C)]

# ===== 제1막 · 콜드 오프닝 (0~10초 사건 직격 → 모순 3단 → X 반전 → 중앙 질문 카드 → 타이틀) =====
sc(2, m("east", "field", FBASE() + [SUI(at=0.45), LOCK("ford", 2.2, "살수")], flight=["east", "liaodong", "nw", "field"], flightDur=5.0, hud=True, tilt=20),
   date="612. 7", legend=LEG_R, scale=FSCALE,
   hook={"hud": [HUD("612년 7월", "한반도 북쪽의 강 · 살수", "오늘날 청천강으로 보는 것이 통설", on="살수입니다")]}, sfx=SW(0) + PING(2.0), src=[1, 2])
sc(1, ai("sui_river_retreat"), label=DRAMA, src=[2])
sc(1, NW([dash_r(NORTH_BACK, 0.2), LOCK("salsu", 0.1, "살수")]), legend=LEG_R, scale="30 km",
   hook={"hud": [HUD("패배 0", "이번 싸움에서", "수나라군은 진 적이 없었다", color="#FF3B30", on="진 적이")]}, src=[3])
sc(1, punch("7전 7승", "하루 동안 수나라 쪽 기록"), src=[3])
sc(1, ai("envoy_surrender"), label=DRAMA, src=[3])
sc(1, ranks([3] * 4, [10] * 16, title="고구려군 대 수나라 별동대", labels=[{"text": "30만 5천", "x": 0.5, "y": 0.45, "color": "red", "on": "삼십만"}]),
   hook={"hud": [HUD("30만 5천", "수나라 별동대 9군", "우중문 · 우문술", color="#FF3B30", on="삼십만")]}, src=[2, 3])
sc(1, LD([dash_r(FLEE, 0.1), LOCK("liaodong", on="요동까지", text="요동성")]), legend=LEG_R, scale="100 km",
   hook={"hud": [HUD("2,700", "살아 돌아간 사람", "『삼국사기』 · 『수서』", color="#FF3B30", on="이천칠백")]}, src=[2, 3])
sc(1, punch("100명 중 1명도 못 돌아왔다"), src=[2])
sc(2, black("강을 막았다가 둑을 터뜨렸다?", "기록에는 없다"), hook={"neg": {"text": "둑을 터뜨렸다", "on": "둑을", "xOn": "없습니다"}})
sc(1, FIELD([SUI(), GOG()]), legend=LEG_R, scale=FSCALE, hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "일곱 번 이기고 사라졌다", "sub": "살수대첩 · 612년", "at": 0, "q": pin("anju")}, flash=True)
next_act()

# ===== 제2막 · 백만 대군의 행렬 =====
sc(2, EAST([zone(NORTHZ, None, 0.1, color="#8a6a5a"), zone(SOUTHZ, None, 0.1, color="#6a7a8a"), red_a(UNIFY, on="하나로", w=1.2), zone(SUIZ, "수나라 · 통일", on="통일이었죠", color=SUI_C)]),
   chapter={"num": "제2막", "title": "백만 대군의 행렬"}, date="589", legend=LEG, scale="500 km", sfx=SW(0), src=[9])
sc(2, EAST([zone(SUIZ, None, 0, color=SUI_C), zone(GOGZ, "고구려", on="고구려만은", color=GOG_C), badge("gog_c", "따르지 않다", GOG_C, on="따르지", dy=-70)]), src=[6])
sc(1, LD([zone(GOGZ, None, 0, color=GOG_C), blue_a(GOG598, on="요서를", w=1.2), LOCK("liaoxi", on="요서를")]), date="598", legend=LEG, scale="100 km", src=[7])
sc(1, ph("wendi", pos="50% 25%", marks=[mk("수 문제", 0.5, 0.1, "문제는")]), label=plabel("wendi"), src=[7])
sc(1, LD([zone(GOGZ, None, 0, color=GOG_C), red_a(SUI598, at=0.1), dash_r(SUI598N, on="바다에서"), badge("liaoxi", "장마", "#111", on="장마에", dy=-60)],
        counters=[cnt(300000, "명", "수 문제의 군대", at=0.1)]), src=[7])
sc(1, ai("wendi_storm", lower={"date": "598년", "title": "풍랑에 흩어진 수나라 수군", "sub": "1차 침공 실패"}), label=DRAMA, src=[7])
sc(1, LD([zone(GOGZ, None, 0, color=GOG_C), dash_r(SUI598[::-1], 0.1), badge("liaoxi", "길에서 무너지다", SUI_C, on="길에서", dy=-70)]), src=[7])
sc(1, EAST([zone(SUIZ, None, 0, color=SUI_C), LOCK("daxing", on="상처로", text="대흥성 · 깊은 상처")]))
sc(2, ph("yangdi", pos="50% 22%", marks=[mk("수 양제", 0.5, 0.1, "양제죠")]), label=plabel("yangdi"), date="604", src=[15])
sc(2, EAST([zone(SUIZ, None, 0, color=SUI_C), line(CANAL, on="대운하를", color="#7fc4ff"), LOCK("zhuo", on="탁군까지")]), src=[10, 15])
sc(1, ai("grand_canal", lower={"date": "7세기 초", "title": "대운하", "sub": "남쪽에서 탁군까지 이어진 물길"}), label=DRAMA, src=[10])
sc(1, EAST([zone(SUIZ, None, 0, color=SUI_C), zone(GOGZ, None, 0, color=GOG_C), badge("daxing", "아버지의 실패만이 아니다", "#111", on="실패만이", dy=-70)]))
sc(1, EAST([zone(SUIZ, None, 0, color=SUI_C), zone(TURKZ, "돌궐", on="돌궐", color="#a06a2f"), dash_r(TO_TURK, on="찾아갔을"), LOCK("turk", on="마주쳤다고")]), date="607", src=[5])
sc(1, ai("turk_tent", lower={"date": "607년", "title": "돌궐 칸의 천막", "sub": "고구려 사신과 마주치다"}), label=DRAMA)
sc(3, EAST([zone(SUIZ, None, 0, color=SUI_C), zone(TURKZ, None, 0, color="#a06a2f"), zone(GOGZ, None, 0, color=GOG_C), LOCK("zhuo", 0.2, "탁군 · 물길 끝"),
            dash_r([[116.0, 39.6], [120.0, 40.5], [123.5, 41.2]], on="바라봅니다")]))
sc(1, doc("양제의 조서", ["고구려는 하찮은 무리", "예를 지키지 않는다", "군대를 보내 죄를 묻겠다"], "출정", "『삼국사기』 · 612년 정월 조서 요지"), date="612. 1", src=[3])
sc(1, EAST([zone(SUIZ, None, 0, color=SUI_C), badge("zhuo", "하찮은 무리", SUI_C, on="하찮은", dy=-70)]), src=[3])
sc(2, EAST([zone(SUIZ, None, 0, color=SUI_C), unit("zhuo", "탁군 집결", "red", 0.1, pulse=True)],
            counters=[cnt(1133800, "명", "싸우는 군사 (기록)", on="백십삼만"), cnt(2267600, "명", "군량을 나르는 사람 (두 배)", on="두 배였다고")]), src=[3, 8, 9])
sc(2, text("300만 명이 넘는 행렬", "yellow", "오늘날 부산 시민 전체가 길을 나선 셈"), src=[8])
sc(2, ranks([10] * 12, [10] * 12, title="왼쪽 12군 · 오른쪽 12군", labels=[{"text": "24군", "x": 0.5, "y": 0.42, "color": "red", "on": "오른쪽"}]), src=[3])
sc(1, EAST([zone(SUIZ, None, 0, color=SUI_C), red_a(MARCH, on="사십", w=1.3)], counters=[cnt(40, "일", "출발에 걸린 날", on="사십")]), src=[3, 4])
sc(2, EAST([zone(SUIZ, None, 0, color=SUI_C), line(MARCH, on="구백육십", color="#ff5a4a"), badge("liao_x", "깃발 960리", SUI_C, on="구백육십", dy=-70)]), src=[3])
sc(1, LD([zone(GOGZ, None, 0, color=GOG_C), red_a(MARCH[2:], on="요하에", w=1.3), RIVER(LIAO, on="요하에", color="#7fc4ff"), LOCK("liao_x", on="요하에")]), date="612. 3", legend=LEG_R, scale="100 km", src=[3, 9])
sc(1, LD([zone(GOGZ, "고구려", 0, color=GOG_C), zone(SUIZ, "수나라", 0, color=SUI_C), RIVER(LIAO, color="#7fc4ff", on="가르는"), badge("liao_x", "경계의 강", "#111", on="가르는", dy=-70)]), src=[3])
sc(2, ai("pontoon_short", lower={"date": "612년 3월", "title": "요하의 배다리", "sub": "건너편 기슭에 닿지 않았다"}), label=DRAMA, src=[3])
sc(2, LD([RIVER(LIAO, color="#7fc4ff"), unit("liao_x", "고구려 궁수", "blue", 0.1), clash("liao_x", on="놓치지")]), sfx=FAR(0.3), src=[3])
sc(1, black("맥철장 전사", "요하 기슭에서"), src=[3])
sc(2, LD([RIVER(LIAO, color="#7fc4ff"), red_a(TO_LD, on="겨우", w=1.3), badge("liao_x", "다리를 다시 잇다", SUI_C, on="이어", dy=-70)]), src=[3])
sc(3, LD([zone(GOGZ, None, 0, color=GOG_C), unit("liao_x", "수나라 대군", "red", 0.1, pulse=True), LOCK("liaodong", on="성 몇", text="요동성")]))
next_act()

# ===== 제3막 · 백 일치 식량 =====
MID = []
sc(2, LD([zone(GOGZ, None, 0, color=GOG_C), red_a(TO_LD, 0.1, 1.3), LOCK("liaodong", on="랴오양에")]), pauseBefore=0.5,
   chapter={"num": "제3막", "title": "백 일치 식량"}, date="612. 4", legend=LEG_R, scale="100 km", sfx=SW(0), src=[3, 10])
sc(2, LD([LOCK("liaodong", 0, "요동성"), ring("liaodong", 25, "서쪽의 기둥", "#ffd400", on="기둥")]), src=[5])
sc(1, ai("liaodong_siege", lower={"date": "612년 4월", "title": "요동성 포위", "sub": "겹겹이 에워싼 수나라 대군"}), label=DRAMA, src=[3])
sc(1, LD([unit("liaodong", "요동성", "blue", 0), mark("liao_x", "red", text="양제", on="명령을")]))
sc(3, doc("양제의 명령", ["항복하겠다고 하면 받아 주어라", "군사를 함부로 움직이지 마라", "먼저 황제에게 알려라"], "명령", "『삼국사기』 · 『수서』 요지"), src=[3])
sc(1, LD([unit("liaodong", "요동성", "blue", 0), ring("liaodong", 18, None, "#ffd400", on="성 앞에서")]))
sc(1, LD([unit("liaodong", "요동성", "blue", 0), badge("liaodong", "항복하겠다", GOG_C, on="항복하겠다는", dy=-70)]), src=[3])
sc(1, LD([unit("liaodong", "요동성", "blue", 0), dash_r([[123.1, 41.3], [122.4, 41.55]], on="사람을"), badge("liaodong", "공격 멈춤", SUI_C, on="공격을", dy=-70)]), src=[3])
sc(2, LD([unit("liaodong", "요동성", "blue", 0), mark("liao_x", "red", text="황제의 허락을 기다리다", on="기다린")]), src=[3])
sc(1, ai("wall_repair", lower={"date": "612년 여름", "title": "무너진 성벽을 다시 쌓다", "sub": "허락을 기다리는 사이"}), label=DRAMA, src=[3])
sc(2, LD([unit("liaodong", "요동성", "blue", 0, pulse=True), badge("liaodong", "되풀이", "#111", on="되풀이", dy=-70)]), src=[3, 5])
sc(1, text("씨름판의 잠깐만", "yellow", "넘어가기 직전마다 손을 들다"))
sc(1, LD([zone(GOGZ, None, 0, color=GOG_C), unit("liaodong", "요동성", "blue", 0)], counters=[cnt(5, "달", "출발한 뒤 흐른 시간", on="다섯", fmt="0")]), date="612. 6", src=[10])
sc(1, ph("yangdi", pos="50% 22%", marks=[mk("조급해진 황제", 0.5, 0.1, "조급해진")]), label=plabel("yangdi"))
sc(2, LD([zone(GOGZ, None, 0, color=GOG_C), unit("liaodong", "요동성", "blue", 0), dash_r(TO_YALU + SOUTH, on="평양을")]))
sc(1, LD([LOCK("huaiyuan", on="아홉", text="9군 · 우중문 · 우문술")]), src=[2])
sc(3, ai("generals_tent", lower={"date": "612년 6월", "title": "우문술과 우중문", "sub": "황제가 가장 믿는 두 장수"}), label=DRAMA, src=[14])
sc(1, ranks([10] * 14, title="별동대 9군", labels=[{"text": "30만 5천", "x": 0.5, "y": 0.42, "color": "red", "on": "삼십만"}]), src=[2, 3])
sc(2, LD([zone(GOGZ, None, 0, color=GOG_C), red_a(TO_YALU, on="압록강으로", w=1.3), unit("liaodong", "남겨 둔 고구려 성", "blue", 0.1, pulse=True)]), src=[2])
sc(1, LD([LOCK("huaiyuan", on="노하진과")]), src=[2])
sc(2, LD([unit("huaiyuan", "9군 출발", "red", 0)], counters=[cnt(100, "일치", "사람과 말의 식량", on="백 일치"), cnt(3, "섬 넘게", "한 사람이 짊어진 무게", on="세 섬", fmt="0")]), src=[2, 3])
sc(1, ai("heavy_pack", lower={"date": "612년 6월", "title": "등짐", "sub": "식량 · 무기 · 옷 · 천막"}), label=DRAMA, src=[2])
sc(2, doc("행군 명령", ["식량을 버리는 자는 목을 벤다"], "참형", "『삼국사기』 요지"), src=[3])
sc(2, black("병사들은 어떻게 했을까", "이걸 다 지고는 못 간다"))
sc(1, ai("bury_grain", lower={"date": "612년 여름", "title": "천막 아래 구덩이", "sub": "몰래 묻은 곡식"}), label=DRAMA, src=[3])
sc(2, LD([red_a(TO_YALU, 0, 1.2), badge("yalu_w", "식량이 떨어지다", SUI_C, on="떨어지기", dy=-70)]), src=[2, 3])
sc(1, LD([red_a(TO_YALU, 0, 1.2)], counters=[cnt(100, "일치", "가지고 떠난 식량", at=0.05, frm=100), cnt(50, "일도 못 가", "바닥이 보인 때", on="절반도", fmt="0")]), src=[2])
sc(2, ai("hungry_faces", lower={"date": "612년 여름", "title": "굶주린 얼굴", "sub": "숨길 수 없는 것"}), label=DRAMA)
sc(1, SEA([zone(GOGZ, None, 0, color=GOG_C), red_a(NAVY, on="대동강으로", w=1.3), LOCK("taedong_m", on="대동강으로")]), date="612. 6", legend=LEG_R, scale="100 km", src=[3])
sc(1, SEA([red_a(NAVY, 0, 1.3), dash_r([[125.6, 38.95], [125.4, 39.4], [124.6, 39.95]], on="식량을"), badge("taedong_m", "유일한 보급 길", SUI_C, on="식량을", dy=60)]))
sc(3, PY([red_a(TEMPLE_IN, on="평양성을", w=1.2), LOCK("pyongyang", on="평양성을")]), legend=LEG_R, scale="5 km", src=[3])
sc(1, PY([red_a(TEMPLE_IN, 0, 1.2), badge("temple", "재물 챙기느라 흩어진 대열", SUI_C, on="재물을", dy=60)]), src=[3])
sc(1, ai("temple_ambush", lower={"date": "612년", "title": "빈 절의 복병", "sub": "평양 바깥 성"}), label=DRAMA, sfx=FAR(0.3), src=[3])
sc(1, PY([clash("temple", 0, 0.9), dash_r(NAVY_BACK, on="빠져나갔죠")]), src=[3])
sc(1, SEA([dash_r(NAVY_BACK, 0), mark("taedong_m", "red", text="보급 끊김", on="기대하기")]), legend=LEG_R, scale="100 km")
sc(1, LD([unit("yalu_w", "별동대 집결", "red", 0.1, pulse=True), LOCK("yalu_w", on="압록강 서쪽에")]), legend=LEG_R, scale="100 km", src=[3])
next_act()

# ===== 제4막 · 적진에 들어간 장수 =====
MID.append(nid())
sc(2, NW([unit("yalu_w", "수나라 진영", "red", 0), dash_b([[124.6, 40.0], [124.25, 40.2]], on="찾아옵니다")]), pauseBefore=0.5,
   chapter={"num": "제4막", "title": "적진에 들어간 장수"}, date="612. 6", legend=LEG_R, scale="30 km", sfx=SW(0), src=[3])
sc(1, NW([unit("yalu_w", "수나라 진영", "red", 0), mark("yalu_x", "blue", text="영양왕의 명", on="영양왕이었는데요")]), src=[3])
sc(1, ai("envoy_surrender", kb="out", lower={"date": "612년", "title": "을지문덕", "sub": "항복하러 온 사신"}), label=DRAMA, src=[3, 6])
sc(3, doc("『삼국사기』 을지문덕전", ["침착하고 굳세다", "꾀가 많고 글을 잘 지었다", "집안 내력은 알 수 없다"], "열전", "『삼국사기』 권44 요지"), src=[6])
sc(2, black("총사령관이 왜", "직접 적진으로 들어갔을까"))
sc(2, NW([unit("yalu_w", "수나라 진영", "red", 0), ring("yalu_w", 6, "제 눈으로", "#ffd400", on="제 눈으로")]), src=[3])
sc(2, ai("hungry_faces", kb="out", lower={"date": "612년", "title": "을지문덕이 본 것", "sub": "굶주린 빛"}), label=DRAMA, src=[6])
sc(2, doc("양제의 비밀 명령", ["고구려 왕이나 을지문덕이 오면", "반드시 붙잡아라"], "밀지", "『삼국사기』 · 『수서』 요지"), src=[3, 11])
sc(2, NW([unit("yalu_w", "수나라 진영", "red", 0), mark("yalu_w", "blue", text="을지문덕", on="적장이다")]))
sc(2, NW([unit("yalu_w", "수나라 진영", "red", 0), badge("yalu_w", "위무사 유사룡의 만류", "#111", on="말렸습니다", dy=-70)]), src=[3])
sc(1, NW([dash_b([[124.25, 40.2], [124.6, 40.02]], on="돌려보내죠")]), src=[3])
sc(2, NW([dash_r([[124.25, 40.2], [124.45, 40.12]], on="다시"), badge("yalu_w", "다시 오시오", SUI_C, on="다시", dy=-70)]), src=[3, 11])
sc(2, NW([RIVER(YALU, color="#7fc4ff", on="압록강을"), blue_a([[124.3, 40.15], [124.7, 39.98]], on="압록강을", w=1.2)]), src=[3])
sc(1, NW([unit("yalu_w", "수나라 진영", "red", 0), badge("yalu_w", "돌아갈까 쫓을까", "#111", on="다툼이", dy=-70)]), src=[2])
sc(2, cmp("우문술", "식량이 떨어졌다 돌아가자", "우중문", "날랜 군사로 쫓자", "red", "red"), src=[2])
sc(1, NW([unit("yalu_w", "9군", "red", 0), badge("yalu_w", "지휘권 · 우중문", SUI_C, on="지휘를", dy=-70)]), src=[2])
sc(2, NW([unit("yalu_w", "9군", "red", 0), dash_r(SOUTH[:3], on="진격이"), badge("yalu_w", "진격 · 우중문의 뜻대로", SUI_C, on="진격이", dy=-70)]), src=[2])
sc(1, NW([RIVER(YALU, color="#7fc4ff"), red_a(SOUTH[:3], on="압록강을", w=1.4)], counters=[cnt(305000, "명", "압록강을 건넌 9군", on="삼십만")]), src=[2, 3])
sc(1, ai("yalu_cross", lower={"date": "612년", "title": "압록강을 건너다", "sub": "굶주린 대군"}), label=DRAMA, src=[2])
sc(1, NW([red_a(SOUTH[:3], 0, 1.4), unit("salsu", "을지문덕", "blue", 0.1, pulse=True)]))
sc(2, NW([red_a(SOUTH[:3], 0, 1.4), dash_r(SOUTH[2:], on="계산했던"), badge("salsu", "오래 걷게 하라", GOG_C, on="오래", dy=-70)]))
sc(2, black("어떻게 걷게 했을까", "답은 뜻밖이었다"))
sc(1, punch("싸울 때마다 져 준다"), src=[6])
next_act()

# ===== 제5막 · 일곱 번의 승리 =====
MID.append(nid())
SEVEN_M = lambda n, on=None: [mark(SEVEN[i], "blue", text=f"{i + 1}", **({"on": on} if (on and i == n - 1) else {"at": 0.05 + 0.08 * i})) for i in range(n)]
sc(1, NW([red_a(SOUTH[:2], 0.1, 1.3)] + SEVEN_M(1)), pauseBefore=0.5, chapter={"num": "제5막", "title": "일곱 번의 승리"}, date="612. 7", legend=LEG_R, scale="30 km", sfx=SW(0), src=[3])
sc(1, ai("feigned_retreat", lower={"date": "612년 7월", "title": "등을 돌린 고구려군", "sub": "부딪치자마자 달아나다"}), label=DRAMA, src=[6])
sc(2, NW([red_a(SOUTH[:4], 0, 1.3)] + SEVEN_M(4) + [dash_b([[125.6, 39.66], [125.75, 39.3]], on="평양 쪽이었죠")]), src=[6])
sc(1, NW([red_a(SOUTH, 0, 1.3)] + SEVEN_M(7, "일곱 번 모두")), counters=[cnt(7, "번", "하루에 이긴 싸움", on="일곱 번 모두", fmt="0")], src=[3])
sc(3, ph("armor", pos="50% 45%", marks=[mk("져 주는 고구려군", 0.5, 0.12, "별것")]), label=plabel("armor"))
sc(2, black("이상한 승리", "적은 쓰러지지 않고 물러나기만 했다"), src=[6])
sc(2, NW([red_a(SOUTH, 0, 1.3)] + SEVEN_M(7), counters=[cnt(100, "일치", "식량", at=0.05, frm=100), cnt(0, "일치", "남은 식량", on="식량은", frm=40, fmt="0")]))
sc(1, text("낚시꾼의 줄", "yellow", "풀어 주며 큰 물고기를 지치게 하다"))
sc(1, NW([red_a(SOUTH, 0, 1.3), RIVER(CHONG, color="#7fc4ff", on="살수를"), LOCK("salsu", on="살수를")]), src=[3])
sc(2, PY([LOCK("camp30", on="삼십", text="수 진영 · 평양성 30리 밖"), zone(CAMP_Z, None, on="삼십", color=SUI_C)]), legend=LEG_R, scale="5 km", src=[2, 3])
sc(1, NW([red_a(SOUTH, 0, 1.3)] + SEVEN_M(7) + [badge("camp30", "한 번도 지지 않고", SUI_C, on="한 번도", dy=-70)]), legend=LEG_R, scale="30 km")
sc(1, ph("ulmil", pos="50% 40%", marks=[mk("고구려의 서울 평양", 0.5, 0.1, "서울이")]), label=plabel("ulmil"))
sc(2, ai("pyongyang_wall", lower={"date": "612년 7월", "title": "평양성", "sub": "칠 힘이 없는 대군"}), label=DRAMA)
sc(2, PY([zone(CAMP_Z, None, 0, color=SUI_C), LOCK("pyongyang", on="단단한", text="평양성 · 산과 강을 낀 성"), ring("pyongyang", 4, None, "#ffd400", on="단단한")]))
sc(1, SEA([dash_r(NAVY_BACK, 0), mark("taedong_m", "red", text="이미 진 수군", on="내호아의")]), legend=LEG_R, scale="100 km", src=[3])
sc(1, ai("poem_letter", lower={"date": "612년 7월", "title": "을지문덕의 시", "sub": "우중문에게 보내다"}), label=DRAMA, src=[12])
sc(4, PY([zone(CAMP_Z, None, 0, color=SUI_C), LOCK("camp30", 0, "우중문")],
         clip=CLIP("『삼국사기』 을지문덕전 · 여수장우중문시", "신기한 계책은 하늘의 이치를 꿰뚫었고\n교묘한 셈은 땅의 이치를 다하였도다\n싸워 이긴 공이 이미 높으니\n[[만족함을 알고 그만두기를]] 바라노라", at=0.05, rec=False)),
   legend=LEG_R, scale="5 km", src=[12])
sc(2, punch("칭찬처럼 들리는 조롱", "이쯤에서 돌아가라"))
sc(1, text("이쯤에서 그만 돌아가라", "yellow", "시에 담긴 진짜 뜻"))
sc(2, ph("ulmil", pos="50% 40%", marks=[mk("1,400년을 살아남은 시", 0.5, 0.1, "천사백")]), label=plabel("ulmil"), src=[12])
sc(1, PY([zone(CAMP_Z, None, 0, color=SUI_C), badge("camp30", "우중문의 답장", SUI_C, on="답장을", dy=-70)]), src=[6])
sc(3, PY([zone(CAMP_Z, None, 0, color=SUI_C), dash_b([[125.75, 39.03], [125.79, 39.14]], on="사람을")],
         clip=CLIP("『삼국사기』 · 을지문덕의 두 번째 항복", "군사를 돌려 주시면\n[[우리 왕을 모시고]] 황제가 계신 곳으로 가겠다", on="군사를")), src=[3])
sc(2, ai("hungry_faces", lower={"date": "612년 7월", "title": "우문술이 본 병사들", "sub": "더 싸울 힘이 없다"}), label=DRAMA, src=[3])
sc(3, PY([zone(CAMP_Z, None, 0, color=SUI_C), LOCK("pyongyang", 0, "평양성"), badge("pyongyang", "못 깬다", SUI_C, on="못 깬다", dy=60)]), src=[3])
sc(3, black("항복을 받았으니", "빈손은 아니다"), src=[3])
sc(2, PY([red_a(SQUARE_BACK, on="네모난", w=1.3), clash("camp30", on="사방에서", size=0.8)] + [dash_b([[125.7 + 0.04 * i, 39.2 + 0.03 * (i % 2)], [125.76, 39.24]], on="사방에서") for i in range(3)]),
   date="612. 7", src=[3])
sc(1, ai("square_march", lower={"date": "612년 7월", "title": "네모난 진", "sub": "싸우면서 물러나다"}), label=DRAMA, src=[3])
sc(1, NW([red_a(NORTH_BACK[:3], 0.1, 1.3), LOCK("salsu", on="살수가", text="살수가 기다린다")]), legend=LEG_R, scale="30 km")
next_act()

# ===== 제6막 · 살수 =====
MID.append(nid())
sc(2, FIELD([SUI(), LOCK("ford", on="살수에", text="살수")]), pauseBefore=0.5, chapter={"num": "제6막", "title": "살수"}, date="612. 7. 24", legend=LEG_R, scale=FSCALE, sfx=SW(0), src=[2, 3])
sc(1, FIELD([SUI(), GOG(), badge("gog_f", "바짝 붙은 고구려군", GOG_C, on="바짝", dy=60)]), scale=FSCALE, src=[3])
sc(2, FIELD([SUI(), GOG(), ring("ford", 1.2, "진을 풀어야 건넌다", "#ffd400", on="진을")]), scale=FSCALE)
sc(1, FIELD([SUI(run=60, on="강으로"), GOG()]), scale=FSCALE, src=[3])
sc(2, FIELD([SUI(SUI_N, at=0.1), SUI(at=0), GOG(), badge("front", "앞쪽 · 건너편 기슭", SUI_C, on="맞은편", dy=-60), badge("rear", "뒤쪽 · 아직 이쪽", SUI_C, on="이쪽", dy=60)]), scale=FSCALE)
sc(2, ai("river_crossing", lower={"date": "612년 7월 24일", "title": "강 한가운데", "sub": "칼도 방패도 들 수 없는 병사들"}), label=DRAMA)
sc(1, FIELD([SUI(SUI_N, at=0), SUI(at=0), GOG(), ring("ford", 0.8, "딱 절반", "#ffd400", on="절반이")]), scale=FSCALE, src=[3])
sc(1, FIELD([SUI(SUI_N, at=0), SUI(face=1, at=0), GOG(80, "들이칩니다"), clash("rear", on="들이칩니다")]), scale=FSCALE, sfx=FAR(0.3), src=[3])
sc(2, cmp("비수 · 383년", "반쯤 건너게 하려다 무너진 부견", "살수 · 612년", "반쯤 건넜을 때 친 을지문덕", "red", "blue"))
sc(1, ai("river_rear_attack", lower={"date": "612년 7월 24일", "title": "후군을 들이치다", "sub": "반쯤 건넜을 때"}), label=DRAMA, src=[3])
sc(1, FIELD([SUI(SUI_N, at=0), SUI(face=1, at=0), GOG(80, at=0), mark("rear", "red", text="신세웅 전사", on="신세웅이")]), scale=FSCALE, src=[3])
sc(1, black("우둔위장군 신세웅 전사", "후군이 무너지다"), src=[3])
sc(2, FIELD([SUI(SUI_N, at=0), GOG(80, at=0), badge("front", "도울 길이 없다", SUI_C, on="도울", dy=-60), clash("rear", 0, 0.8)]), scale=FSCALE)
sc(1, ai("river_chaos", lower={"date": "612년 7월 24일", "title": "무너지는 대열", "sub": "강물 위로 밀려오는 사람들"}), label=DRAMA, sfx=WINDS(0.2))
sc(1, FIELD([SUI(SUI_N, run=-80, on="멈춰", at=0), GOG(120, at=0)]), scale=FSCALE, src=[3])
sc(2, FIELD([SUI(SUI_N, run=-120, at=0), GOG(120, at=0)], clip=CLIP("『삼국사기』 영양왕 23년", "여러 군이 함께 무너져\n[[막을 수가 없었다]]", on="여러")), scale=FSCALE, src=[3])
sc(1, ai("flight_north", lower={"date": "612년 7월", "title": "북쪽으로", "sub": "무기와 짐을 버리고"}), label=DRAMA, src=[3])
sc(2, LD([dash_r(FLEE[:4], on="하루"), LOCK("yalu_x", on="압록강에")], counters=[cnt(450, "리", "하루 낮 하룻밤", on="사백오십", fmt="0")]), legend=LEG_R, scale="100 km", src=[3])
sc(1, LD([dash_r(FLEE[:4], 0), mark("yalu_x", "red", text="왕인공 · 뒤를 막다", on="왕인공이")]), src=[3])
sc(1, LD([dash_r(FLEE, 0), LOCK("liaodong", on="숫자가", text="요동성")]), src=[3])
sc(2, LD([dash_r(FLEE, 0.1), LOCK("liaodong", on="요동성으로", text="요동성")],
         counters=[cnt(305000, "명", "요하를 건넌 9군", at=0.05), cnt(2700, "명", "살아 돌아간 사람", on="이천칠백")]), src=[2, 3])
sc(2, text("도시 하나가 돌아오지 못했다", "yellow", "30만 5천 명 가운데 2,700명"), src=[2])
sc(1, LD([dash_r(FLEE, 0), badge("liaodong", "물자와 무기도 거의 모두", SUI_C, on="물자와", dy=-70)]), src=[3])
sc(2, ai("yangdi_angry", lower={"date": "612년 7월", "title": "양제의 분노", "sub": "쇠사슬에 묶인 장수들"}), label=DRAMA, src=[3])
sc(1, LD([dash_r([[123.1, 41.3], [122.3, 41.5], [120.5, 41.0]], on="돌아섭니다")]), src=[3])
sc(1, SEA([dash_r(NAVY_BACK, on="뱃머리를")]), legend=LEG_R, scale="100 km", src=[3])
sc(1, LD([zone(GOGZ, None, 0, color=GOG_C), LOCK("wuli", 0, "무려라 · 유일한 성과"), badge("wuli", "작은 진지 하나", SUI_C, on="진지", dy=-70)]), legend=LEG_R, scale="100 km", src=[3])
sc(2, doc("김부식의 평", ["수나라의 원정은 전에 없던 큰 규모", "작은 나라 고구려가 막아 거의 다 없앴다", "을지문덕 한 사람의 힘"], "논평", "『삼국사기』 을지문덕전 요지"), src=[6])
sc(3, ph("ulmil", pos="50% 40%", marks=[mk("기록이 없는 장군", 0.5, 0.1, "기록이")]), label=plabel("ulmil"))
sc(2, ai("river_memorial", lower={"date": "오늘날", "title": "살수", "sub": "이름 없이 쓰러진 병사들"}), label=DRAMA)
next_act()

# ===== 제7막 · 답 =====
sc(2, FIELD([SUI(SUI_N, at=0), GOG(80, at=0)]), hook={"question": {"text": QUESTION, "on": "왜", "kicker": "■ 답 ■"}}, pauseBefore=0.5,
   chapter={"num": "제7막", "title": "답"}, legend=LEG_R, scale=FSCALE, sfx=SW(0))
sc(3, LD([red_a(TO_YALU, 0, 1.2), badge("yalu_w", "100일치 식량 → 굶주림", SUI_C, on="굶주림을", dy=-70)]), legend=LEG_R, scale="100 km", src=[2, 3])
sc(3, LD([unit("liaodong", "무너지지 않은 성", "blue", 0, pulse=True), red_a(TO_YALU, 0, 1.2), dash_r(NAVY_BACK, on="수군마저")]), src=[3])
sc(2, NW([unit("yalu_w", "수나라 진영", "red", 0), mark("yalu_w", "blue", text="을지문덕", on="제 눈으로")]), legend=LEG_R, scale="30 km", src=[6])
sc(2, NW([red_a(SOUTH, 0, 1.3)] + SEVEN_M(7, "일곱 번의 덫")), src=[3])
sc(2, PY([zone(CAMP_Z, None, 0, color=SUI_C), dash_b([[125.75, 39.03], [125.79, 39.14]], on="핑계를")]), legend=LEG_R, scale="5 km", src=[3])
sc(2, FIELD([SUI(SUI_N, at=0), SUI(face=1, at=0), GOG(80, on="반쯤")]), scale=FSCALE, src=[3])
sc(4, LD([unit("liaodong", "요동성 · 항복 한마디", "blue", 0.1), unit("yalu_w", "압록강 · 다툼", "red", 0.2), mark("liao_x", "red", text="멀리 있는 황제", on="황제가")]), legend=LEG_R, scale="100 km", src=[3])
sc(2, punch("하루의 싸움이 아니었다", "압록강에서 평양까지 이어진 계획"))
sc(4, doc("둑을 터뜨렸다?", ["『삼국사기』 살수 기사에 없음", "『수서』에도 강물 이용 기록 없음", "후대에 덧붙은 이야기로 보는 편이 자연스럽다"], "기록 없음", "research.md [3]"), src=[3])
sc(2, NW([RIVER(CHONG, color="#7fc4ff", on="청천강으로"), LOCK("salsu", on="청천강으로", text="살수 · 통설은 청천강")]), legend=LEG_R, scale="30 km", src=[1, 2])
sc(3, doc("숫자 논쟁", ["113만 3,800 · 수나라 쪽 역사책", "학자 추정: 육군 60만 정도", "크게 졌다는 큰 줄기는 양쪽 기록이 같다"], "과장?", "research.md [9]"), src=[3, 9])
sc(2, EAST([zone(SUIZ, None, 0, color=SUI_C), zone(GOGZ, None, 0, color=GOG_C), badge("gog_c", "고구려 피해 · 기록 없음", GOG_C, on="고구려 쪽이", dy=-70)]), legend=LEG, scale="500 km")
sc(2, EAST([zone(SUIZ, None, 0, color=SUI_C), zone(GOGZ, None, 0, color=GOG_C), red_a(MARCH, on="이듬해", w=1.2)]), date="613", src=[13])
sc(1, EAST([zone(SUIZ, None, 0, color=SUI_C), dash_r(MARCH[::-1], 0.3), badge("daxing", "나라 안의 반란", "#111", on="반란이", dy=-70)]), src=[13])
sc(1, EAST([zone(SUIZ, None, 0, color=SUI_C), dash_r(MARCH, on="세 번째"), badge("liao_x", "3차 원정 · 614", SUI_C, on="세 번째", dy=-70)]), date="614", src=[13])
sc(1, EAST([zone(SUIZ, None, 0, color=SUI_C)] + [clash(p, 0.1 + 0.15 * i, 0.7) for i, p in enumerate(["daxing", "luoyang", "jiangdu", "zhuo"])]), src=[13])
sc(1, ai("yangdi_end", lower={"date": "618년", "title": "강도의 밤", "sub": "양제의 최후"}), label=DRAMA, date="618", src=[14, 15])
sc(2, black("반란을 이끈 사람 우문화급", "살수에서 진 우문술의 맏아들"), src=[14])
sc(1, EAST([zone(SUIZ, "당나라", on="당나라가", color="#a06a2f"), LOCK("jiangdu", on="사라집니다", text="강도 · 618년")]), src=[15])
sc(1, punch("통일 30년 만의 몰락"), src=[9, 15])
sc(2, EAST([zone(GOGZ, "고구려", on="지켜", color=GOG_C), badge("liaodong", "다시 성을 지키다", GOG_C, on="삼십여", dy=-70)]))
sc(1, EAST([zone(SUIZ, None, 0, color=SUI_C), line(MARCH, on="삼켜", color="#ff5a4a"), badge("zhuo", "제국을 삼킨 행렬", SUI_C, on="삼켜", dy=-70)]))
sc(1, ai("heavy_pack", kb="out"), label=DRAMA)
sc(2, globe([125.7, 39.6], [36.0, 32.0], [[125.7, 39.6], [100.0, 40.0], [70.0, 37.0], [50.0, 34.0], [35.9, 32.8]],
            [{"ll": [125.66, 39.62], "text": "살수 · 612"}, {"ll": [35.95, 32.8], "text": "야르무크 · 636", "on": "야르무크"}], on="서쪽입니다", dur=3.6))
sc(1, {"type": "endcard", "title": "살수의 강물 속에 쓰러진 모든 이들을 기억하며", "q": pin("anju")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))

# ===== 재연 그림 — 실사풍 시네마틱 재연 (지도사 표준 4-5항 · Cloudflare FLUX 무료 엔진) =====
# ⚠️ EP05 교훈: "calm uncluttered darker area in the upper right" 문구는 검은 상자를 그리게 하므로 넣지 않음
RE = "Cinematic photorealistic historical reenactment, 612 AD war between the Korean kingdom of Goguryeo and the Chinese Sui dynasty, northern Korea and Liaodong in summer, natural film color, 35mm documentary still, "
SUIS = "Sui dynasty Chinese soldiers in lamellar armor with dark red banners"
GOGS = "Goguryeo Korean soldiers in lamellar armor and iron helmets with dark blue banners"
END = ", people seen from behind or at a distance, faces not identifiable, no blood, no gore, no text, no letters, no captions, no logos, no readable symbols, no chinese characters."
AI = {
    "sui_river_retreat": RE + "a huge exhausted army of " + SUIS + " wading north across a wide shallow river under a hazy summer sky, endless columns on the far bank, seen from a high distance" + END,
    "envoy_surrender": RE + "a lone dignified Korean commander in a dark cloak walking into a vast enemy army camp of tents with red banners, soldiers staring at him, seen from behind" + END,
    "wendi_storm": RE + "ancient Chinese wooden war ships tossed by huge waves in a violent storm at sea, torn red sails, dark sky" + END,
    "grand_canal": RE + "long lines of wooden grain barges on a wide straight canal heading north, towpaths with workers, willow trees, early 7th century China" + END,
    "turk_tent": RE + "a huge round felt tent of a steppe khan on green grassland, an emperor's retinue with red banners arriving, a foreign envoy in different robes standing aside, seen from far away" + END,
    "pontoon_short": RE + "a floating bridge of tied boats across a wide river that stops short of the far bank, " + SUIS + " jumping into the water, archers with blue banners on the far bank, seen from a distance" + END,
    "liaodong_siege": RE + "a massive army of " + SUIS + " surrounding a large stone fortress with square towers on a plain, defenders with blue banners on the walls, dust and siege ladders, seen from a distance" + END,
    "wall_repair": RE + "night, defenders with blue banners hurriedly repairing a breach in a stone fortress wall with stones and timber by torchlight, seen from a distance" + END,
    "generals_tent": RE + "two senior Chinese generals in ornate armor standing over a map table inside a large command tent with red banners, lamps, seen from behind" + END,
    "heavy_pack": RE + "a column of " + SUIS + " marching on a dusty road bent under enormous packs of grain sacks, weapons and tents, exhausted, summer heat, seen from behind" + END,
    "bury_grain": RE + "night inside a military tent, soldiers secretly digging a pit in the ground and burying sacks of grain by the light of one small lamp, seen from behind" + END,
    "hungry_faces": RE + "thin hungry " + SUIS + " sitting by small campfires with empty bowls in a large camp at dusk, slumped shoulders, seen from behind and from a distance" + END,
    "temple_ambush": RE + GOGS + " bursting out of an empty Buddhist temple courtyard to ambush scattered looting soldiers with red banners, seen from a distance" + END,
    "yalu_cross": RE + "endless columns of " + SUIS + " crossing a wide river on rafts and wading, green mountains of Korea ahead, seen from a high distance" + END,
    "feigned_retreat": RE + "a small group of " + GOGS + " on horseback turning away and galloping off over green hills while a huge army with red banners advances behind them, dust, seen from a distance" + END,
    "pyongyang_wall": RE + "a large walled city on green hills beside a wide river, long stone walls and gates, seen from far away from a distant hilltop army camp with red banners" + END,
    "poem_letter": RE + "a hand holding a blank unrolled paper letter beside an oil lamp inside a military tent, red banner in the background, no writing visible" + END,
    "square_march": RE + "a huge army with red banners retreating in a hollow square formation through hilly country, attacked from all sides by cavalry with blue banners, dust clouds, seen from a high distance" + END,
    "river_crossing": RE + SUIS + " struggling chest-deep through the current of a wide river holding weapons above their heads, half the army already on the far bank, seen from a distance" + END,
    "river_rear_attack": RE + GOGS + " and cavalry charging into the rearguard of an army with red banners on a riverbank while the rest of the army is in the water, seen from a high distance" + END,
    "river_chaos": RE + "chaos on a wide river, a broken army with red banners fleeing through the water and up the far bank, abandoned spears and shields floating, seen from far away" + END,
    "flight_north": RE + "defeated soldiers without armor running north across an open plain at dusk, abandoned carts and weapons on the road, seen from behind" + END,
    "yangdi_angry": RE + "a furious emperor in a dark red robe standing in a large tent hall while generals in chains kneel before him, guards with red banners, seen from the back of the hall" + END,
    "river_memorial": RE + "a calm wide river at dawn with mist over the water, reeds and distant green mountains, peaceful and quiet, no people" + END,
    "yangdi_end": RE + "night at a southern Chinese palace with lanterns, armed soldiers rushing through the palace gate and courtyard, seen from far away" + END,
    # 썸네일 배경: 2026-11-28 사용자 지시 — 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright sunny daytime, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Salsu river 612 AD in Korea. Seen from a high aerial angle: a wide blue river crosses green valleys. A gigantic army with red banners is caught in the middle of the river, half of it in the water and half on the far bank, while a smaller army with blue banners and armored cavalry charges into its rear on the near bank. Green mountains behind. No text, no letters, no logos, no watermark, no frame, no borders.",
    "thumb_bg2": "Epic historical war illustration, bright sunny daytime, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: ancient Korean Goguryeo armored cavalry with blue banners galloping down a green hillside toward a wide blue river where a huge enemy army with red banners is wading across in disorder. No text, no letters, no logos, no watermark, no frame, no borders.",
    "thumb_bg3": "Epic historical war illustration, bright sunny daytime, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a lone ancient Korean general in a dark cloak seen from behind standing on a green hill, looking down at an enormous enemy army with red banners stretching to the horizon along a wide blue river valley. No text, no letters, no logos, no watermark, no frame, no borders.",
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
         {"id": "march", "from": sid(chap[3]), "to": sid(chap[4] - 1), "volume": 0.17},
         {"id": "tension", "from": sid(chap[4]), "to": sid(chap[5] - 1), "volume": 0.17},
         {"id": "somber", "from": sid(chap[5]), "to": ids[-1], "volume": 0.16}]
(HERE / "photo_pins.json").write_text(json.dumps(PINS, ensure_ascii=False, indent=1), encoding="utf-8")
chars = sum(len(say(l)) for s in S for l in s["lines"])
# target_sec: 승현 eleven_v3 실측(EP05~08) 초당 약 6.5자 → 미리보기 실측으로 갱신
board = {"title": "일곱 번 이기고 사라졌다: 살수대첩", "subtitle": "30만 5천이 건넜고 2,700이 돌아왔다 · 612년",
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
