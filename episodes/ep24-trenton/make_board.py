# EP24 (한국어 《격전의 세계사》) 트렌턴 전투 (1776) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식 + DocuKit + 승현 eleven_v3 · 롱폼·후킹·말투 표준 · 자막 영구 규칙(sub_max 18 · sub_ideal 14)
# 전장: 델라웨어강(강 윤곽 OSM) · 매콩키 나루 → 버밍엄 → 두 갈래 → 트렌턴 — 옛길·집·양군은 모식
# 색: 대륙군 파랑 · 헤센/영국군 빨강

SUBS_EP = [
    ("천칠백칠십육년 칠월", "1776년 7월"), ("천칠백팔십삼년", "1783년"), ("삼만 명", "3만 명"), ("이만 명", "2만 명"), ("이천팔백 명", "2,800명"), ("삼천 명", "3천 명"),
    ("이천사백 명", "2,400명"), ("천오백 명", "1,500명"), ("천팔백 명", "1,800명"), ("팔백 명", "800명"), ("구백 명", "900명"), ("이백 명", "200명"), ("쉰 명", "50명"), ("여든 명", "80명"), ("스물두 명", "22명"),
    ("팔백 킬로그램", "800kg"), ("십오 킬로미터", "15km"), ("십사 킬로미터", "14km"), ("십이 미터", "12m"), ("열여덟 문", "18문"), ("대포 두 문", "대포 2문"), ("열여덟 살", "18살"), ("마흔네 살", "44살"), ("쉰 살", "50살"), ("열네 살", "14살"),
    ("십이월 이십오일 오후 네 시", "12월 25일 오후 4시"), ("십이월 이십일", "12월 20일"), ("십이월 삼십일", "12월 30일"), ("이십이일에도 이십삼일에도", "22일에도 23일에도"), ("십일월", "11월"),
    ("밤 열한 시", "밤 11시"), ("새벽 세 시", "새벽 3시"), ("새벽 네 시", "새벽 4시"), ("오전 여덟 시", "오전 8시"), ("세 시간", "3시간"), ("한 시가 되고 두 시가", "1시가 되고 2시가"), ("삼십 분", "30분"), ("삼 분", "3분"), ("사십오 분", "45분"),
    ("다섯 달", "5개월"), ("세 개 연대", "3개 연대"), ("열세 식민지", "13개 식민지"), ("십 달러", "10달러"), ("사십 년", "40년"), ("칠십오 년", "75년"), ("육 년", "6년"),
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
    ACTS.append([s for l in body for s in re.split(r"(?<=[.?])(?<!^어\?)\s+", l.strip()) if s])  # "어?"는 뒤 문장과 한 줄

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



def globe(fr, to, route, pins, on=None, dur=4, **kw):
    v = {"type": "globe", "from": fr, "to": to, "route": route, "pins": pins, "dur": dur}
    if on:
        v["on"] = on
    v.update(kw)
    return v


# 사진: 무료 점검(2026-12-27)에서 실제로 받아 확인한 것만
PH = {
    "leutze": ("File:Washington Crossing the Delaware by Emanuel Leutze, MMA-NYC, 1851.jpg", "델라웨어강을 건너는 워싱턴 · 에마누엘 로이체 · 1851년", ("델라웨어강을 건너는 워싱턴", "에마누엘 로이체 · 1851년")),
    "trumbull": ("File:The Capture of the Hessians at Trenton December 26 1776.jpeg", "트렌턴에서 사로잡힌 헤센군 · 존 트럼불 · 1786~1828년", ("트렌턴에서 사로잡힌 헤센군", "존 트럼불 · 1786~1828년")),
    "mcb": ("File:Battle of Trenton by Charles McBarron.jpg", "트렌턴 전투 · 찰스 맥배런 · 1975년", ("트렌턴 전투", "찰스 맥배런 · 1975년")),
    "sully": ("File:1819 Passage OfThe Delaware byThomasSully MFABoston.jpeg", "델라웨어 도하 · 토머스 설리 · 1819년", ("델라웨어 도하", "토머스 설리 · 1819년")),
    "gw": ("File:General George Washington at Trenton by John Trumbull.jpeg", "트렌턴의 워싱턴 · 존 트럼불 · 1792년", ("트렌턴의 워싱턴", "존 트럼불 · 1792년")),
    "knox": ("File:Henry Knox by Peale.jpg", "헨리 녹스 · 찰스 윌슨 필 · 1784년 무렵", ("헨리 녹스", "찰스 윌슨 필 · 1784년 무렵")),
    "corn": ("File:Lord Cornwallis.jpg", "콘월리스 · 토머스 게인즈버러 · 1783년", ("콘월리스", "토머스 게인즈버러 · 1783년")),
    "mercer": ("File:The Death of General Mercer at the Battle of Princeton January 3 1777.jpeg", "프린스턴 전투 · 존 트럼불 · 1789~1831년 무렵", ("프린스턴 전투", "존 트럼불 · 1789~1831년 무렵")),
    "plan": ("File:Plan of the Operations of General Washington, against the Kings Troops in New Jersey, from the 26th. of December, 1776, to the 3d. January, 1777.jpg", "워싱턴군의 작전 지도 · 18세기", ("워싱턴군의 작전 지도", "1776. 12. 26 ~ 1777. 1. 3")),
}

# ===== 좌표 (경도, 위도) — 강은 OSM, 나루·마을은 오늘날 위치, 옛길·집·양군은 개략 =====
P = {
    "ny": [-74.006, 40.712, "뉴욕"], "phila": [-75.165, 39.952, "필라델피아"], "boston": [-71.06, 42.36, "보스턴"], "fortw": [-73.938, 40.852, "워싱턴 요새"],
    "trenton": [-74.7650, 40.2215, "트렌턴"], "mck": [-74.8695, 40.2960, "매콩키 나루"], "birm": [-74.8190, 40.2637, "버밍엄"], "bristol": [-74.852, 40.1007, "브리스틀"], "borden": [-74.712, 40.146, "보든타운"],
    "prince": [-74.659, 40.349, "프린스턴"], "mount": [-74.788, 39.993, "마운트홀리"], "bruns": [-74.452, 40.486, "뉴브런즈윅"], "morris": [-74.481, 40.797, "모리스타운"],
}
US_C, HE_C, OR_C = "#1f5fbf", "#c9242c", "#3f7d4f"
# 상류 강줄기는 public/geo/water.json rivers "Delaware_NE"(Natural Earth)
ASS = [[-74.7698, 40.2168], [-74.766, 40.2176], [-74.762, 40.2184], [-74.759, 40.2180], [-74.756, 40.2180], [-74.752, 40.2215], [-74.7495, 40.2247], [-74.743, 40.2295], [-74.739, 40.232]]  # 아순핑크 개울 (지형 그림의 골을 읽음)
CREEK = lambda at=0: [dict(line(ASS, at, "#6f93c4"), glow=False)]
TOP = [-74.7645, 40.2266]
KING = [TOP, [-74.7657, 40.2235], [-74.7666, 40.2205], [-74.7671, 40.2186]]
QUEEN = [TOP, [-74.7640, 40.2235], [-74.7633, 40.2199], [-74.7625, 40.2187]]
SEC = [[-74.7700, 40.2208], [-74.7666, 40.2205], [-74.7633, 40.2199], [-74.7590, 40.2196]]
ROADS = lambda at=0: [dict(line(r, at, "#8a6a45"), glow=False) for r in (KING, QUEEN, SEC)]
BRIDGE = [-74.7625, 40.2184]
ORCH = [-74.7570, 40.2235]
P["bridge"] = BRIDGE + ["개울 다리"]
P["orch"] = ORCH + ["과수원"]
P["top"] = TOP + ["거리 꼭대기"]
P["ralhq"] = [-74.7664, 40.2222, "랄의 숙소"]


def houses():
    """큰길 양쪽의 집 — 개략 (작은 네모)"""
    out = []
    for road, qs in ((KING, (0.22, 0.42, 0.62, 0.82)), (QUEEN, (0.22, 0.42, 0.62, 0.82))):
        for q in qs:
            f = q * (len(road) - 1)
            i = min(int(f), len(road) - 2)
            a, b = road[i], road[i + 1]
            x, y = a[0] + (b[0] - a[0]) * (f - i), a[1] + (b[1] - a[1]) * (f - i)
            for sd in (-1, 1):
                cx = x + sd * 0.00062
                out.append([[cx - 0.00030, y - 0.00042], [cx + 0.00030, y - 0.00042], [cx + 0.00030, y + 0.00042], [cx - 0.00030, y + 0.00042]])
    return [dict(zone([[round(c, 5) for c in p] for p in h], None, 0, None, "#6d5a49"), op=0.8) for h in out]


HOUSES = houses()
# 행군로 (개략)
R_ALL = [[-74.8670, 40.2968], [-74.8520, 40.3010], [-74.8385, 40.3040], [-74.8370, 40.2900], [-74.8290, 40.2760], [-74.8190, 40.2637]]
R_UP = [[-74.8190, 40.2637], [-74.8020, 40.2660], [-74.7860, 40.2610], [-74.7760, 40.2470], [-74.7680, 40.2330], [-74.7645, 40.2272]]
R_LOW = [[-74.8190, 40.2637], [-74.8180, 40.2500], [-74.8020, 40.2400], [-74.7850, 40.2300], [-74.7760, 40.2235], [-74.7710, 40.2205]]
C_US = [[-74.8720, 40.2945], [-74.8695, 40.2958], [-74.8668, 40.2972]]
C_EW = [[-74.7790, 40.2080], [-74.7715, 40.2085], [-74.7650, 40.2110]]
C_CA = [[-74.9250, 40.0920], [-74.9130, 40.0730], [-74.8950, 40.0520]]
C_US3 = [[-74.9350, 40.2720], [-74.8950, 40.2850], [-74.8480, 40.3040]]
C_EW3 = [[-74.8250, 40.1880], [-74.7900, 40.2010], [-74.7580, 40.2150]]
BOATS = lambda at=0, **kw: dict({"k": "ships", "pts": [[-74.8716, 40.2966], [-74.8708, 40.2957], [-74.8700, 40.2948], [-74.8692, 40.2939], [-74.8684, 40.2930]], "rot": -35, "color": US_C, "size": 1.15, "at": at}, **kw)
PICKN = [-74.7740, 40.2360]
UPL = lambda at=0, on=None, **kw: PHX([[-74.7690, 40.2281], [-74.7600, 40.2281]], US_C, 1, (4, 4, 4, 4), on, at, px=7, **kw)       # 거리 북쪽의 그린 부대 (남쪽 정면)
LOWL = lambda at=0, on=None, **kw: PHX([[-74.7690, 40.2222], [-74.7690, 40.2192]], US_C, -1, (4, 4, 4), on, at, px=7, **kw)      # 강변 쪽 설리번 부대 (동쪽 정면)
HE3 = lambda at=0, on=None: [PHX([[-74.7660, 40.2213], [-74.7643, 40.2212]], HE_C, -1, (4, 4, 4), on, at, px=7), PHX([[-74.7638, 40.2222], [-74.7620, 40.2221]], HE_C, -1, (4, 4, 4), on, at, px=7), PHX([[-74.7640, 40.2193], [-74.7622, 40.2191]], HE_C, -1, (4, 4, 4), on, at, px=7)]
HEO = lambda at=0, on=None, **kw: PHX([[-74.7600, 40.2236], [-74.7550, 40.2234]], HE_C, -1, (5, 6, 5), on, at, px=8, **kw)       # 과수원의 두 연대
KNY = lambda at=0, on=None: PHX([[-74.7588, 40.2190], [-74.7555, 40.2191]], HE_C, -1, (4, 5, 4), on, at, px=7)                  # 개울가의 크니프하우젠 연대

V = {
    "coast": {"center": [-74.4, 40.7], "span": 11.0}, "jersey": {"center": [-74.45, 40.50], "span": 2.5}, "three": {"center": [-74.79, 40.185], "span": 0.98}, "march": {"center": [-74.815, 40.248], "span": 0.50},
    "ferry": {"center": [-74.866, 40.2963], "span": 0.078}, "near": {"center": [-74.768, 40.2300], "span": 0.094}, "town": {"center": [-74.7632, 40.2215], "span": 0.052}, "after": {"center": [-74.70, 40.275], "span": 0.78},
}
LAND = {"home": ["840", "124"], "foreign": []}
LEG_W = [{"icon": "ally", "text": "대륙군(미국)", "color": US_C}, {"icon": "enemy", "text": "영국군·헤센군", "color": HE_C}]
LEG_T = [{"icon": "ally", "text": "대륙군(미국)", "color": US_C}, {"icon": "enemy", "text": "헤센군", "color": HE_C}, {"icon": "line", "text": "길·집·양군은 개략", "color": "#8a6a45"}]


def mv(view, base, leg, scale, dem=False, tilt=0):
    def f(n, items, flight=None, vil=True, **kw):
        vis = {k: kw.pop(k) for k in ("counters", "tone", "stamp", "hud", "flightDur", "snow", "temp") if k in kw}
        if flight:
            vis["flight"] = flight
        sc(n, m(flight[0] if flight else view, view, (base() if vil else []) + items, tilt=tilt, **vis), legend=leg, scale=scale, **kw)
    return f


COAST = mv("coast", lambda: [], LEG_W, "100 km")
JERSEY = mv("jersey", lambda: [], LEG_W, "20 km")
THREE = mv("three", lambda: [], LEG_W, "10 km")
MARCH = mv("march", lambda: [], LEG_W, "5 km")
FERRY = mv("ferry", lambda: [], LEG_T, "500 m", False, 6)
NEAR = mv("near", lambda: CREEK() + ROADS(), LEG_T, "500 m", False, 6)
TOWN = mv("town", lambda: CREEK() + ROADS() + HOUSES, LEG_T, "300 m", False, 6)
AFTER = mv("after", lambda: [], LEG_W, "10 km")
A = lambda n, img, title, sub=None, vis=None, **kw: sc(n, ai(img, lower={"title": title, **({"sub": sub} if sub else {})}, **(vis or {})), label="재연 일러스트", **kw)
PHO = lambda n, key, text=None, on=None, pos="50% 40%", vis=None, my=0.12, **kw: sc(n, ph(key, pos=pos, marks=[mk(text, 0.5, my, on)] if text else None, **(vis or {})), label=plabel(key), **kw)
QUESTION = "왜 하필\n가장 나쁜 밤에\n강을 건넜을까"
SN = {"n": 110, "op": 0.6, "wind": 300, "fall": 280, "haze": 0.05}
NI = {"tone": "night"}
SS = {"snow": SN}
NS = {"tone": "night", "snow": SN}
MID = []

# ===== 제1막 · 콜드 오프닝 (시한폭탄 → 읽지 않은 쪽지 → 질문, 2~4초마다 화면 교체) =====
A(1, "army_vanish", "엿새 뒤 사라질 군대", "델라웨어 강변", hook={"hud": [HUD("엿새", "이 군대에게 남은 시간", "1776년 12월 25일", on="엿새", color=HE_C)]}, src=[2, 3])
A(1, "rag_feet", "누더기를 감은 발", "눈 위의 병사들", src=[1])
FERRY(1, [BOATS(0, sailAt=0, dx=0.0034, dy=0.0018, sailDur=5), badge([-74.8735, 40.2925], "얼음 강", "#111", on="얼음이", dy=0)], tone="night", snow=SN, sfx=SW(0), src=[1, 5])
A(1, "ice_boat", "눈보라 속의 도하", "크리스마스 밤", vis=NI, src=[1, 5])
MARCH(1, [LOCK("trenton", 0), badge([-74.690, 40.2235], "1,500명 가까이", HE_C, on="천오백", dy=0), badge([-74.895, 40.277], "2,400명", US_C, 0, dy=0)], tone="night", src=[3, 4])
A(1, "note_hand", "쪽지 한 장", "크리스마스 밤 · 트렌턴", vis=NI, src=[8, 12])
sc(1, punch("공격이 온다"), src=[12])
A(1, "note_pocket", "읽지 않은 경고", "전해지는 이야기", vis=NI, src=[8, 12])
sc(2, black("적이 술에 취해서 이겼다?", "그들은 취해 있지 않았다"), hook={"neg": {"text": "적이 술에 취해 있었다", "on": "술에", "xOn": "아니"}}, src=[1, 10, 11])
FERRY(1, [BOATS(0)], tone="night", snow=SN, hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "엿새 뒤 사라질 군대", "sub": "트렌턴 전투 · 1776년", "at": 0, "q": pin("leutze")}, flash=True)
next_act()

# ===== 제2막 · 이 게임은 거의 끝났다 =====
A(2, "letter_candle", "비밀 편지", "델라웨어강 서쪽의 진영", vis=NI, chapter={"num": "제2막", "title": "이 게임은 거의 끝났다"}, date="1776. 12. 18", clock="", sfx=SW(0), src=[2])
sc(1, doc("동생에게 보낸 편지", ["이 게임은 거의 끝난 것 같다"], "12월 18일", "워싱턴이 동생에게 보낸 편지"), src=[2])
PHO(2, "gw", "조지 워싱턴", "조지", pos="50% 6%", my=0.72, src=[5])
PHO(1, "sully", "꺼낼 수 없는 말", "꺼낼", pos="60% 25%", my=0.12)
COAST(1, [LOCK("ny", 0.1), LOCK("phila", 0.3)], date="1776. 7")
COAST(2, [dict(zone([[-75.6, 38.6], [-74.2, 39.5], [-73.8, 40.7], [-71.0, 41.3], [-70.0, 43.0], [-72.5, 44.3], [-76.5, 42.0], [-79.0, 40.0], [-78.0, 37.5], [-76.0, 37.0]], None, 0, "식민지는", US_C), op=0.32), badge([-76.6, 41.0], "독립 선언", US_C, on="독립을", dy=0), LOCK("phila", 0)], src=[14])
sc(2, globe([-10, 48], [-68, 42], [[-1.1, 50.8], [-20, 50], [-45, 46], [-63, 43], [-73.9, 40.6]], [{"ll": [-1.1, 50.8], "text": "영국"}, {"ll": [-73.9, 40.6], "text": "뉴욕", "on": "뉴욕으로"}], on="함대를", dur=4, counter={"to": 32000, "unit": "명", "label": "뉴욕으로 온 영국 대군 (약)"}), src=[14])
A(2, "farmer_soldiers", "농부와 가게 주인의 군대", "대륙군", src=[14])
COAST(2, [LOCK("ny", 0), clash([-73.95, 40.75], at=0.2, size=1.1), badge([-72.2, 41.6], "연이은 패배", HE_C, on="지고", dy=0)], date="1776. 8~11", src=[14, 15])
JERSEY(1, [LOCK("fortw", 0.1), clash([-73.938, 40.852], at=0.3, size=1.0)], counters=[cnt(2800, "명", "한꺼번에 붙잡힌 병사", on="이천팔백", fmt="comma")], date="1776. 11. 16", src=[15])
JERSEY(3, [LOCK("ny", 0), blue_a([[-74.02, 40.86], [-74.18, 40.72], [-74.45, 40.49], [-74.66, 40.35], [-74.80, 40.225]], on="남쪽으로", w=1.2), red_a([[-73.95, 40.98], [-74.12, 40.80], [-74.38, 40.55], [-74.60, 40.39]], on="바짝", w=1.2), badge([-75.02, 40.33], "델라웨어강", "#2f5d8a", on="델라웨어강이었습니다", dy=0)], date="1776. 11~12", src=[14])
A(2, "boats_tied", "한 척도 남기지 않은 배", "델라웨어강 서쪽 기슭", src=[5])
JERSEY(1, [badge([-75.02, 40.33], "델라웨어강", "#2f5d8a", 0, dy=0), red_a([[-74.38, 40.55], [-74.55, 40.41], [-74.70, 40.27]], 0, 1.2), mark([-74.79, 40.235], HE_C, text="배가 없다", on="배가")], src=[5])
JERSEY(1, [mark("trenton", HE_C, on="마을마다", text="트렌턴"), mark("prince", HE_C, on="마을마다", text="프린스턴"), mark("bruns", HE_C, on="마을마다", text="뉴브런즈윅")], src=[7, 14])
A(2, "british_warm", "봄이 오면 끝내도 늦지 않다", "느긋한 영국군")
MARCH(1, [badge([-74.905, 40.272], "남은 군대", US_C, 0, dy=0), ring([-74.905, 40.250], 2.2, None, US_C, 0.1), LOCK("trenton", 0)], src=[2])
sc(2, cmp("여름의 워싱턴군", "약 2만 명", "12월에 싸울 수 있는 병사", "3천 명 미만", "blue", "red"), src=[2, 14])
sc(2, punch("진짜 적은 달력", "12월 31일이면 계약이 끝난다"), src=[2, 6])
A(2, "contract_table", "올해 마지막 날까지", "병사들의 계약", src=[2, 6])
A(1, "empty_camp", "스스로 흩어지는 군대", "새해 첫날")
sc(3, doc("의회에 보낸 경고", ["열흘만 더 지나면", "우리 군대는 존재하지 않게 된다"], "12월 20일", "워싱턴이 의회 의장에게 보낸 편지"), date="1776. 12. 20", src=[6])
MARCH(3, [badge([-74.895, 40.277], "대륙군", US_C, 0, dy=0), LOCK("trenton", on="길은")], counters=[cnt(10, "일", "군대가 사라지기까지", at=0.2)], src=[6])
MARCH(1, [LOCK("trenton", 0), blue_a([[-74.905, 40.262], [-74.850, 40.240], [-74.785, 40.225]], 0.1, 1.5)])
sc(1, black("어디를 칠 것인가?"))
next_act()

# ===== 제3막 · 승리 아니면 죽음 =====
MARCH(2, [LOCK("trenton", on="트렌턴이라는")], chapter={"num": "제3막", "title": "승리 아니면 죽음"}, pauseBefore=0.5, date="1776. 12", clock="", sfx=SW(0), src=[7])
TOWN(1, [badge([-74.7690, 40.2243], "큰길 두 개", "#111", on="큰길", dy=0)], src=[7])
A(2, "hessian_line", "헤센에서 온 병사들", "트렌턴 수비대", src=[7, 11])
sc(1, globe([9, 50], [-60, 42], [[9.5, 51.3], [-5, 50], [-35, 48], [-60, 43], [-74.0, 40.6]], [{"ll": [9.5, 51.3], "text": "헤센"}, {"ll": [-74.0, 40.6], "text": "뉴욕"}], on="빌려준", dur=3.4), src=[11])
TOWN(2, HE3(0.1), counters=[cnt(1500, "명", "트렌턴의 헤센군 · 가까이", on="천오백", fmt="comma")], src=[3, 7])
FERRY(2, [blue_a(C_US, on="강을", w=1.3), badge([-74.8800, 40.2985], "크리스마스 밤", US_C, 0, dy=0)], tone="night", src=[4])
THREE(2, [blue_a(C_US3, on="워싱턴의", w=1.4), LOCK("trenton", 0), badge([-75.010, 40.2600], "워싱턴 2,400명", US_C, on="이천사백", dy=0), badge([-74.790, 40.3060], "매콩키 나루", "#111", on="위쪽으로", dy=0)], src=[4, 5])
THREE(2, [LOCK("trenton", 0), blue_a(C_US3, 0, 1.0), blue_a(C_EW3, on="유잉", w=1.3), badge([-74.900, 40.1800], "유잉 800명", US_C, on="유잉", dy=0), badge([-74.655, 40.205], "퇴로 차단", "#111", on="다리를", dy=0)], src=[4, 5])
THREE(1, [LOCK("trenton", 0), blue_a(C_US3, 0, 1.0), blue_a(C_EW3, 0, 1.0), blue_a(C_CA, on="남쪽에서", w=1.4), badge([-75.035, 40.115], "캐드왈라더 1,800명", US_C, on="캐드왈라더의", dy=0), LOCK("borden", on="다른")], src=[4, 5])
THREE(1, [LOCK("trenton", 0), blue_a(C_US3, 0, 1.2), blue_a(C_EW3, 0, 1.2), blue_a(C_CA, 0, 1.2), ring("trenton", 5.5, None, "#ffd400", on="덫이었습니다")], src=[4])
A(1, "dark_river", "문제는 날씨", "델라웨어강", vis=NI)
sc(2, punch("승리 아니면 죽음", "그날 밤의 암호"), src=[4, 5])
PHO(2, "sully", "오늘 지면 내일은 없다", "오늘", pos="60% 25%", my=0.12)
FERRY(1, [swarm([[-74.8960, 40.2890], [-74.8830, 40.2915], [-74.8730, 40.2945]], US_C, 170, 3.2, at=0.1), badge([-74.8830, 40.2965], "2,400명", US_C, 0, dy=0)], date="1776. 12. 25", clock="오후 4시", src=[5])
A(2, "blood_snow", "눈 위의 핏자국", "해진 신발", src=[1])
FERRY(1, [BOATS(0, sailOn="떠납니다", dx=0.0034, dy=0.0018, sailDur=4)], tone="night", clock="저녁 6시 무렵", src=[5])
A(3, "durham_boat", "더럼 보트", "길이 12미터가 넘는 화물선", vis={**NI, "counters": [cnt(12, "m", "배의 길이 · 이상", on="십이")]}, src=[4, 9])
A(3, "marblehead", "마블헤드의 어부들", "글로버 대령의 부대", vis=NI, src=[1, 5])
PHO(2, "knox", "헨리 녹스", "녹스", pos="50% 26%", my=0.12, src=[4, 5])
FERRY(2, [BOATS(0, sailAt=0, dx=0.0034, dy=0.0018, sailDur=7)], tone="night", snow=SN, clock="밤 9시 무렵", src=[1, 4])
A(2, "storm_boat", "강을 덮친 폭풍", "밤 11시 무렵", vis=NS, clock="밤 11시", src=[4])
A(4, "cannon_ferry", "가장 어려운 짐", "무거운 것은 800kg 가까이", vis={**NI, "counters": [cnt(18, "문", "강을 건넌 대포", on="열여덟")]}, src=[4])
A(1, "scared_horses", "겁먹은 말들", "나룻배 위", vis=NS, src=[1])
FERRY(2, [BOATS(0), blue_a(C_US, 0, 1.0), badge([-74.8800, 40.2985], "계획은 자정까지", "#111", on="자정까지", dy=0)], tone="night", snow=SN, clock="자정", src=[1])
FERRY(2, [blue_a(C_US, 0, 1.0), PHX([[-74.8655, 40.3000], [-74.8600, 40.2945]], US_C, -1, (4, 4, 4), "내린", 0, px=8)], tone="night", snow=SN, counters=[cnt(3, "시간", "계획보다 늦은 시간", on="세 시간이나")], date="1776. 12. 26", clock="새벽 3시", src=[3, 5])
THREE(2, [LOCK("trenton", 0), blue_a(C_US3, 0, 1.2), blue_a(C_EW3, 0, 0.8), blue_a(C_CA, 0, 0.8), badge([-74.655, 40.175], "?", "#111", on="두", dy=0), badge([-75.000, 40.112], "?", "#111", on="두", dy=0)], tone="night", snow=SN, src=[3])
THREE(1, [LOCK("trenton", 0), blue_a(C_US3, 0, 1.2), blue_a(C_EW3, 0, 0.8), mark([-74.7715, 40.2085], HE_C, text="얼음에 막힘", on="얼음에")], tone="night", snow=SN, src=[3])
THREE(1, [LOCK("trenton", 0), blue_a(C_US3, 0, 1.2), mark([-74.7715, 40.2085], HE_C, text="실패", at=0), dash_b(C_CA, 0), mark([-74.9130, 40.0850], HE_C, text="되돌아감", on="되돌아갔죠")], tone="night", snow=SN, src=[3, 5])
THREE(2, [LOCK("trenton", 0), blue_a(C_US3, 0, 1.4), mark([-74.7715, 40.2085], HE_C, text="✕", at=0), mark([-74.9130, 40.0850], HE_C, text="✕", at=0), badge([-75.010, 40.2600], "남은 것은 2,400명", US_C, on="이천사백", dy=0)], tone="night", snow=SN, src=[3, 4])
NEAR(1, HE3(0) + [badge([-74.752, 40.2300], "트렌턴의 적은?", "#111", on="트렌턴의", dy=0)], tone="night", snow=SN)
next_act()

# ===== 제4막 · 읽지 않은 쪽지 =====
MID.append(nid())
A(1, "trenton_eve", "크리스마스 저녁의 트렌턴", "작은 강변 마을", vis=NI, chapter={"num": "제4막", "title": "읽지 않은 쪽지"}, pauseBefore=0.5, date="1776. 12. 25", clock="저녁", sfx=SW(0))
A(3, "rall_portrait", "요한 랄 대령", "헤센군 지휘관", src=[8, 13])
JERSEY(2, [LOCK("fortw", 0.1), red_a([[-73.86, 41.02], [-73.90, 40.93], [-73.935, 40.86]], 0.2, 1.2), badge([-74.42, 40.72], "뉴욕에서 이긴 랄의 연대", HE_C, on="용감하기로는", dy=0)], date="1776. 11", clock="", src=[8, 9])
A(3, "rall_window", "총검으로 상대해 주겠다", "진지를 쌓자는 말에", date="1776. 12", clock="", src=[4, 8])
A(2, "drunk_myth", "술에 취한 헤센군?", "널리 퍼진 이야기", vis=NI, src=[10, 11])
sc(2, punch("사실이 아닙니다", "취해 있었다는 증거는 없다", "red"), src=[1, 10, 11])
A(2, "tired_guard", "너무 오래 깨어 있던 병사들", "헤센군 초병", vis=NI, src=[10, 11])
NEAR(1, HE3(0) + [dash_b([[-74.783, 40.2375], [-74.777, 40.2340], [-74.771, 40.2300]], on="민병대가"), dash_b([[-74.745, 40.2360], [-74.751, 40.2320], [-74.756, 40.2290]], on="민병대가"), clash([-74.7705, 40.2295], on="총을", size=0.8), clash([-74.7565, 40.2285], on="총을", size=0.8)], tone="night", src=[10])
sc(1, doc("온 부대가 뛰쳐나간 날", ["12월 22일 · 23일"], "비상", "트렌턴 수비대의 경보 기록 요지"), src=[7])
A(2, "sleep_uniform", "군복을 입은 채로", "총을 곁에 두고", vis=NI, src=[8, 10])
NEAR(2, HE3(0) + [badge([-74.7530, 40.2275], "잠들지 못한 밤들", "#111", on="푹", dy=0)], tone="night", snow=SN)
JERSEY(2, [LOCK("trenton", 0), red_a([[-74.75, 40.25], [-74.60, 40.38], [-74.46, 40.47]], on="병력을", w=1.0), LOCK("bruns", on="병력을"), badge([-74.86, 40.42], "지원 요청", HE_C, on="거듭", dy=0)], tone="night", src=[7, 8])
JERSEY(2, [LOCK("bruns", 0), LOCK("trenton", 0), red_a([[-74.46, 40.47], [-74.60, 40.38], [-74.74, 40.25]], 0.1, 0.9), mark([-74.62, 40.375], HE_C, text="거절", on="차가웠습니다")], tone="night", src=[7])
MARCH(2, [LOCK("trenton", 0), badge([-74.905, 40.272], "워싱턴의 진영", US_C, 0, dy=0), arr([[-74.895, 40.258], [-74.850, 40.240], [-74.785, 40.225]], "#8a5a12", on="첩자가", w=0.9), badge([-74.835, 40.222], "새어 나온 소식", "#8a5a12", on="새어", dy=0)], tone="night", src=[4])
NEAR(2, HE3(0) + [mark(PICKN, HE_C, text="북쪽 초소", on="초소가"), clash(PICKN, on="총소리가", size=1.0)], tone="night", date="1776. 12. 25", clock="저녁", src=[8, 12])
NEAR(2, HE3(0) + [red_a([[-74.7655, 40.2275], [-74.7690, 40.2320], [-74.7730, 40.2352]], on="달려", w=1.2), dash_b([[-74.7760, 40.2370], [-74.7830, 40.2395], [-74.7920, 40.2405]], on="숲속으로"), badge([-74.7850, 40.2310], "이미 사라진 적", US_C, on="사라진", dy=0)], tone="night", snow=SN, src=[8])
A(2, "rall_relief", "이게 그 공격이었구나", "마음을 놓은 대령", vis=NI)
NEAR(1, HE3(0) + [mark(PICKN, HE_C, text="북쪽 초소"), badge([-74.7850, 40.2310], "명령 없이 나온 50명", US_C, on="쉰", dy=0)], tone="night", src=[1, 12])
A(2, "card_game", "카드놀이", "마을 상인의 집", vis=NI, clock="밤", src=[8, 12])
A(2, "farmer_door", "문을 두드린 농부", "영국 편에 선 사람", vis=NS, src=[8, 12])
A(2, "note_hand", "건네진 쪽지", "전해지는 이야기", vis=NI, src=[8, 12])
A(2, "note_pocket", "펴 보지도 않은 쪽지", "랄의 주머니", vis=NI, src=[8, 12])
sc(1, black("판본이 여러 개인 이야기", "어디까지 사실인지는 분명하지 않다"), src=[8, 12])
TOWN(2, HE3(0) + [badge([-74.7560, 40.2262], "대비 없음", HE_C, on="대비도", dy=0)], tone="night", snow=SN)
A(2, "empty_guard", "취소된 새벽 순찰", "눈보라 속의 초소", vis=NS, src=[8])
NEAR(1, HE3(0) + [badge([-74.7530, 40.2275], "가장 안전한 밤?", "#111", on="안전한", dy=0)], tone="night", snow=SN)
MARCH(1, [LOCK("trenton", 0), badge([-74.945, 40.270], "2,400명", US_C, on="이천사백", dy=0), LOCK("mck", 0)], tone="night", snow=SN)
next_act()

# ===== 제5막 · 눈보라를 등지고 =====
MID.append(nid())
MARCH(2, [LOCK("trenton", 0), LOCK("mck", 0), blue_a(R_ALL, on="걷기", w=1.2)], chapter={"num": "제5막", "title": "눈보라를 등지고"}, pauseBefore=0.5, date="1776. 12. 26", clock="새벽 4시", counters=[cnt(14, "km", "트렌턴까지 · 이상", on="십사")], tone="night", snow=SN, sfx=SW(0), src=[1, 3])
A(1, "ice_road", "얼음판이 된 길", "행군하는 병사들", vis=NS, src=[1])
A(3, "two_hats", "겨울이 데려간 두 사람", "행군 중의 휴식", vis=NI, src=[1, 16])
MARCH(2, [LOCK("trenton", 0), blue_a(R_ALL, 0, 1.1), badge([-74.715, 40.285], "날이 밝아 온다", "#8a5a12", on="하늘은", dy=0)], snow=SN, clock="아침 7시 무렵", src=[3])
A(1, "gw_doubt", "계속 가도 될까?", "말 위의 워싱턴", vis=SS)
MARCH(2, [LOCK("trenton", 0, "앞에는 적"), blue_a(R_ALL, 0, 0.9), badge([-74.905, 40.262], "뒤에는 얼음 강", "#2f5d8a", on="얼음", dy=0)], snow=SN)
sc(2, doc("돌아갈 수 없는 이유", ["들키지 않고 물러설 수 없다", "어떻게든 밀고 나가기로 했다"], "12월 27일", "워싱턴이 의회 의장에게 보낸 보고"), src=[3])
MARCH(3, [LOCK("birm", on="둘로"), LOCK("trenton", 0), blue_a(R_ALL, 0, 0.8), blue_a(R_UP, on="윗길을", w=1.3), badge([-74.742, 40.262], "그린 · 워싱턴", US_C, on="그린", dy=0)], snow=SN, src=[3, 12])
MARCH(1, [LOCK("birm", 0), LOCK("trenton", 0), blue_a(R_UP, 0, 0.9), blue_a(R_LOW, on="아랫길로", w=1.3), badge([-74.850, 40.226], "설리번", US_C, on="설리번", dy=0)], snow=SN, src=[3, 12])
A(3, "wet_musket", "젖어 버린 화약", "설리번의 병사들", vis=SS, src=[12])
MARCH(3, [LOCK("trenton", 0), blue_a(R_UP, 0, 1.0), blue_a(R_LOW, 0, 1.0), badge([-74.742, 40.262], "워싱턴", US_C, 0, dy=0), badge([-74.850, 40.226], "총검으로!", US_C, on="총검을", dy=0)], snow=SN, src=[12])
NEAR(1, HE3(0) + [badge([-74.7760, 40.2370], "?", "#111", 0.1, dy=0), blue_a([[-74.7930, 40.2450], [-74.7870, 40.2425], [-74.7820, 40.2400]], 0, 1.1)], snow=SN, src=[1])
NEAR(2, HE3(0) + [blue_a([[-74.788, 40.2425], [-74.780, 40.2390], [-74.7765, 40.2375]], 0, 1.0), badge([-74.7560, 40.2345], "전날 저녁의 50명", US_C, on="병사들이", dy=0), blue_a([[-74.7600, 40.2330], [-74.7680, 40.2350], [-74.7735, 40.2370]], on="아군이었죠", w=0.9)], snow=SN, src=[1])
A(4, "gw_angry", "내 계획을 다 망쳤구나", "크게 화를 낸 워싱턴", vis=SS, src=[12, 17])
A(2, "rall_asleep", "위험은 지나갔다", "잠든 랄", vis=NI)
sc(1, punch("망친 일이 덫이 되다", "랄은 마음을 놓고 있었다"))
NEAR(2, HE3(0) + [badge([-74.7530, 40.2275], "조용한 마을", "#111", on="조용했죠", dy=0), blue_a([[-74.7820, 40.2420], [-74.7760, 40.2375], [-74.7715, 40.2325]], 0.2, 1.2)], snow=SN, clock="오전 8시", src=[3, 9])
A(1, "snow_curtain", "두꺼운 커튼 같은 눈", "트렌턴 북쪽", vis=SS, src=[9])
NEAR(3, HE3(0) + [arr([[-74.7480, 40.2400], [-74.7540, 40.2350], [-74.7600, 40.2300]], "#5a7f9f", on="북동쪽에서", w=1.3), badge([-74.7480, 40.2345], "북동풍", "#3c5f7c", on="북동쪽에서", dy=0), mark(PICKN, HE_C, text="적의 초소", on="초소에서는")], snow=SN, src=[9])
A(1, "officer_door", "문을 연 장교", "마을 북쪽 초소", vis=SS, src=[1, 12])
NEAR(1, HE3(0) + [mark(PICKN, HE_C, text="적의 초소"), swarm([[-74.7900, 40.2445], [-74.7840, 40.2415], [-74.7790, 40.2390]], US_C, 120, 2.4, at=0.1)], snow=SN, src=[1])
A(2, "shapes_snow2", "어? 저게 뭐지?", "초소에서 본 것", vis=SS)
NEAR(3, HE3(0) + [mark(PICKN, HE_C), swarm([[-74.7860, 40.2430], [-74.7780, 40.2385], [-74.7700, 40.2320]], US_C, 170, 2.2, at=0.1), clash(PICKN, on="적이다", size=1.2)], snow=SN, src=[1, 3])
NEAR(2, HE3(0) + [UPL(0), blue_a([[-74.7820, 40.2280], [-74.7760, 40.2235], [-74.7710, 40.2208]], on="반대쪽에서도", w=1.3), clash([-74.7715, 40.2210], on="대포", size=1.0), badge([-74.7530, 40.2275], "3분쯤 차이", "#111", on="거의", dy=0)], snow=SN, sfx=FAR(0.2), src=[9, 12])
TOWN(1, HE3(0) + [LOCK("ralhq", on="랄")], snow=SN, src=[12])
next_act()

# ===== 제6막 · 사십오 분 =====
MID.append(nid())
A(3, "rall_wakes", "무슨 일인가?", "창밖을 내다본 랄", vis=SS, chapter={"num": "제6막", "title": "45분"}, pauseBefore=0.5, clock="오전 8시 무렵", sfx=SW(0), src=[12])
TOWN(1, HE3(0) + [LOCK("ralhq", 0), clash([-74.7655, 40.2246], on="아수라장이었습니다", size=1.0), clash([-74.7640, 40.2243], on="아수라장이었습니다", size=1.0)], snow=SN, src=[12])
A(2, "hessians_rush", "재빨리 뛰쳐나온 병사들", "취한 군대가 아니었다", vis=SS, src=[1, 10])
TOWN(2, [LOCK("top", on="위쪽")] + HE3(0), snow=SN, src=[1])
TOWN(2, HE3(0) + [UPL(0), LOCK("top", 0, "녹스의 대포"), mark([-74.7650, 40.2269], US_C, on="대포들이"), mark([-74.7639, 40.2269], US_C, on="대포들이")], snow=SN, src=[1, 12])
TOWN(1, HE3(0) + [UPL(0), dict(line([TOP, KING[1], KING[2], KING[3]], 0, "#ffb000", on="두 거리가")), dict(line([TOP, QUEEN[1], QUEEN[2], QUEEN[3]], 0, "#ffb000", on="두 거리가"))], snow=SN, sfx=FAR(0.1), src=[1, 12])
A(1, "cannon_street", "볼링장의 끝", "거리를 내려다보는 대포", vis=SS)
A(2, "hessian_confusion", "젖은 화약", "흩어진 대열", vis=SS, src=[12])
TOWN(2, HE3(0) + [UPL(0), mark([-74.7655, 40.2240], HE_C, text="헤센군 대포 2문", on="대포"), clash([-74.7651, 40.2252], on="버텼지만", size=1.0)], snow=SN, src=[1])
A(2, "charge_cannon", "대포를 향해 달리는 장교들", "큰길 한복판", vis=SS, src=[1])
sc(2, doc("앞장선 두 장교", ["윌리엄 워싱턴 · 대위", "제임스 먼로 · 중위"], "돌격", "트렌턴의 부상자 기록 요지"), src=[1])
TOWN(1, HE3(0) + [UPL(0), blue_a([[-74.7647, 40.2262], [-74.7652, 40.2250], [-74.7655, 40.2242]], 0, 1.2), clash([-74.7655, 40.2240], at=0.2, size=1.2), badge([-74.7705, 40.2243], "대포 탈취", US_C, on="빼앗았지만", dy=0)], snow=SN, src=[1])
A(3, "monroe_wound", "목숨을 건진 중위", "18살의 제임스 먼로", vis=SS, src=[1])
PHO(1, "trumbull", "다친 먼로 중위", "젊은이는", pos="0% 60%", src=[1])
TOWN(2, HE3(0) + [UPL(0), LOWL(0), blue_a([[-74.7690, 40.2196], [-74.7665, 40.2188], [-74.7632, 40.2184]], on="설리번의", w=1.2), LOCK("bridge", on="다리를")], snow=SN, src=[3, 12])
TOWN(2, HE3(0) + [UPL(0), LOWL(0), LOCK("bridge", 0, "유잉이 막기로 했던 다리"), dash_r([[-74.7625, 40.2180], [-74.7600, 40.2160], [-74.7560, 40.2145]], on="일찍")], snow=SN, src=[3, 12])
TOWN(1, [UPL(0), LOWL(0), red_a([[-74.7650, 40.2218], [-74.7615, 40.2228], [-74.7585, 40.2234]], on="밀려났습니다", w=1.2), HEO(on="과수원까지"), LOCK("orch", on="과수원까지")], snow=SN, src=[12])
A(4, "rall_counter", "마을을 되찾는다", "다시 거리로 들어간 랄", vis=SS, src=[1, 12])
A(2, "window_shots", "창문 뒤의 총구", "집 안으로 들어간 대륙군", vis=SS, src=[1])
A(1, "rall_falls", "쓰러진 대령", "두 발의 총알", vis=SS, src=[8, 12])
TOWN(2, [HEO(0), UPL(0), PHX([[-74.7535, 40.2250], [-74.7535, 40.2222]], US_C, 1, (4, 4, 4), "포위됩니다", 0, px=7), PHX([[-74.7600, 40.2219], [-74.7555, 40.2217]], US_C, -1, (4, 4, 4), "포위됩니다", 0, px=7), mark("orch", HE_C, text="항복", on="깃발을")], snow=SN, src=[12])
TOWN(1, [HEO(0), UPL(0), LOWL(0), KNY(0), badge([-74.7560, 40.2170], "마지막 연대 항복", HE_C, on="항복했습니다", dy=0)], snow=SN, src=[12])
sc(1, black("45분"), src=[18])
PHO(2, "mcb", "트렌턴의 아침", "스물두", pos="50% 40%", vis={"counters": [cnt(900, "명", "붙잡힌 헤센군 · 가까이", on="구백")]}, date="1776. 12. 26", clock="오전 9시 무렵", src=[1, 3])
sc(2, cmp("싸우다 전사한 대륙군", "기록에 없음", "헤센군 사망", "22명", "blue", "red"), src=[1, 3])
PHO(2, "gw", "영광스러운 날", "영광스러운", pos="50% 6%", my=0.72, src=[12])
A(2, "note_found", "주머니 속의 쪽지", "랄의 숙소", src=[8, 12])
A(2, "note_open", "어젯밤에 읽었다면", "전해지는 말", src=[17])
PHO(3, "trumbull", "랄과 워싱턴", "워싱턴에게", pos="45% 55%", src=[8, 11])
MARCH(1, [mark("trenton", US_C, text="승리", at=0.1)], src=[3])
sc(2, punch("닷새 남았습니다", "계약이 끝나는 날까지"), src=[2, 6])
next_act()

# ===== 제7막 · 북소리와 한 걸음 =====
MARCH(2, [mark("trenton", US_C, at=0), blue_a([[-74.768, 40.228], [-74.815, 40.262], [-74.862, 40.297]], on="강을", w=1.2)], chapter={"num": "제7막", "title": "북소리와 한 걸음"}, pauseBefore=0.5, date="1776. 12. 26", clock="", sfx=SW(0), src=[3, 5])
JERSEY(2, [mark("trenton", US_C, text="승리", at=0), ring("trenton", 28, None, US_C, 0.1), ring("trenton", 60, None, US_C, on="퍼져")], src=[1])
sc(1, black("계약은 하루도 늘지 않았다"), src=[2])
MARCH(2, [blue_a([[-74.862, 40.297], [-74.815, 40.262], [-74.768, 40.228]], on="다시", w=1.2), LOCK("trenton", 0)], date="1776. 12. 30", src=[19, 20])
A(3, "gw_speech", "한 달만 더 남아 주시오", "줄지어 선 연대", src=[19])
A(1, "drummer", "아무도 움직이지 않았다", "북소리", src=[19])
sc(2, doc("하사관의 회고", ["모두 지쳐 있었고", "집과 가족이 그리웠다"], "1832년", "한 하사관의 회고 요지"), src=[19])
A(2, "gw_turns", "말을 돌린 워싱턴", "다시 병사들 앞으로", src=[19])
PHO(2, "gw", "모두 해냈습니다", "해냈습니다", pos="50% 6%", my=0.72, src=[19])
PHO(2, "sully", "한 달만 더", "한 달만", pos="50% 30%", src=[19])
A(2, "one_step", "첫걸음", "침묵을 깬 병사", src=[19])
A(3, "many_step", "따라 나온 사람들", "200명쯤", src=[19])
A(2, "no_paper", "서류는 필요 없다", "고개를 저은 워싱턴", src=[19])
A(2, "winter_graves", "절반쯤이 돌아오지 못했다", "하사관의 회고", src=[19])
sc(4, doc("한 사람에 10달러", ["대가 · 6주 더 복무", "문제 · 군대 금고가 비었다", "돈을 구해 달라는 편지"], "12월 31일", "워싱턴이 로버트 모리스에게 보낸 편지 요지"), src=[20, 21])
FERRY(2, [BOATS(0)], tone="night", snow=SN, hook={"question": {"text": QUESTION, "at": 0.6}}, date="1776. 12. 25", clock="")
sc(2, punch("첫째 · 시간이 없었다", "새해가 오면 싸울 사람이 없다"), src=[6])
FERRY(2, [BOATS(0, sailAt=0, dx=0.0034, dy=0.0018, sailDur=6), badge([-74.8800, 40.2985], "둘째 · 들키지 않는 밤", US_C, on="둘째는", dy=0)], tone="night", snow=SN, src=[4, 9])
NEAR(2, [badge([-74.7530, 40.2275], "작은 마을?", "#111", on="작은", dy=0)])
A(2, "soldiers_smile", "우리도 이길 수 있다", "돌아온 믿음")
A(1, "one_step", "발을 붙잡은 것", "명령이 아니라 믿음")
AFTER(1, [LOCK("trenton", 0, "워싱턴"), LOCK("prince", 0.2)], date="1777. 1. 2", src=[22])
PHO(1, "corn", "콘월리스", "콘월리스", pos="50% 20%", my=0.12, src=[22])
AFTER(1, [mark("trenton", US_C, text="워싱턴"), LOCK("prince", 0), red_a([[-74.645, 40.355], [-74.690, 40.295], [-74.748, 40.238]], 0.1, 1.4), badge([-74.585, 40.285], "늙은 여우를 잡겠다", HE_C, on="늙은", dy=0)], src=[22])
A(1, "campfires", "밤새 타오른 모닥불", "아순핑크 개울가", vis=NI, src=[22])
AFTER(1, [badge([-74.835, 40.195], "모닥불만", "#8a5a12", 0, dy=0), blue_a([[-74.757, 40.212], [-74.690, 40.222], [-74.655, 40.280], [-74.660, 40.338]], on="어둠", w=1.4), LOCK("prince", 0), clash([-74.665, 40.340], on="이깁니다", size=1.1)], tone="night", date="1777. 1. 3", src=[22])
PHO(1, "mercer", "프린스턴 전투", "영국군은", pos="50% 45%", src=[22])
sc(2, doc("그 뒤의 전쟁", ["6년 넘게 이어진 싸움", "1783년 · 영국이 독립을 인정"], "독립", "연표 요지"), date="1783", src=[14])
PHO(3, "leutze", "유명한 그림 속 거짓말", "그림을", pos="50% 40%", my=0.22, date="1851", src=[9])
A(2, "nameless_men", "이름이 남지 않은 사람들", "얼음 강의 병사들", vis=NI, date="1776. 12. 25", src=[9])
A(1, "rag_feet", "엿새만 버티면 집에 갈 수 있던", "이름 없는 병사들")
sc(2, cmp("워싱턴의", "결단", "하늘이 내린", "눈보라", "blue", "red"), date="")
A(2, "river_dawn", "델라웨어강의 새벽", "오늘날 워싱턴 크로싱")
sc(2, {"type": "endcard", "title": "이름 없이 강을 건넌 사람들을 기억하며", "q": pin("leutze")}, tail=1.0)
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


# ===== 그림 프롬프트 (긍정 묘사만 · 막대 문구 금지 — EP17·EP22·EP23 교훈) =====
ERA = "Cinematic photorealistic historical reenactment, year 1776, American Revolutionary War, winter, natural film color, 35mm documentary still, "
AME = "ragged American soldiers in patched worn brown and dark blue wool coats, old blankets over their shoulders and black three-cornered hats, carrying long flintlock muskets"
HES = "Hessian soldiers in dark blue wool coats with red cuffs, white breeches and tall pointed shiny brass caps, carrying long flintlock muskets"
GWA = "a tall general in his forties with grey hair tied back, in a dark blue coat with buff yellow lapels, a long dark blue cloak and a black three-cornered hat"
RAL = "a sturdy fifty year old Hessian colonel with a stern face and white tied hair, in a dark blue coat with red lapels and gold trim"
END = ", authentic late 18th century clothing, calm restrained scene, clean simple background, clean image without any writing or symbols."
AI = {
    "army_vanish": ERA + "a long thin line of " + AME + " standing in falling snow beside a dark icy river at dusk, their figures fading into white mist, seen from the side" + END,
    "rag_feet": ERA + "close low view of the feet of marching soldiers wrapped in torn dirty cloth rags instead of shoes, walking through deep snow, lower legs only" + END,
    "ice_boat": ERA + "night, a long low black wooden cargo boat crowded with standing " + AME + " pushing between large blocks of floating ice on a wide dark river, heavy snow, one lantern" + END,
    "note_hand": ERA + "warm candlelight, close view of a hand holding a small folded blank paper note sealed with red wax, playing cards and a pewter cup on the table behind" + END,
    "note_pocket": ERA + "close view of a hand sliding a small folded paper note into the inner pocket of a dark blue military coat with gold buttons, candlelight" + END,
    "letter_candle": ERA + "night, " + GWA + " sitting alone at a small wooden table writing a letter with a feather quill by one candle, tired face, dark farmhouse room, side view from a distance" + END,
    "farmer_soldiers": ERA + "farmers and shopkeepers in simple linen shirts and brown vests holding hunting muskets, standing in an uneven line on a green field, a barn behind them, summer light" + END,
    "boats_tied": ERA + "dozens of long black wooden cargo boats and small rowing boats tied together along a wooded snowy river bank, a few soldiers guarding them, wide view, grey winter morning" + END,
    "british_warm": ERA + "two cheerful British officers in bright red coats with gold buttons and short powdered hair raising wine glasses beside a warm stone fireplace, friendly smiling faces lit by firelight, wooden paneled room" + END,
    "contract_table": ERA + "an officer in a dark blue coat sitting at a rough outdoor table with a large blank ledger and a feather quill, a line of tired ragged soldiers waiting in the snow" + END,
    "empty_camp": ERA + "a deserted snowy field at sunrise with rows of collapsed empty white canvas tents, a circle of cold black ashes, hundreds of footprints in the snow leading away to the horizon, silence" + END,
    "hessian_line": ERA + "a straight disciplined rank of " + HES + " standing at attention in a snowy village street with wooden houses" + END,
    "dark_river": ERA + "a wide black river at dusk filled with large broken blocks of white floating ice, bare trees on the far bank, dark storm clouds, no people" + END,
    "blood_snow": ERA + "a snowy country road with many footprints and small dark red stains, a torn old leather shoe lying at the side, low angle, no people" + END,
    "durham_boat": ERA + "night, a very long low flat bottomed black wooden river barge with straight sides floating on an icy river, crowded with standing soldiers in black three-cornered hats, two men pushing with long wooden oars, lantern light, side view" + END,
    "marblehead": ERA + "night, weathered fishermen in short blue sailor jackets and knitted wool caps pulling long oars in a wooden boat on an icy river, determined faces, lantern light" + END,
    "storm_boat": ERA + "night, violent snowstorm on a wide dark river, a long black wooden boat full of soldiers tilting among blocks of ice, spray and wind" + END,
    "cannon_ferry": ERA + "night, soldiers straining with ropes to roll a heavy bronze cannon with large wooden wheels onto a flat wooden ferry at a snowy river bank, lanterns" + END,
    "scared_horses": ERA + "night, two frightened brown horses held by soldiers on a flat wooden ferry crossing a dark icy river, snow flying" + END,
    "trenton_eve": ERA + "evening, a quiet small colonial American village with wooden and brick houses, warm light in the windows, snow on the roofs, a wide river beyond, seen from above" + END,
    "rall_portrait": ERA + "portrait from the waist up of " + RAL + ", standing in front of a simple wooden house in winter light, looking to the side" + END,
    "rall_window": ERA + RAL + " laughing and waving his hand dismissively while two worried officers stand beside him in a simple room, daylight from a window" + END,
    "drunk_myth": ERA + "warm candlelit tavern room, " + HES + " laughing around a long table with pewter cups and a roast goose, green pine branches on the wall" + END,
    "tired_guard": ERA + "night, one exhausted Hessian sentry in a dark blue coat and a tall pointed brass cap leaning on his musket in falling snow beside a small wooden guard house" + END,
    "sleep_uniform": ERA + "night, a row of Hessian soldiers sleeping on straw on a wooden floor fully dressed in dark blue coats, muskets lying beside them, one small lantern" + END,
    "rall_relief": ERA + "night, " + RAL + " taking off his gloves in a warm doorway with a relieved smile, snow falling outside" + END,
    "card_game": ERA + "warm candlelight, " + RAL + " playing cards at a round table with two wealthy merchants in brown coats, a fireplace, snow against the dark window" + END,
    "farmer_door": ERA + "night, a farmer in a snow covered brown coat and wide hat knocking on the front door of a large brick house in a snowstorm, light from a window" + END,
    "empty_guard": ERA + "night, a tiny empty wooden sentry box standing alone at the edge of a dark pine forest on a snowy dirt path, heavy falling snow, faint blue moonlight, deep untouched snow" + END,
    "ice_road": ERA + "before dawn, a column of " + AME + " leaning into the wind on an icy country road, pulling a cannon with horses, snow blowing sideways" + END,
    "two_hats": ERA + "two long flintlock muskets left leaning against an old split rail wooden fence beside an empty snowy forest path at dawn, soft blue light, falling snow, quiet and sad" + END,
    "gw_doubt": ERA + GWA + " on a brown horse stopped on a snowy road at grey dawn, looking back over his shoulder with a worried face, soldiers passing by" + END,
    "wet_musket": ERA + "close view of the cold hands of a soldier wiping the wet lock of a long flintlock musket with a cloth, snow on his sleeve" + END,
    "gw_angry": ERA + GWA + " on horseback leaning forward angrily and scolding an officer who stands in the snow with his hat in his hands" + END,
    "rall_asleep": ERA + "dim early morning bedroom, a sturdy fifty year old man with white hair sleeping deeply in a wooden bed, a dark blue military coat hanging on a chair" + END,
    "snow_curtain": ERA + "a small village of wooden houses with chimneys seen as faint grey shapes through thick heavy falling snow, large snowflakes in the foreground, white street, early morning" + END,
    "officer_door": ERA + "a young Hessian officer in a dark blue coat opening the wooden door of a small roadside house and looking out into a white snowstorm, seen from inside" + END,
    "shapes_snow2": ERA + "view over the shoulder of a Hessian soldier in a tall pointed brass cap staring at many dark figures coming out of the blowing snow" + END,
    "rall_wakes": ERA + "a sturdy white haired man in a white nightshirt leaning out of the upper window of a wooden house, shocked face, snow falling, morning" + END,
    "hessians_rush": ERA + HES + " running out of the doors of wooden houses into a snowy street, quickly forming a line, morning light" + END,
    "cannon_street": ERA + "view from behind two bronze cannons with wooden wheels standing at the top of a snowy village street, gunners in dark blue coats beside them, the long straight street with houses stretching below, white smoke" + END,
    "hessian_confusion": ERA + "a confused crowd of " + HES + " in a narrow snowy street full of white gun smoke, trying to dry their muskets" + END,
    "charge_cannon": ERA + "two young officers in dark blue coats and black three-cornered hats with raised swords leading running " + AME + " toward a cannon in a snowy village street, white smoke" + END,
    "monroe_wound": ERA + "a pale very young officer in a plain dark blue wool coat sitting on a wooden chair in a farmhouse, an older doctor in a long brown wool coat and white neck cloth pressing a folded linen cloth on his shoulder, candlelight, calm" + END,
    "rall_counter": ERA + RAL + " on horseback with a raised sword leading a dense rank of " + HES + " forward out of an orchard of bare trees toward a snowy village" + END,
    "window_shots": ERA + "inside a wooden house, two " + AME + " aiming their muskets out of an open window at a snowy street, dry straw on the floor" + END,
    "rall_falls": ERA + "a riderless brown horse with an ornate saddle standing in a snowy village street full of white smoke, a black officer hat lying in the snow" + END,
    "note_found": ERA + "a doctor in a brown coat holding a small folded paper note beside a dark blue military coat with gold trim laid over a chair, simple bedroom, window light" + END,
    "note_open": ERA + "close view of an old hand holding an unfolded blank piece of crumpled paper on a white bed sheet, soft window light" + END,
    "gw_speech": ERA + GWA + " sitting on a white horse speaking to a long straight line of " + AME + " in a snowy field, daylight" + END,
    "drummer": ERA + "a young drummer boy in a brown coat beating a wooden drum in front of a long motionless line of tired soldiers in a snowy field" + END,
    "gw_turns": ERA + GWA + " turning his white horse around in front of a line of soldiers, snowy field, seen from the side" + END,
    "one_step": ERA + "one ragged soldier in a patched brown coat taking a step forward out of a long line of soldiers on the snow, low angle, others watching him" + END,
    "many_step": ERA + "a long line of " + AME + " stepping forward together on a snowy field, determined faces, daylight" + END,
    "no_paper": ERA + GWA + " gently raising his hand to stop an officer who holds a blank ledger and a feather quill, snowy field" + END,
    "winter_graves": ERA + "a row of simple snow covered mounds with plain wooden boards at the edge of a quiet winter forest, soft evening light, no people" + END,
    "soldiers_smile": ERA + "a group of " + AME + " smiling and laughing around a campfire in the snow, one holding a tall pointed brass cap, morning light" + END,
    "campfires": ERA + "night, a long row of bright campfires burning on a snowy hillside behind a creek, only a few men feeding the fires, wide view" + END,
    "nameless_men": ERA + "night, close view of the tired faces of several ordinary soldiers standing close together in a boat, snow on their hats, lantern light" + END,
    "river_dawn": "Cinematic photo, calm winter dawn over a wide quiet river with thin mist and bare trees on both banks, pink sky, no people, clean image without any writing or symbols.",
    # 썸네일 배경: 밝고 선명 · 무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical illustration, year 1776, bright clear winter daylight, blue sky with white clouds, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a long wooden boat crowded with soldiers in bright blue coats and black three-cornered hats in the center, pushing through big white blocks of floating ice on a bright blue river, more boats behind, snowy banks. Clean image, no writing.",
    "thumb_bg2": "Epic historical illustration, year 1776, bright winter daylight, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 shot. Scene: a tall general in a bright blue coat with yellow lapels, a flowing red lined cloak and a black three-cornered hat standing on a snowy river bank in the lower center, a wide bright blue river full of white ice blocks and boats behind him. Clean image, no writing.",
    "thumb_bg3": "Epic historical illustration, year 1776, bright warm light, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 shot. Scene: a surprised officer in a bright blue coat with red lapels and gold trim standing in a snowy village street in the lower center holding a small folded paper note, behind him a crowd of soldiers in blue coats charging through the snow. Clean image, no writing.",
}

# 얼굴이 위쪽에 있는 그림은 위를 살려 자른다 (미리보기에서 머리 잘림 확인)
for _s in S:
    if _s["visual"].get("img") in ("gw_doubt", "gw_angry", "one_step", "contract_table", "rall_portrait", "note_found", "gw_turns", "gw_speech", "no_paper", "rall_relief", "charge_cannon", "many_step", "drummer", "letter_candle"):
        _s["visual"].setdefault("pos", "50% 0%")

used = {s["visual"]["img"] for s in S if s["visual"]["type"] == "ai"}
assert not used - set(AI), used - set(AI)
assert not {k for k in AI if not k.startswith("thumb_")} - used, set(AI) - used

# ===== 검사 =====
co = [s["visual"]["type"] for s in S if s["act"] == 1]
assert all(a != b for a, b in zip(co[1:], co[2:])), co  # 첫 두 장면은 넓은 그림 → 발 클로즈업으로 일부러 이어 붙임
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
         {"id": "march", "from": sid(chap[1]), "to": sid(chap[2] - 1), "volume": 0.16},
         {"id": "analysis", "from": sid(chap[2]), "to": sid(chap[3] - 1), "volume": 0.16},
         {"id": "tension", "from": sid(chap[3]), "to": sid(chap[4] - 1), "volume": 0.16},
         {"id": "drone", "from": sid(chap[4]), "to": sid(chap[5] - 1), "volume": 0.17},
         {"id": "somber", "from": sid(chap[5]), "to": ids[-1], "volume": 0.16}]
(HERE / "photo_pins.json").write_text(json.dumps(PINS, ensure_ascii=False, indent=1), encoding="utf-8")
chars = sum(len(say(l)) for s in S for l in s["lines"])
board = {"title": "엿새 뒤 사라질 군대: 트렌턴 전투", "subtitle": "크리스마스 밤 얼음 강을 건넌 2,400명 · 1776년",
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
