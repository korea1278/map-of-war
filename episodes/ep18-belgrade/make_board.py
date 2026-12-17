# EP18 (한국어 《격전의 세계사》) 베오그라드 포위전 (1456) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식 + DocuKit + 승현 eleven_v3 · 롱폼·후킹·말투 표준 · 자막 영구 규칙(sub_max 18 · sub_ideal 14)
# 막 번호: Act 1 = 콜드 오프닝, Act 2~7 = 본편
# 전장: 다뉴브강·사바강 합류점의 요새 언덕 — 강은 OSM 물 데이터(오늘날 강줄기) · 넓은 지도의 강은 Natural Earth · 성벽·도랑·진영·배의 사슬 위치는 모식(개략)
# 색: 헝가리·수비대 파랑 · 농민 십자군 초록 · 오스만군 빨강 · 예니체리 주황

SUBS_EP = [
    ("천사백오십육년 칠월 이십이일", "1456년 7월 22일"), ("천사백오십육년 칠월 십사일", "1456년 7월 14일"), ("천사백오십육년 유월 말", "1456년 6월 말"), ("천사백오십삼년 오월 이십구일", "1453년 5월 29일"),
    ("천사백사십년", "1440년"), ("천사백오십오년", "1455년"), ("천사백사십사년", "1444년"), ("천사백사십팔년", "1448년"), ("천사백오십칠년", "1457년"), ("천팔백이십년대", "1820년대"), ("천오백이십일년", "1521년"), ("천오백년의", "1500년의"),
    ("칠월 사일", "7월 4일"), ("칠월 이십일일", "7월 21일"), ("칠월 이십이일", "7월 22일"), ("칠월 이십일", "7월 20일"), ("팔월 십일일", "8월 11일"), ("시월 이십삼일", "10월 23일"),
    ("십육만이라고", "16만이라고"), ("육만에서 칠만으로", "6만에서 7만으로"), ("삼만쯤", "3만쯤"), ("오천에서 칠천 명", "5천~7천 명"), ("만 삼천 명", "1만 3천 명"), ("오만 명", "5만 명"), ("만 명 가까이", "1만 명 가까이"), ("실제로는 만 명", "실제로는 1만 명"),
    ("오천 명", "5천 명"), ("이천 명", "2천 명"), ("육천 명", "6천 명"), ("삼백 문", "300문"), ("스물두 문", "22문"), ("팔 미터", "8m"),
    ("이백 척", "200척"), ("스물한 척", "21척"), ("사십 척", "40척"), ("세 척", "3척"), ("네 척", "4척"), ("스무 척", "20척"), ("한 척뿐", "1척뿐"), ("백사십 대", "140대"),
    ("메흐메트 이세", "메흐메트 2세"), ("무라트 이세", "무라트 2세"), ("라슬로 오세", "라슬로 5세"),
    ("열여섯 살", "16살"), ("스물한 살", "21살"), ("스물네 살", "24살"), ("일흔 살", "70살"), ("열일곱 살", "17살"), ("열네 살", "14살"),
    ("육십오 년", "65년"), ("이십 일 만", "20일 만"), ("다섯 시간", "5시간"), ("열두 시", "12시"), ("삼 년 전", "3년 전"), ("오 년 뒤", "5년 뒤"), ("세 가지", "3가지"), ("열 배", "10배"), ("천 년을", "1천 년을"),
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




# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-17)
PH = {
    "dugovics": ("File:Dugovics.jpg", "두고비치 티투스의 희생 · 바그네르 샨도르 · 1859년", ("바그네르 샨도르 그림", "1859년 · 후대 그림")),
    "mehmed": ("File:Bellini, Gentile - Sultan Mehmet II.jpg", "메흐메트 2세 · 젠틸레 벨리니 · 1480년", ("메흐메트 2세", "1480년 초상")),
    "hunyadi": ("File:Tucrcoczy Janos Iancu de Hunedoara Brunnner Ausgabe.jpg", "후녀디 야노시 · 투로치 『헝가리 연대기』 목판화 · 1488년", ("후녀디 야노시", "1488년 목판화")),
    "capistrano": ("File:San Giovanni da Capistrano.jpg", "카피스트라노의 요한 · 제단화 · 1480년대 · 라퀼라 국립미술관", ("카피스트라노", "1480년대 제단화")),
    "cap_battle": ("File:San Giovanni da Capistrano in battle.jpg", "싸움터의 카피스트라노 · 제단화 부분 · 1480년대", ("싸움터의 카피스트라노", "1480년대 제단화 부분")),
    "constant": ("File:Siege of Constantinople BnF MS Fr 9087.jpg", "콘스탄티노플 포위 · 15세기 사본 삽화 · 프랑스 국립도서관", ("콘스탄티노플 포위", "15세기 사본 삽화")),
    "fortress": ("File:Fortress Belgrade.jpg", "베오그라드 · 1521년 함락을 새긴 옛 판화", ("베오그라드 옛 판화", "1521년 함락 장면")),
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
    "belgrade": [20.450, 44.823, "베오그라드"], "const": [28.96, 41.01, "콘스탄티노플"], "edirne": [26.56, 41.68, "에디르네"], "vienna": [16.37, 48.21, "빈"], "buda": [19.04, 47.50, "부다"], "varna": [27.91, 43.21, "바르나 · 1444"],
    "kosovo": [21.12, 42.68, "코소보 · 1448"], "smederevo": [20.93, 44.67, "세르비아"], "sofia": [23.32, 42.70, "소피아"], "prague": [14.42, 50.08, "프라하"], "rome": [12.5, 41.9, "로마"], "mohacs": [18.68, 45.99, "모하치 · 1526"],
    "plain": [20.1, 46.4, "헝가리 평원"], "zemun": [20.411, 44.846, "제문"], "up": [20.335, 44.925, "후녀디의 배"],
    # --- 요새 (모식) ---
    "upper": [20.4503, 44.8228, "위쪽 성"], "lower": [20.4505, 44.8262, "아래쪽 성"], "town": [20.4560, 44.8190, "성 밖 마을"], "guns": [20.4580, 44.8119, "오스만 대포"], "tent": [20.4690, 44.8112, "술탄의 진영"],
    "bank": [20.4345, 44.8180, "강 건너 기슭"], "chain": [20.4128, 44.8529, "사슬로 묶은 배"],
}
V = {
    "south": {"center": [24.4, 42.9], "span": 17.0}, "north": {"center": [18.9, 46.55], "span": 16.6}, "mid": {"center": [20.4, 45.05], "span": 8.0}, "area": {"center": [20.45, 44.88], "span": 1.2},
    "river": {"center": [20.4175, 44.8483], "span": 0.082}, "city": {"center": [20.4430, 44.8290], "span": 0.145}, "field": {"center": [20.456, 44.8165], "span": 0.085}, "fort": {"center": [20.4515, 44.8238], "span": 0.042},
}
LAND = {"home": ["688", "348", "642", "191", "070", "100", "807", "499", "008", "300", "792", "040", "380", "703", "705", "616", "203", "498", "804", "276", "undefined"], "foreign": []}

HUN_C = "#1f5fbf"
OTT_C = "#c9242c"
PEA_C = "#2f8a4a"
JAN_C = "#e07b1a"
RIV_C = "#5aa0d8"
WALL_C = "#4a4038"
FIRE_C = "#ff6a1a"

# 넓은 지도의 강 (Natural Earth 1:10m, 공개 자료) — 근접 지도는 public/geo/water.json(OSM)
DANUBE = [[13.01, 48.73], [13.62, 48.57], [14.31, 48.33], [15.09, 48.18], [15.61, 48.43], [16.42, 48.23], [17.15, 48.14], [17.57, 47.83], [18.69, 47.78], [19.11, 47.80], [19.05, 47.43], [18.90, 47.09], [18.93, 46.84], [18.92, 46.50], [18.69, 46.02], [18.85, 45.81],
          [18.90, 45.57], [19.04, 45.42], [19.36, 45.25], [19.81, 45.23], [20.22, 45.18], [20.35, 45.07], [20.30, 44.98], [20.40, 44.865], [20.455, 44.84], [20.63, 44.85], [20.63, 44.77], [20.76, 44.67], [21.36, 44.83], [21.66, 44.69], [22.15, 44.50], [22.47, 44.73], [22.70, 44.54], [22.52, 44.38],
          [22.69, 44.23], [23.03, 44.09], [22.86, 43.86], [23.33, 43.89], [24.16, 43.75], [24.96, 43.75], [25.40, 43.65], [26.12, 44.00], [27.03, 44.18], [27.97, 44.28], [28.03, 44.64], [27.88, 44.88], [28.03, 45.40], [28.75, 45.23], [29.6, 45.2]]
SAVA = [[15.23, 46.05], [16.23, 45.76], [16.44, 45.44], [16.95, 45.24], [17.48, 45.12], [18.15, 45.10], [18.79, 45.01], [19.19, 44.93], [19.65, 44.96], [19.73, 44.76], [20.13, 44.72], [20.274, 44.665], [20.32, 44.74], [20.39, 44.795], [20.441, 44.81], [20.447, 44.83]]
TISA = [[20.18, 46.26], [20.09, 46.0], [20.16, 45.74], [20.06, 45.60], [20.23, 45.44], [20.28, 45.14]]
RIV = lambda path, at=0, on=None: dict(line(path, at, RIV_C, on), glow=False)
RVS = lambda: [RIV(DANUBE), RIV(SAVA), RIV(TISA)]
OTT_MARCH = [[26.56, 41.68], [24.75, 42.15], [23.32, 42.70], [21.90, 43.32], [21.20, 44.10], [20.55, 44.70]]
OTT_SHIP = [[28.6, 44.9], [27.97, 44.3], [26.12, 43.9], [24.16, 43.65], [22.86, 43.8], [22.5, 44.5], [21.36, 44.75], [20.6, 44.75]]
TO_BUDA = [[20.40, 44.95], [20.0, 45.8], [19.5, 46.6], [19.1, 47.35]]
TO_VIENNA = [[19.0, 47.6], [17.9, 48.0], [16.5, 48.25]]

# --- 요새와 포위선 (모식 · 개략) ---
UPPER = [[20.4481, 44.8222], [20.4492, 44.8243], [20.4525, 44.8243], [20.4532, 44.8222], [20.4512, 44.8208], [20.4490, 44.8209]]
LOWER = [[20.4478, 44.8243], [20.4483, 44.8268], [20.4510, 44.8284], [20.4550, 44.8282], [20.4556, 44.8258], [20.4535, 44.8243]]
WALLS = lambda at=0, t=False: [dict(zone(LOWER, "아래쪽 성" if t else None, at, None, "#9a8462"), op=0.55), dict(zone(UPPER, "위쪽 성" if t else None, at, None, WALL_C), op=0.72)]
DITCH = [[20.4474, 44.8203], [20.4490, 44.8200], [20.4514, 44.8199], [20.4538, 44.8215], [20.4562, 44.8240], [20.4570, 44.8262]]
RING_C = lambda path, at=0, on=None, color=JAN_C: line(path, at, color, on)
PHX = lambda path, color, face, d, on=None, at=0, run=0, runOn=None, px=4, **kw: dict(
    {"k": "phalanx", "path": path, "depth": list(d), "face": face, "px": px, "color": color}, **({"on": on} if on else {"at": at}),
    **({"run": run, **({"runOn": runOn} if runOn else {"runAt": at + 0.3})} if run else {}), **kw)
GUNP = [[20.4512, 44.8150], [20.4547, 44.8140], [20.4582, 44.8137], [20.4617, 44.8143], [20.4652, 44.8155]]
GUNS = lambda at=0, on=None, c=OTT_C: [dict({"k": "obj", "p": p, "text": "", "color": c}, **({"on": on} if on else {"at": at})) for p in GUNP]
OTT = lambda at=0, px=7, on=None, n=1: [PHX([[20.4510, 44.8112], [20.4605, 44.8104]], "red", -1, (4, 4, 4, 4), on, at, px=px), PHX([[20.4625, 44.8108], [20.4710, 44.8132]], "red", -1, (4, 4, 4), on, at, px=px)]
GAR = lambda at=0, px=6, on=None: [PHX([[20.4486, 44.8218], [20.4526, 44.8218]], "blue", 1, (2, 2, 2, 2), on, at, px=px)]
PEAS = lambda at=0, px=6, on=None: [PHX([[20.4290, 44.8188], [20.4385, 44.8172]], PEA_C, 1, (4, 4, 4), on, at, px=px)]
CHAINP = [[20.4109, 44.8507], [20.4119, 44.8518], [20.4128, 44.8529], [20.4138, 44.854], [20.4147, 44.8551]]
CHAIN = lambda at=0, on=None, size=0.9: {"k": "ships", "pts": CHAINP, "rot": -152, "color": "#8a2a22", "size": size, **({"on": on} if on else {"at": at})}
CLINK = lambda at=0, on=None: line([CHAINP[0], CHAINP[2], CHAINP[4]], at, "#ffd400", on)
UPF = [[20.385, 44.864], [20.3877, 44.8598], [20.3916, 44.8612], [20.395, 44.8571], [20.399, 44.8584], [20.4024, 44.8546]]
HFLEET = lambda at=0, sail=None, on=None, pts=None, size=0.9: dict({"k": "ships", "pts": pts or UPF, "rot": 28, "color": HUN_C, "size": size, "sailDur": 5}, **({"on": on} if on else {"at": at}), **({"sailOn": sail, "dx": 0.0105, "dy": -0.0040} if sail else {}))
CITYF = [[20.4333, 44.8442], [20.4367, 44.8418], [20.4402, 44.8414]]
CFLEET = lambda at=0, sail=None, on=None: dict({"k": "ships", "pts": CITYF, "rot": -152, "color": PEA_C, "size": 0.85, "sailDur": 4}, **({"on": on} if on else {"at": at}), **({"sailOn": sail, "dx": -0.0155, "dy": 0.0052} if sail else {}))
SUPPLY = [[20.4370, 44.8195], [20.4430, 44.8215], [20.4482, 44.8235]]
ASSAULT1 = [[20.4555, 44.8144], [20.4530, 44.8175], [20.4512, 44.8215]]
ASSAULT2 = [[20.4640, 44.8169], [20.4600, 44.8210], [20.4550, 44.8262]]
SORTIE = [[20.4525, 44.8205], [20.4550, 44.8180], [20.4575, 44.8152]]
CAPWAY = [[20.4390, 44.8165], [20.4490, 44.8112], [20.4545, 44.8099]]

LEG = [{"icon": "ally", "text": "헝가리군", "color": HUN_C}, {"icon": "enemy", "text": "오스만군", "color": OTT_C}]
LEG_F = LEG + [{"icon": "line", "text": "농민 십자군", "color": PEA_C}, {"icon": "line", "text": "성벽 · 진영은 모식", "color": WALL_C}]


def mv(view, base, leg, scale, dem=False, tilt=0):
    def f(n, items, flight=None, vil=True, **kw):
        vis = {k: kw.pop(k) for k in ("counters", "tone", "stamp", "hud", "flightDur") if k in kw}
        if flight:
            vis["flight"] = flight
        sc(n, m(flight[0] if flight else view, view, (base() if vil else []) + items, tilt=tilt, **({"demSea": True} if dem else {}), **vis), legend=leg, scale=scale, **kw)
    return f


SOUTH = mv("south", RVS, LEG, "200 km")
NORTHV = mv("north", RVS, LEG, "200 km")
MIDV = mv("mid", RVS, LEG, "100 km")
AREA = mv("area", lambda: [], LEG, "10 km", True)
RIVER = mv("river", lambda: [], LEG_F, "1 km", True)
CITY = mv("city", WALLS, LEG_F, "1 km", True, 6)
FIELD = mv("field", WALLS, LEG_F, "500 m", True, 8)
FORT = mv("fort", WALLS, LEG_F, "200 m", True, 8)
A = lambda n, img, title, sub=None, date=None, vis=None, **kw: sc(n, ai(img, lower={**({"date": date} if date else {}), "title": title, **({"sub": sub} if sub else {})}, **(vis or {})), label="재연 일러스트", **kw)
PHO = lambda n, key, text=None, on=None, pos="50% 40%", vis=None, **kw: sc(n, ph(key, pos=pos, marks=[mk(text, 0.5, 0.12, on)] if text else None, **(vis or {})), label=plabel(key), **kw)
QUESTION = "콘스탄티노플을 무너뜨린\n정복자는 왜 강가의\n성 하나를 넘지 못했을까"
MID = []

# ===== 제1막 · 콜드 오프닝 =====
FIELD(1, GUNS(0.6) + OTT(0.8), flight=["south", "mid", "area", "field"], flightDur=5.0, hud=True, date="1456. 7. 22", clock="낮",
      hook={"hud": [HUD("1456년 7월 22일", "베오그라드", "다뉴브강가의 성", on="다뉴브강가의")]}, sfx=SW(0) + PING(2.6), src=[1])
A(2, "peasant_sortie", "무너진 성벽 사이로", "낫과 몽둥이를 든 농민들", src=[1, 2])
FIELD(2, OTT() + GUNS() + [arr(SORTIE, PEA_C, w=1.3, on="돌격은"), badge("upper", "나가지 마라", HUN_C, on="나가지", dy=-70)], src=[1, 2])
PHO(2, "mehmed", "콘스탄티노플을 무너뜨린 정복자", "콘스탄티노플을", pos="50% 25%", src=[1, 3])
sc(1, weapon([{"kind": "cannon", "x": 0.2 + 0.22 * i, "y": 0.64, "w": 400, "at": 0.1 * i} for i in range(4)], title="끌고 온 대포 300문", sub="기록에 적힌 수", count={"text": "300문", "on": "삼백"}, bg="blueprint"), date="", clock="", src=[1, 2])
NORTHV(1, [LOCK("buda", 0.1), LOCK("belgrade", 0.1), dash_b(TO_VIENNA, on="달아난")], date="1456", hook={"hud": [HUD("왕은 이미 없다", "빈으로 떠난 뒤", on="달아난")]}, src=[2])
sc(2, black("곧 함락될 성?", "사라진 건 술탄의 군대"), hook={"neg": {"text": "곧 함락될 성", "on": "함락될", "xOn": "사라진"}}, src=[1])
CITY(1, OTT() + GUNS(), hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "정복자를 멈춘 성", "sub": "베오그라드 포위전 · 1456년", "at": 0, "q": pin("fortress")}, flash=True)
next_act()

# ===== 제2막 · 달아난 왕 =====
SOUTH(2, [LOCK("const", on="콘스탄티노플이")], pauseBefore=0.5, chapter={"num": "제2막", "title": "달아난 왕"}, date="1453. 5. 29", clock="", sfx=SW(0), src=[3])
PHO(2, "constant", "스물한 살의 술탄", "스물한", pos="50% 45%", src=[3])
SOUTH(2, [LOCK("const", 0), badge("const", "다음은 어디일까?", OTT_C, on="다음은", dy=-165)])
MIDV(2, [LOCK("belgrade", on="성이"), badge([21.9, 44.15], "세르비아", OTT_C, on="세르비아", dy=0), red_a([[21.5, 43.7], [20.9, 44.5]], on="차례로", w=1.0)], date="1455", src=[3])
CITY(2, [LOCK("belgrade", 0.2), badge([20.4720, 44.8298], "다뉴브강", "#2f7ab8", on="다뉴브강과", dy=0), badge([20.4410, 44.8128], "사바강", "#2f7ab8", on="사바강이", dy=0)], sfx=PING(0.5), src=[1])
NORTHV(2, [LOCK("belgrade", 0), badge("plain", "헝가리 평원", "#b8860b", on="평원이", dy=0), LOCK("buda", on="부다까지"), red_a(TO_BUDA, on="막아설", w=1.2)], src=[1])
A(1, "fortress_view", "두 강이 만나는 언덕", "헝가리의 대문")
CITY(3, [badge("belgrade", "1440년의 포위", OTT_C, on="천사백사십년", dy=80), red_a([[20.4640, 44.8114], [20.4570, 44.8180]], on="포위했죠", w=1.0), dash_r([[20.4590, 44.8160], [20.4690, 44.8094]], on="빈손으로")], date="1440", src=[4])
PHO(2, "mehmed", "아버지가 못 연 문", "아버지가", pos="50% 25%", date="1455")
SOUTH(3, [LOCK("edirne", 0.2), LOCK("belgrade", 0.2)], clip=CLIP("메흐메트의 장담 · 전해지는 말 · 재구성", "두 달 뒤면 [[부다에서]]\n저녁을 먹고 있을 것이다", on="부다에서", pos="right"), date="1455. 12", src=[2])
SOUTH(1, [LOCK("edirne", 0), ring("edirne", 60, None, OTT_C, on="에디르네에"), LOCK("belgrade", 0)], counters=[cnt(600, "km", "에디르네~베오그라드 · 직선 약", at=0.5)], date="1456 · 봄", src=[2])
NORTHV(2, [LOCK("buda", 0.1, "부다 · 라슬로 5세")], counters=[cnt(16, "살", "헝가리 왕의 나이", on="열여섯")], date="1456", src=[2, 5])
NORTHV(2, [LOCK("buda", 0, "부다"), dash_b(TO_VIENNA, on="빈으로"), LOCK("vienna", on="빈으로"), badge("vienna", "왕 · 울리크 백작", HUN_C, on="울리크", dy=80)], src=[2])
A(2, "empty_throne", "주인이 비운 집", "부다의 왕궁")
PHO(2, "hunyadi", "후녀디 야노시", "후녀디", pos="50% 25%", src=[5])
A(2, "old_general", "평생을 싸운 노장", "후녀디 야노시", src=[5])
SOUTH(1, [LOCK("varna", on="바르나에서는")], date="1444", src=[5])
SOUTH(1, [LOCK("kosovo", on="코소보에서는")], date="1448", src=[5])
SOUTH(1, [LOCK("varna", 0), LOCK("kosovo", 0), badge([23.6, 44.3], "두 번의 패배가 가르친 것", "#111", on="얼마나", dy=-30)], date="1456", src=[5])
CITY(2, GAR(0.2, on="병사") + [blue_a([[20.4250, 44.8260], [20.4370, 44.8235], [20.4470, 44.8240]], on="베오그라드에", w=1.1)], counters=[cnt(5000, "명", "자기 돈으로 산 병사", on="오천")], date="1456", src=[1])
CITY(2, GAR() + [badge("upper", "처남 실라지", HUN_C, on="실라지", dy=85), badge("lower", "큰아들 라슬로", HUN_C, on="라슬로도", dy=-75)], src=[1])
sc(1, punch("온 집안을 걸다"))
CITY(1, GAR() + [ring("bank", 0.9, "성 밖의 군대 · 없음", "#111", on="없다는")])
PHO(2, "capistrano", "수도사 카피스트라노 · 70살", "카피스트라노였습니다", pos="50% 35%", src=[6])
A(2, "preaching", "광장을 가득 채운 설교", src=[6])
sc(2, doc("설교의 어두운 얼굴", ["1450년대 초 독일 남부", "설교 뒤 유대인을 쫓아낸 도시들", "오늘날에도 비판받는 대목"], "그늘", "전기 자료 요지"), src=[6])
MIDV(2, [LOCK("belgrade", 0), arr([[21.6, 46.7], [20.7, 45.2]], PEA_C, w=1.0, on="베오그라드로"), arr([[18.6, 46.4], [20.2, 45.2]], PEA_C, w=1.0, on="베오그라드로"), badge([20.0, 46.0], "베오그라드로 가자", PEA_C, on="베오그라드로", dy=0)], date="1456 · 여름", src=[2, 7])
A(3, "peasant_column", "기사가 아닌 사람들", "농민 · 장인 · 가난한 사람들", src=[2, 7])
MIDV(2, [LOCK("belgrade", 0), arr([[21.6, 46.7], [20.7, 45.2]], PEA_C, 0, 1.0), arr([[18.6, 46.4], [20.2, 45.2]], PEA_C, 0, 1.0)], counters=[cnt(25000, "명", "많이 보면 · 약", on="수만"), cnt(12000, "명", "적게 보면 · 이하", on="만 명 남짓")], src=[1, 8])
A(1, "peasant_tools", "낫과 몽둥이", "훈련받지 못한 군대", src=[2])
next_act()

# ===== 제3막 · 강을 막은 사슬 =====
SOUTH(2, [LOCK("edirne", 0), LOCK("belgrade", 0), red_a(OTT_MARCH, on="오스만군이", w=1.2)], pauseBefore=0.5, chapter={"num": "제3막", "title": "강을 막은 사슬"}, date="1456. 6월 말", sfx=SW(0), src=[1, 2])
sc(3, cmp("요즘 많이 보는 수", "6만~7만", "옛 기록", "16만", "blue", "red"), src=[1])
A(2, "giant_gun", "병사보다 무서운 것", "오스만의 대포", src=[1])
sc(3, weapon([{"kind": "cannon", "x": 0.45, "y": 0.62, "w": 820, "label": "거대한 대포", "sub": "길이 약 8m", "at": 0.1}], title="기록에 적힌 300문", sub="그중 22문은 초대형", count={"text": "22문", "on": "스물두"}, bg="blueprint"), date="", src=[1])
MIDV(2, [LOCK("belgrade", 0), badge([21.4, 44.25], "대포 공장", OTT_C, on="공장까지", dy=0)], date="1456", src=[7])
SOUTH(2, [LOCK("belgrade", 0), line(DANUBE[24:], 0.2, "#ffd400", on="강에")])
SOUTH(1, [LOCK("belgrade", 0), red_a(OTT_SHIP, on="다뉴브강을", w=1.1)], src=[3, 7])
CITY(1, GAR(0.1), counters=[cnt(5000, "명", "적게 보면", on="오천"), cnt(7000, "명", "많이 보면", on="칠천")], date="1456. 7", src=[1])
A(2, "wall_lookout", "성벽에서 본 들판", "끝없이 펼쳐진 천막")
CITY(2, GAR() + OTT(0.3) + [ring("belgrade", 1.3, None, OTT_C, on="갇혀")])
CITY(1, [badge([20.4720, 44.8298], "북쪽 · 다뉴브강", "#2f7ab8", on="다뉴브강이고", dy=0), badge([20.4410, 44.8128], "서쪽 · 사바강", "#2f7ab8", on="사바강입니다", dy=0)], src=[1])
FIELD(2, OTT(on="적이") + GUNS(on="대포를") + [red_a([[20.4590, 44.8159], [20.4548, 44.8185]], on="길은", w=1.0)], src=[1, 3])
CITY(2, [blue_a([[20.4180, 44.8490], [20.4330, 44.8438], [20.4470, 44.8345], [20.4500, 44.8290]], on="식량도", w=1.0), badge([20.4330, 44.8438], "식량 · 병사", HUN_C, on="병사도", dy=-30)] + GAR() + OTT())
RIVER(2, [CHAIN(on="배를")], date="1456. 7", sfx=SW(0.2), src=[1, 3])
RIVER(2, [CLINK(on="쇠사슬로"), CHAIN()], src=[3, 7, 8])
CITY(1, GAR() + OTT() + GUNS() + [RING_C([CHAINP[0], CHAINP[4]], 0, None, "#ffd400"), ring("belgrade", 1.3, None, OTT_C, on="사방이")], sfx=PING(0.4))
A(2, "pasha_council", "한 장군의 걱정", "루멜리아 사령관 카라자 파샤", src=[1])
CITY(3, OTT() + GUNS() + [LOCK("bank", on="건너편에도"), red_a([[20.4530, 44.8109], [20.4440, 44.8105], [20.4370, 44.8150]], on="군대를", w=1.0)], src=[1])
sc(1, punch("거절", "강 건너를 막자는 제안", color="red"), src=[1])
CITY(2, OTT() + GUNS() + [badge([20.4740, 44.8185], "사슬이면 충분하다", OTT_C, on="사슬이면", dy=0)])
CITY(3, OTT() + GUNS() + [ring("bank", 0.55, "비어 있는 기슭", "#ffd400", on="비어")])
FIELD(2, OTT() + GUNS() + [red_a([[20.4515, 44.8144], [20.4505, 44.8195]], on="대포가", w=0.7), red_a([[20.4555, 44.8142], [20.4525, 44.8195]], on="대포가", w=0.7), red_a([[20.4595, 44.8147], [20.4545, 44.8215]], on="대포가", w=0.7), clash([20.4512, 44.8206], on="성벽이", size=0.8)], date="1456. 7. 4", sfx=FAR(0.3), src=[1])
A(1, "waiting_river", "강을 바라보는 사람들")
next_act()

# ===== 제4막 · 모래를 실은 배 =====
MID.append(nid())
AREA(2, [LOCK("belgrade", 0), HFLEET(0.2, pts=[[20.350, 45.050], [20.350, 45.020], [20.312, 44.998], [20.297, 44.970], [20.312, 44.943]], size=0.8), badge([20.315, 44.99], "후녀디", HUN_C, on="후녀디는", dy=-70)], counters=[cnt(200, "척", "후녀디가 모은 배 · 약", on="이백")], pauseBefore=0.5, chapter={"num": "제4막", "title": "모래를 실은 배"}, date="1456. 7", sfx=SW(0), src=[5])
A(2, "small_boats", "나룻배와 짐배", "후녀디의 함대", src=[8])
sc(1, weapon([{"kind": "galley", "x": 0.5, "y": 0.6, "w": 620, "color": HUN_C, "label": "큰 싸움배", "sub": "단 1척", "at": 0.1}], title="후녀디의 큰 배는 1척뿐", bg="sea"), date="", src=[8])
RIVER(2, [CLINK(0.1), CHAIN()], counters=[cnt(21, "척", "적게 적은 기록", on="스물한"), cnt(200, "척", "많게 적은 기록", on="이백")], date="1456. 7", src=[1])
RIVER(2, [CLINK(0), CHAIN(), HFLEET(0.1), badge(CHAINP[2], "어떻게 끊을까?", "#111", on="어떻게", dy=-85)], src=[8])
A(1, "sand_boats", "모래를 가득 실은 배", src=[8])
RIVER(2, [CLINK(0), CHAIN(), HFLEET(0), blue_a([[20.3887, 44.8612], [20.3985, 44.8577], [20.4102, 44.8532]], on="물살에", w=1.1)], src=[8])
RIVER(2, [CLINK(0), CHAIN(), HFLEET(0, sail="움직이기")], date="1456. 7. 14", clock="", sfx=SW(0.2), src=[1, 8])
A(1, "ramming", "사슬에 부딪치다", date="1456년 7월 14일", sfx=[{"id": "water", "at": 0.1, "db": -30}], src=[8])
RIVER(2, [CLINK(0), CHAIN(), CFLEET(0.1, sail="튀어나왔습니다")], counters=[cnt(40, "척", "성안에서 준비한 배 · 약", on="사십")], src=[1])
RIVER(1, [CLINK(0), CHAIN(), dict(CFLEET(0), pts=[[20.4254, 44.8484], [20.4294, 44.8461], [20.4333, 44.8442]]), badge([20.4294, 44.8461], "베오그라드의 세르비아 사람들", PEA_C, on="세르비아", dy=80)], src=[1])
RIVER(1, [CHAIN(), HFLEET(0, pts=[[20.4053, 44.8522], [20.4068, 44.855], [20.4088, 44.8574]]), dict(CFLEET(0), pts=[[20.4171, 44.8473], [20.4196, 44.8501], [20.4215, 44.8522]]), clash(CHAINP[1], on="모래배가", size=0.9), clash(CHAINP[3], on="물어뜯습니다", size=0.9)], src=[1, 8])
PHO(1, "capistrano", "강기슭에서 기도하는 수도사", "기도했다고", pos="50% 30%", src=[9])
RIVER(1, [CHAIN(), HFLEET(0, pts=[[20.4053, 44.8522], [20.4068, 44.855], [20.4088, 44.8574]]), dict(CFLEET(0), pts=[[20.4171, 44.8473], [20.4196, 44.8501], [20.4215, 44.8522]]), clash(CHAINP[2], 0.1, 1.2)], counters=[cnt(5, "시간", "이어진 싸움", on="다섯", fmt="clock")], src=[1, 8], sfx=FAR(0.2))
A(1, "burning_ship", "불붙은 후녀디의 큰 배", src=[8])
sc(1, punch("사슬이 끊어졌다"), src=[1, 8])
RIVER(2, [dict(CHAIN(), pts=CHAINP[3:], sailOn="붙잡혔습니다", dx=0.0045, dy=-0.0042, sailDur=4), mark(CHAINP[0], "red", on="가라앉고"), mark(CHAINP[1], "red", on="가라앉고"), mark(CHAINP[2], "red", on="가라앉고")], counters=[cnt(3, "척", "가라앉은 큰 갤리선", on="세"), cnt(24, "척", "빼앗은 배 · 약", on="스무")], src=[1])
RIVER(2, [HFLEET(0, pts=[[20.4083, 44.855], [20.4169, 44.8508], [20.4254, 44.8477], [20.434, 44.8438]]), badge([20.4169, 44.8508], "열린 강", HUN_C, on="무너진", dy=-70)], src=[8])
CITY(2, GAR() + OTT() + GUNS() + [blue_a([[20.4180, 44.8490], [20.4330, 44.8438], [20.4470, 44.8345], [20.4500, 44.8290]], on="열리자", w=1.2)], src=[1])
sc(1, punch("다시 열린 수도꼭지"))
CITY(2, GAR() + OTT() + GUNS() + [blue_a(SUPPLY, on="식량이", w=1.1), badge("upper", "후녀디 입성", HUN_C, on="후녀디가", dy=-75)], date="1456. 7. 14", src=[1])
CITY(1, GAR() + OTT() + GUNS() + [blue_a(SUPPLY, 0, 1.1), badge("lower", "뒷문", HUN_C, on="뒷문으로", dy=-75)], src=[2])
CITY(3, GAR() + OTT() + GUNS() + [ring("bank", 0.55, "비어 있던 기슭", "#ffd400", on="비어"), blue_a(SUPPLY, 0, 1.0)], src=[1])
CITY(2, GAR() + OTT() + GUNS() + PEAS(on="농민들의") + [badge([20.4740, 44.8185], "건널 배가 없다", OTT_C, on="배가", dy=0)])
FIELD(2, GAR() + OTT() + GUNS() + [clash([20.4512, 44.8206], on="성벽은", size=0.8)], sfx=FAR(0.3))
next_act()

# ===== 제5막 · 불의 벽 =====
MID.append(nid())
FORT(2, GAR() + [clash([20.4500, 44.8208], on="벽은", size=0.7), clash([20.4530, 44.8220], on="벽은", size=0.7), clash([20.4554, 44.8258], on="허물어졌죠", size=0.7)], flight=["city", "field", "fort"], flightDur=2.6, pauseBefore=0.5, chapter={"num": "제5막", "title": "불의 벽"}, date="1456. 7. 20", sfx=SW(0), src=[1, 2])
A(1, "broken_wall", "메워진 도랑", "무너진 돌무더기", src=[2])
FORT(1, GAR() + [line(DITCH, 0.1, "#8a5a2b"), badge([20.4545, 44.8222], "메워진 도랑", "#8a5a2b", on="길이", dy=70)], src=[2])
FORT(1, GAR() + [ring("upper", 0.16, "퍼지는 병", "#111", on="병까지")], src=[2])
CITY(3, GAR() + OTT() + GUNS() + PEAS() + [badge([20.4740, 44.8185], "카라자 파샤 전사", "#111", on="카라자", dy=0)], src=[1, 8])
CITY(2, GAR() + OTT() + GUNS() + PEAS() + [badge([20.4740, 44.8185], "시간을 끌수록 불리하다", OTT_C, on="시간을", dy=0)])
A(2, "night_message", "내일 총공격이 온다", date="1456년 7월 20일", src=[8])
A(3, "night_council", "무거운 회의", "지키기 어렵다는 판단", src=[8])
NORTHV(2, [LOCK("belgrade", 0.1), LOCK("buda", on="부다뿐이었으니까요"), red_a(TO_BUDA, on="물러나면", w=1.0)], date="1456. 7. 20")
FIELD(2, GAR() + GUNS() + [PHX([[20.4505, 44.8178], [20.4590, 44.8176]], JAN_C, -1, (4, 5, 5, 4), 0.2, px=8), PHX([[20.4605, 44.8176], [20.4670, 44.8196]], "red", -1, (4, 4), 0.4, px=7), badge([20.4548, 44.8177], "예니체리", JAN_C, on="예니체리가", dy=-70)], tone="night", date="1456. 7. 21", clock="해 질 무렵", sfx=SW(0) + FAR(0.4), src=[1, 2])
FORT(1, GAR() + [line(DITCH, 0, "#8a5a2b"), swarm([[20.4590, 44.8190], [20.4570, 44.8225], [20.4545, 44.8258]], JAN_C, 120, 1.8, on="쏟아져"), swarm([[20.4530, 44.8180], [20.4520, 44.8200], [20.4512, 44.8214]], JAN_C, 90, 1.8, on="쏟아져")], tone="night", clock="밤", src=[2])
FORT(2, GAR() + [dict(zone(LOWER, "뚫린 아래쪽 성", 0, None, OTT_C), op=0.6), LOCK("upper", on="위쪽")], tone="night", src=[3])
A(3, "wall_fight", "밤새 이어진 싸움", "위쪽 성", date="1456년 7월 21일", src=[2, 3])
FORT(1, GAR() + [dict(zone(LOWER, None, 0, None, OTT_C), op=0.6), red_a([[20.4545, 44.8268], [20.4522, 44.8246]], on="깃발이", w=0.9), badge([20.4580, 44.8252], "오르려는 깃발", OTT_C, on="깃발이", dy=0)], tone="night", clock="한밤중", src=[10])
PHO(2, "dugovics", "두고비치 티투스", "두고비치", pos="50% 30%", clock="", src=[10])
PHO(1, "dugovics", "모두가 아는 영웅", "영웅이죠", pos="50% 55%", src=[10])
sc(2, black("두고비치 티투스", "지어낸 이름?"), src=[10])
sc(1, doc("용사의 정체", ["옛 기록 · 이름 없는 병사", "1821년 무렵 · 가짜 문서 세 장", "한 귀족이 자기 조상이라 주장"], "위조", "헝가리 군사사 연구 요지"), src=[10])
A(2, "unknown_soldier", "이름을 모르는 사람들")
FORT(2, GAR() + [dict(zone(LOWER, None, 0, None, OTT_C), op=0.6), red_a([[20.4530, 44.8260], [20.4512, 44.8238]], on="무너지기", w=0.9), red_a([[20.4525, 44.8190], [20.4512, 44.8212]], on="무너지기", w=0.9)], tone="night", date="1456. 7. 22", clock="새벽", src=[2])
A(3, "tar_bundles", "타르를 묻힌 나무 다발", "유황에 적신 담요", src=[1, 2])
FORT(1, GAR() + [dict(zone(LOWER, None, 0, None, OTT_C), op=0.45), swarm([[20.4575, 44.8205], [20.4562, 44.8225], [20.4552, 44.8245]], JAN_C, 130, 1.4, at=0.1), line(DITCH, 0.2, FIRE_C, on="불을")], tone="night", src=[1, 2])
A(2, "fire_wall", "불의 벽", date="1456년 7월 22일 새벽", sfx=[{"id": "wind", "at": 0.1, "db": -30}], src=[1, 2])
FORT(2, GAR() + [dict(zone(LOWER, "갇힌 예니체리", 0, None, JAN_C), op=0.6), line(DITCH, 0, FIRE_C), line([[p[0] + 0.0004, p[1] - 0.0003] for p in DITCH], 0, "#ffd400"), mark([20.4585, 44.8215], "red", text="도우러 갈 수 없음", on="바깥의")], tone="night", src=[1, 2])
sc(1, punch("안쪽이 함정"))
FORT(2, GAR() + [dict(zone(LOWER, None, 0, None, "#555555"), op=0.6), line(DITCH, 0, FIRE_C)], tone="night", src=[1, 2])
A(1, "dawn_castle", "아직 서 있는 성", date="1456년 7월 22일 아침", src=[1])
next_act()

# ===== 제6막 · 명령 없는 돌격 =====
MID.append(nid())
FIELD(2, GAR() + OTT(0.2) + GUNS(), pauseBefore=0.5, chapter={"num": "제6막", "title": "명령 없는 돌격"}, date="1456. 7. 22", clock="아침", sfx=SW(0), src=[2])
FIELD(3, GAR() + OTT() + GUNS(), clip=CLIP("후녀디의 명령 · 요지 · 재구성", "[[아무도]] 밖으로\n나가지 마라", on="아무도", pos="right"), src=[1, 2])
FIELD(2, GAR() + OTT() + GUNS() + [dash_r([[20.4560, 44.8134], [20.4600, 44.8094]], on="물러나는"), badge([20.4690, 44.8190], "거짓 후퇴?", OTT_C, on="장기이기도", dy=0)], src=[1])
CITY(1, GAR() + OTT() + GUNS() + PEAS() + [arr(SUPPLY, PEA_C, w=1.0, on="건너온")], clock="낮", src=[2])
FIELD(2, GAR() + OTT() + GUNS() + [arr([[20.4520, 44.8205], [20.4535, 44.8160]], PEA_C, w=0.8, on="슬그머니"), dash_r([[20.4570, 44.8149], [20.4545, 44.8155]], on="쏘고")], src=[2])
A(3, "spill_out", "말릴 수 없는 사람들", "성 밖으로", src=[2])
PHO(1, "cap_battle", "불러들이려 한 카피스트라노", "불러들이려", pos="50% 40%", src=[1, 2])
CITY(1, GAR() + OTT() + GUNS() + [PHX([[20.4290, 44.8188], [20.4385, 44.8172]], PEA_C, 1, (4, 5, 4), 0.1, px=7), badge([20.4345, 44.8180], "카피스트라노", PEA_C, 0.2, -75)], counters=[cnt(2000, "명", "둘러싼 농민들 · 약", on="이천")], src=[1, 2])
A(3, "friar_march", "앞장선 70살의 수도사", "전해지는 이야기", src=[1, 2])
CITY(1, GAR() + OTT() + GUNS() + [arr(CAPWAY, PEA_C, w=1.4, on="진짜"), arr(SORTIE, PEA_C, w=1.2, on="진짜")], sfx=SW(0.2), src=[1])
FIELD(3, GAR() + GUNS() + OTT() + [arr(SORTIE, PEA_C, 0, 1.2), dash_r([[20.4580, 44.8104], [20.4640, 44.8069]], on="달아나기"), dash_r([[20.4660, 44.8119], [20.4740, 44.8099]], on="달아나기")], src=[2])
A(3, "hunyadi_wall", "성벽 위의 후녀디", "지금뿐이다")
A(1, "cavalry_gate", "성문을 박차고", "후녀디의 기병", src=[1])
FIELD(2, GAR() + GUNS() + [PHX([[20.4600, 44.8084], [20.4700, 44.8096]], "red", -1, (4, 4, 4), 0, px=7), arr(SORTIE, PEA_C, 0, 1.0), blue_a([[20.4545, 44.8215], [20.4600, 44.8180], [20.4612, 44.8150]], on="대포였습니다", w=1.4), LOCK("guns", on="대포를")], sfx=PING(0.8), src=[1])
FIELD(2, GAR() + GUNS(c=HUN_C) + [PHX([[20.4600, 44.8084], [20.4700, 44.8096]], "red", -1, (4, 4, 4), 0, px=7), blue_a([[20.4555, 44.8132], [20.4600, 44.8099]], on="돌려", w=0.9), blue_a([[20.4595, 44.8137], [20.4650, 44.8104]], on="돌려", w=0.9), clash("tent", on="진영을", size=0.9)], src=[11], sfx=FAR(0.2))
A(2, "sultan_fights", "물러서지 않은 술탄", "메흐메트 2세", src=[1])
FIELD(1, GAR() + GUNS(c=HUN_C) + [PHX([[20.4600, 44.8084], [20.4700, 44.8096]], "red", -1, (4, 4, 4), 0, px=7), LOCK("tent", 0.1, "술탄 부상", on="쓰러지고")], src=[1])
sc(2, doc("술탄은 어디를 다쳤나", ["이마라는 기록", "무릎이라는 기록", "왼쪽 가슴이라는 편지"], "엇갈림", "여러 기록 요지"), src=[1, 8])
FIELD(2, GAR() + GUNS(c=HUN_C) + [PHX([[20.4590, 44.8099], [20.4690, 44.8112]], JAN_C, -1, (5, 5, 5), 0, px=7), red_a([[20.4690, 44.8069], [20.4640, 44.8109]], on="새", w=1.0)], counters=[cnt(6000, "명", "뒤늦게 투입된 병력", on="육천")], src=[3, 7])
FIELD(3, GAR() + [PHX([[20.4600, 44.8084], [20.4700, 44.8096]], "red", -1, (4, 4, 4), 0, px=7), blue_a([[20.4600, 44.8144], [20.4560, 44.8175], [20.4525, 44.8205]], on="불러들입니다", w=1.0)], tone="night", clock="밤", src=[2])
A(2, "empty_camp", "텅 빈 진영", date="1456년 7월 23일 아침", src=[1])
SOUTH(1, [LOCK("belgrade", 0), dash_r([[20.6, 44.65], [21.3, 44.0], [21.95, 43.3], [23.2, 42.75]], on="떠났습니다"), LOCK("sofia", on="수레에")], date="1456. 7. 23", clock="", src=[1, 7])
A(1, "wagon_retreat", "어둠 속의 수레", vis={"counters": [cnt(140, "대", "부상자를 실은 수레", on="백사십")]}, src=[2])
FIELD(1, GAR() + GUNS(c=HUN_C) + [badge([20.4690, 44.8190], "남겨진 대포", HUN_C, on="대포들은", dy=0)], src=[1])
sc(2, cmp("적게 보면", "1만 3천", "많이 보면", "5만", "blue", "red"), src=[1, 2])
FIELD(1, GAR(), counters=[cnt(10000, "명", "수비 쪽 피해 · 많게는 · 이하", on="만 명")], src=[2])
A(1, "sultan_wagon", "패배를 알게 된 술탄", "전해지는 이야기", src=[2])
next_act()

# ===== 제7막 · 답 =====
CITY(2, GAR() + OTT() + GUNS(), flight=["south", "area", "city"], flightDur=3.0, pauseBefore=0.5, chapter={"num": "제7막", "title": "답"}, date="1456. 7", clock="", sfx=SW(0))
sc(1, text("답은 세 가지", "yellow"))
CITY(3, GAR() + OTT() + GUNS() + [badge("chain", "첫째 · 강", "#2f7ab8", on="첫째", dy=45), ring("bank", 0.55, "비워 둔 기슭", "#ffd400", on="비워"), blue_a(SUPPLY, on="밀어", w=1.1)], src=[1])
FORT(3, GAR() + [dict(zone(LOWER, None, 0, None, JAN_C), op=0.55), line(DITCH, 0.1, FIRE_C), badge([20.4560, 44.8232], "둘째 · 불", FIRE_C, on="둘째", dy=60)], src=[1, 2])
FIELD(2, GAR() + OTT() + GUNS() + [arr(SORTIE, PEA_C, w=1.3, on="사람들이었습니다"), badge("upper", "셋째 · 계산 밖의 사람들", PEA_C, on="셋째", dy=-70)], src=[1])
FIELD(1, GAR() + OTT() + GUNS() + [arr(SORTIE, PEA_C, 0, 1.3), arr(CAPWAY, PEA_C, w=1.2, on="농민들은")])
FIELD(1, GAR() + OTT() + GUNS() + [arr(SORTIE, PEA_C, 0, 1.0), blue_a([[20.4545, 44.8215], [20.4600, 44.8180], [20.4612, 44.8150]], on="기회로", w=1.4)])
CITY(2, GAR() + OTT() + GUNS() + [LOCK("bank", 0.1), mark("bank", "red", text="막았더라면", on="막았다면")], src=[1])
sc(2, punch("운도 따랐다"), src=[10, 11])
sc(2, black("달콤하기만 했을까?", "그렇지 않았다"))
CITY(1, GAR() + PEAS() + [ring("bank", 0.8, None, "#111", on="흑사병이"), ring("belgrade", 0.8, "흑사병", "#111", on="흑사병이")], src=[1, 6])
CITY(2, [LOCK("zemun", 0.1, "제문"), badge("zemun", "후녀디 · 8월 11일", "#111", on="후녀디가", dy=80)], counters=[cnt(20, "일", "승리 뒤", on="이십")], date="1456. 8. 11", src=[1, 5])
PHO(3, "mehmed", "적이었지만 슬프다", "슬프다", pos="50% 25%", src=[2])
PHO(1, "capistrano", "카피스트라노 · 10월 23일", "카피스트라노도", pos="50% 35%", date="1456. 10. 23", src=[6])
NORTHV(1, [LOCK("vienna", 0.1), LOCK("buda", 0.1)], date="1456")
NORTHV(3, [LOCK("buda", 0, "부다"), badge("buda", "큰아들 라슬로 처형", "#111", on="처형합니다", dy=80)], date="1457. 3", src=[5, 12])
NORTHV(2, [LOCK("buda", 0, "부다"), dash_b(TO_VIENNA, on="달아납니다"), LOCK("vienna", 0.1), badge([15.4, 48.35], "프라하로", "#111", on="프라하에서", dy=-20)], date="1457", src=[12])
A(3, "boy_king", "열네 살의 왕", "마차시 · 1458년", date="1458년 1월", src=[12])
A(2, "bell_tower", "낮 12시의 종", src=[10, 11])
sc(2, doc("종을 울리라는 교황의 명령", ["1456년 6월 29일 · 싸움 전", "베오그라드를 위해 기도하라는 종", "낮 12시로 정해진 것은 1500년"], "뒤섞임", "교황 칙서 연구 요지"), src=[11])
A(2, "noon_people", "하나로 섞인 이야기", src=[11])
SOUTH(1, [LOCK("const", 0.1), LOCK("belgrade", 0.1), badge("belgrade", "끝내 열지 못한 문", HUN_C, on="끝내", dy=80)], date="1481", src=[1])
MIDV(3, [LOCK("belgrade", 0.1), badge("belgrade", "1521년 · 술레이만", OTT_C, on="천오백이십일년이었죠", dy=80), red_a([[20.2, 44.95], [19.4, 45.6], [18.8, 45.9]], on="헝가리도", w=1.1), LOCK([18.68, 45.99], on="헝가리도", text="모하치 · 1526")], counters=[cnt(65, "년", "성이 더 버틴 시간", on="육십오")], date="1521", src=[1])
sc(1, punch("정말로 대문이었다"))
A(1, "fortress_today", "오늘날의 요새 공원", date="오늘날")
CITY(1, [badge([20.4720, 44.8298], "다뉴브강", "#2f7ab8", 0.3, 0), badge([20.4410, 44.8128], "사바강", "#2f7ab8", 0.5, 0)], date="오늘날")
sc(1, {"type": "endcard", "title": "강가의 성에서 쓰러진 모든 이들을 기억하며", "q": pin("fortress")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))


# ===== 재연 그림 — 실사풍 시네마틱 재연 (Cloudflare FLUX 무료 엔진) =====
# EP17 교훈: 'no flags'류 부정어는 오히려 깃발·십자를 부름 → 'bare spears against a plain empty sky', 'plain undyed cloth'처럼 긍정 묘사로 쓴다
RE = "Cinematic photorealistic historical reenactment, summer 1456 on the Danube river in the Balkans, warm natural light, natural film color, 35mm documentary still, "
PLAIN = ", bare spears against a plain empty sky, plain undyed cloth and simple brown wool clothing"
PEA = "poor fifteenth century peasants and craftsmen in simple brown and grey wool tunics carrying scythes, wooden clubs and flails"
OTM = "fifteenth century Ottoman soldiers in long plain coats, mail shirts and tall pale felt caps or turban helmets"
HUS = "fifteenth century Hungarian soldiers in mail shirts, simple steel helmets and plain dark cloaks"
END = ", people seen from behind or at a distance, calm restrained scene, plain unmarked surfaces, clean image without writing."
AI = {
    "peasant_sortie": RE + "a crowd of " + PEA + " running out through a large gap in a broken stone fortress wall into an open dusty field" + PLAIN + END,
    "fortress_view": RE + "a large medieval stone fortress with many towers on a low hill exactly where two wide rivers meet, high aerial view, green plains on the far banks, clear day" + END,
    "empty_throne": "Cinematic photorealistic still life, 1456, an empty carved wooden royal chair in a quiet gothic stone hall, a cloak left on the armrest, window light with dust in the air, 35mm documentary still, an empty room" + END,
    "old_general": RE + "an old commander with grey hair in worn plate armour and a plain dark cloak standing alone on a rampart looking over a wide river, seen from behind" + END,
    "preaching": RE + "a huge crowd filling a medieval town square listening to a small old friar in a plain brown robe standing on a wooden platform, seen from the back of the crowd" + END,
    "peasant_column": RE + "a very long column of " + PEA + " walking along a dusty country road through green fields, seen from behind" + PLAIN + END,
    "peasant_tools": RE + "close view of rough hands holding a scythe, a wooden club and a leather sling, faces out of frame" + END,
    "giant_gun": RE + "an enormous bronze siege cannon on a heavy timber frame being hauled by many oxen and men along a riverside road, men look small beside it" + END,
    "wall_lookout": RE + "two sentries on a high stone rampart looking out over a plain covered with thousands of pale canvas tents to the horizon" + END,
    "pasha_council": RE + "Ottoman commanders in plain robes and white turbans standing around a table with a drawn river map inside a large tent, one of them pointing at the far river bank, seen from behind" + END,
    "waiting_river": RE + "townspeople and " + HUS + " standing on a river wall at dusk silently looking upstream over a wide river" + END,
    "small_boats": RE + "dozens of small wooden river ferries, rowing boats and flat cargo barges gathered along a reed-covered bank of a wide river, men loading them" + END,
    "sand_boats": RE + "men shovelling sand from a river bank into heavy wooden barges that sit low in the water" + END,
    "ramming": RE + "heavy wooden river barges crashing into a line of oared galleys moored side by side across a wide river, big splashes and broken planks, seen from a distance" + END,
    "burning_ship": RE + "one large wooden river warship on fire drifting on a wide river at evening, small boats pulling away from it, thick smoke" + END,
    "broken_wall": RE + "a breached medieval stone fortress wall with a slope of rubble filling the dry moat in front of it, dust in sunlight, an empty scene" + END,
    "night_message": RE + "night, a messenger kneeling by torchlight before an old commander in a stone courtyard, seen from behind" + END,
    "night_council": RE + "night, several tired commanders standing around a wooden table lit by two candles in a vaulted stone room, heavy silence, seen from behind" + END,
    "wall_fight": RE + "night, defenders with spears and shields holding a high stone rampart by torchlight against men climbing ladders, sparks and smoke, seen from a distance" + END,
    "unknown_soldier": RE + "a plain dented steel helmet and a broken spear lying on the stones of a rampart at first light, an empty quiet scene" + END,
    "tar_bundles": RE + "night, " + HUS + " dipping big bundles of brushwood into steaming barrels of black tar in a fortress courtyard by torchlight" + END,
    "fire_wall": RE + "before dawn, a long wall of bright orange flames filling the whole moat below a stone fortress wall, thick smoke rising, seen from above on the rampart, only fire and stone" + END,
    "dawn_castle": RE + "sunrise over a battered medieval fortress on a hill above a wide river, thin smoke rising, golden light, an empty quiet scene" + END,
    "spill_out": RE + "more and more " + PEA + " climbing over rubble of a broken fortress wall and running into a field, seen from the rampart above" + PLAIN + END,
    "friar_march": RE + "a thin old friar in a plain brown robe walking in front of a large crowd of " + PEA + " across a dusty field, seen from behind" + PLAIN + END,
    "hunyadi_wall": RE + "an old commander in plate armour leaning on a rampart and looking down at a battlefield full of dust, seen from behind" + END,
    "cavalry_gate": RE + HUS + " on horseback galloping out of a large stone fortress gate into a dusty field, seen from the side at a distance" + PLAIN + END,
    "sultan_fights": RE + "a young Ottoman ruler in gilded mail and a large white turban on a dark horse drawing a curved sword among his guards in a dusty camp, seen from behind" + END,
    "empty_camp": RE + "early morning, an abandoned army camp with many empty pale tents, scattered carts and huge bronze cannons left behind, an empty quiet scene" + END,
    "wagon_retreat": RE + "night, a long line of ox wagons covered with canvas moving along a dark road by a few lanterns, seen from a distance" + END,
    "sultan_wagon": RE + "inside a covered wooden wagon at night, a wounded young ruler in a white turban lying on cushions under a blanket, one lantern, two attendants beside him, seen from behind" + END,
    "fortress_today": "Photorealistic documentary still, present day, people strolling along a grassy hilltop park beside old pale stone fortress walls above the meeting point of two wide rivers, warm sunset light, seen from behind" + END,
    "boy_king": "Cinematic photorealistic historical reenactment, January 1458, a fourteen year old boy in a rich dark cloak riding a horse through a snowy medieval city street lined with a cheering crowd, seen from behind, 35mm documentary still" + END,
    "bell_tower": "Cinematic photorealistic still, a large old bronze bell swinging inside a stone bell tower with midday sunlight coming through the arches, rooftops of an old European town below, 35mm documentary still" + END,
    "noon_people": "Cinematic photorealistic historical reenactment, late fifteenth century, farmers in a wheat field stopping work and standing still at midday, a village with a stone tower far away, seen from behind, 35mm documentary still" + END,
    # 썸네일 배경: 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright daylight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: siege of Belgrade 1456. High aerial angle: a big white stone medieval fortress with towers on a hill where two wide blue rivers meet, a huge Ottoman army with hundreds of pale tents and a long row of giant bronze cannons firing at the broken fortress wall. Clean image, plain unmarked cloth.",
    "thumb_bg2": "Epic historical war illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a row of giant bronze Ottoman siege cannons in the foreground seen from behind with gunners in white turbans, firing smoke at a tall white stone fortress with a big breach in its wall on a hill beside a wide blue river, blue sky. Clean image, plain unmarked cloth.",
    "thumb_bg3": "Epic historical war illustration, bright afternoon light, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: hundreds of medieval peasants in brown wool clothes with scythes and wooden clubs charging out of a broken white stone fortress wall toward a camp of pale Ottoman tents and fleeing soldiers, seen from the side, blue sky, dust. Clean image, plain unmarked cloth.",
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
board = {"title": "정복자를 멈춘 성: 베오그라드 포위전", "subtitle": "콘스탄티노플을 무너뜨린 술탄이 강가의 성 하나를 넘지 못한 이유 · 1456년",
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
