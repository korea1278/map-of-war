# EP22 (한국어 《격전의 세계사》) 나르바 전투 (1700) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식 + DocuKit + 승현 eleven_v3 · 롱폼·후킹·말투 표준 · 자막 영구 규칙(sub_max 18 · sub_ideal 14)
# 전장: 나르바강을 등진 러시아군 반달 진지(바깥 방어선 약 7km) · 서쪽 헤르만스베르크에서 스웨덴군 공격 — 진지·양군·다리는 모식
# 색: 스웨덴 파랑 · 러시아 빨강 · 덴마크/폴란드 갈색 계열
# 새 부품: visual.snow (remotion/Snow.tsx) — 서쪽→동쪽(왼쪽→오른쪽) 눈보라

SUBS_EP = [
    ("천칠백이십일년", "1721년"), ("천칠백삼년", "1703년"), ("천칠백구년", "1709년"), ("천칠백년 이월", "1700년 2월"), ("천칠백년 시월", "1700년 10월"),
    ("삼만 오천 명", "3만 5천 명"), ("만 오천 명", "1만 5천 명"), ("만 명 대", "1만 명 대"), ("스웨덴군 만 명", "스웨덴군 1만 명"), ("병력은 만 명", "병력은 1만 명"),
    ("육백육십칠 명", "667명"), ("천이백여 명", "1,200여 명"), ("팔천에서 구천 명", "8천에서 9천 명"), ("천 명 가까이", "1천 명 가까이"), ("삼천 명", "3천 명"), ("이천 명", "2천 명"), ("육천 명", "6천 명"), ("장군만 열 명", "장군만 10명"),
    ("삼백 문", "300문"), ("백 문이", "100문이"), ("사분의 일", "4분의 1"),
    ("칠 킬로미터", "7km"), ("십일 킬로미터", "11km"), ("이 미터", "2m"), ("백 미터", "100m"),
    ("삼십 분", "30분"), ("십오 분", "15분"), ("네 시간", "4시간"),
    ("칼 십이세", "칼 12세"), ("표트르 일세", "표트르 1세"),
    ("십일월 삼십일", "11월 30일"), ("십일월 이십일", "11월 20일"),
    ("오전 열 시", "오전 10시"), ("오후 두 시", "오후 2시"), ("오후 네 시", "오후 4시"), ("밤 여덟 시에서 열한 시", "밤 8시에서 11시"), ("새벽 두 시", "새벽 2시"),
    ("열여덟 살", "18살"), ("열네 살", "14살"), ("세 배", "3배"), ("두 배", "2배"), ("삼백여 년", "300여 년"), ("로켓 두 발", "로켓 2발"),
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

# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-24)
PH = {
    "karl": ("File:Karl XII 1706.jpg", "칼 12세 · 다비드 폰 크라프트 · 1706년", ("칼 12세", "다비드 폰 크라프트 · 1706년")),
    "peter": ("File:Peter I by Kneller.jpg", "표트르 1세 · 고드프리 넬러 · 1698년", ("표트르 1세", "고드프리 넬러 · 1698년")),
    "kotzebue": ("File:Battle of Narva 1700.JPG", "나르바 전투 · 알렉산더 코체부 · 19세기", ("나르바 전투", "알렉산더 코체부 · 19세기")),
    "ceder": ("File:Narva (Gustaf Cederström) - Nationalmuseum - 18638.tif", "나르바 · 구스타프 세데르스트룀 · 스웨덴 국립미술관", ("나르바", "구스타프 세데르스트룀 · 20세기 초")),
    "stawert": ("File:Narva 1700.png", "나르바 전투 · 다니엘 스타베르트 · 1713년", ("나르바 전투", "다니엘 스타베르트 · 1713년")),
    "take1704": ("File:ZauerveydNA Petr1UsmirDA19.jpg", "1704년 나르바의 표트르 · 자우어바이트 · 1859년", ("나르바의 표트르 · 1704년", "자우어바이트 · 1859년")),
}

# ===== 좌표 (경도, 위도) — 진지·전선·다리는 개략 =====
P = {
    "stockholm": [18.07, 59.33, "스톡홀름"], "copenhagen": [12.57, 55.68, "코펜하겐"], "humle": [12.53, 55.97, "상륙지"], "riga": [24.11, 56.95, "리가"], "holstein": [9.55, 54.4, "홀슈타인"],
    "warsaw": [21.01, 52.23, "바르샤바"], "moscow": [37.62, 55.75, "모스크바"], "narva": [28.19, 59.377, "나르바"], "pernau": [24.50, 58.385, "페르나우"], "karlskrona": [15.59, 56.16, "칼스크로나"],
    "wesen": [26.36, 59.346, "베젠베르크"], "pyha": [27.53, 59.41, "퓌하요기"], "lagena": [27.99, 59.385, "라게나"], "peterburg": [30.31, 59.94, "상트페테르부르크"],
    "poltava": [34.55, 49.59, "폴타바"], "novgorod": [31.27, 58.52, "노브고로드"], "finland": [25.0, 61.0, "핀란드"], "estonia": [25.6, 58.8, "에스토니아"], "livonia": [25.2, 57.45, "라트비아 북부"],
}
GEO = json.loads((HERE / "field.json").read_text())   # 나르바강 물길(지형 그림에서 읽음)·진지 양 끝점
RIVER = GEO["river"]
AN, AS, TOWN = GEO["north"], GEO["south"], GEO["town"]
P["town"] = TOWN + ["나르바 성"]
P["ivan"] = GEO["ivan"] + ["이반고로드"]


def arc(bulge, a=None, b=None, n=28, inset=0.0):
    """남쪽 끝(AS)→북쪽 끝(AN) 서쪽으로 부푼 반달 (3차 베지에)"""
    a, b = a or AS, b or AN
    c1, c2 = [a[0] - bulge, a[1] + 0.004 + inset], [b[0] - bulge, b[1] - 0.004 - inset]
    out = []
    for i in range(n + 1):
        t = i / n
        k = [(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3]
        out.append([round(k[0] * a[0] + k[1] * c1[0] + k[2] * c2[0] + k[3] * b[0], 5), round(k[0] * a[1] + k[1] * c1[1] + k[2] * c2[1] + k[3] * b[1], 5)])
    return out


OUT = arc(GEO["bulge"])
INN = arc(GEO["bulge"] - 0.012, AS, [AN[0] + 0.004, AN[1] - 0.008])
at_ = lambda t: OUT[round(t * (len(OUT) - 1))]
BN, BS = at_(0.60), at_(0.40)              # 뚫린 두 곳 (북쪽 렌셸드 · 남쪽 벨링크)
MIDP = at_(0.5)
HB = [round(MIDP[0] - 0.026, 5), round(MIDP[1] + 0.001, 5)]
P["hermans"] = HB + ["헤르만스베르크"]
BRW, BRE = GEO["bridge"]                   # 다리 서쪽·동쪽 끝
CAMPS = OUT + INN[::-1]
GUARD = [BRW[0] - 0.006, BRW[1] - 0.002]
WEI = [round((at_(0.12)[0] + at_(0.12)[0] + 0.012) / 2, 5), at_(0.12)[1]]
JOALA = [AS[0] - 0.006, AS[1] + 0.001]
off = lambda p, dx, dy=0: [round(p[0] + dx, 5), round(p[1] + dy, 5)]
SWN = [off(HB, 0.004, 0.0015), off(BN, -0.004), BN]
SWS = [off(HB, 0.004, -0.0015), off(BS, -0.004), BS]
ROLLN = [off(BN, 0.004), off(at_(0.72), 0.006), off(at_(0.84), 0.007)]
ROLLS = [off(BS, 0.004), off(at_(0.30), 0.005), off(at_(0.22), 0.005)]
FLEEN = [off(at_(0.70), 0.007), off(at_(0.85), 0.010), BRW]
FLEES = [off(JOALA, -0.004, 0.002), AS, off(AS, 0.012, -0.001)]

V = {
    "europe": {"center": [23.6, 56.0], "span": 38.0}, "baltic": {"center": [20.8, 59.0], "span": 32.0}, "south_e": {"center": [29.5, 50.8], "span": 34.0}, "denmark": {"center": [13.4, 55.8], "span": 9.0},
    "estonia": {"center": [26.5, 58.95], "span": 10.5}, "ingria": {"center": [28.2, 59.55], "span": 9.0}, "road": {"center": [27.3, 59.42], "span": 4.0}, "near": {"center": [28.09, 59.395], "span": 0.95},
    "field": {"center": GEO["center"], "span": GEO["span"]}, "north": {"center": [round((BN[0] + BRE[0]) / 2, 5), round((BN[1] + BRW[1]) / 2, 5)], "span": GEO["span"] * 0.62},
    "breach": {"center": [round(MIDP[0] - 0.004, 5), MIDP[1]], "span": GEO["span"] * 0.55},
}
LAND = {"home": ["752", "578", "246", "233", "428", "440", "643", "616", "276", "208", "112", "804", "203", "703", "348", "040", "528", "056", "498", "642", "undefined"], "foreign": []}
SWE_C, RUS_C, DEN_C, POL_C = "#1f5fbf", "#c9242c", "#8a4b22", "#7a3f8f"
WALL_C = "#6b4a2a"
SWE_LAND = [
    [[11.2, 59.0], [12.6, 56.2], [14.3, 55.4], [16.3, 56.2], [17.0, 58.4], [19.0, 59.8], [17.4, 60.8], [17.6, 61.9], [12.4, 61.9], [12.2, 60.2]],
    [[21.4, 61.9], [21.3, 60.8], [22.9, 59.9], [25.2, 60.2], [28.3, 60.4], [30.4, 60.2], [31.0, 61.9]],
    [[23.5, 59.2], [25.0, 59.5], [28.1, 59.5], [30.2, 59.9], [30.6, 59.2], [28.2, 59.2], [27.5, 58.8], [27.4, 57.6], [26.4, 56.7], [24.2, 56.8], [24.4, 58.2], [23.4, 58.6]],
]
SWEZ = lambda at=0, on=None, op=0.75: [dict(zone(z, None, at, on, SWE_C), op=op) for z in SWE_LAND]
SEA_DEN = [[15.6, 56.1], [13.4, 55.2], [12.75, 55.6], [12.6, 55.95]]
SEA_PER = [[15.6, 56.1], [18.0, 56.4], [20.6, 57.6], [22.0, 57.9], [23.4, 58.0], [24.4, 58.33]]
AUG = [[21.6, 54.2], [22.8, 55.6], [24.0, 56.85]]
DENHOL = [[10.0, 55.6], [9.6, 54.9], [9.55, 54.5]]
RUSN = [[37.6, 55.75], [34.4, 57.0], [31.3, 58.5], [28.5, 59.3]]
WAY1 = [[24.5, 58.385], [25.2, 58.8], [26.0, 59.1], [26.36, 59.346]]
WAY2 = [[26.36, 59.346], [26.9, 59.37], [27.25, 59.39], [27.53, 59.41]]
WAY3 = [[27.53, 59.41], [27.75, 59.39], [27.99, 59.385]]
PET_OUT = [[28.25, 59.37], [29.4, 58.9], [31.27, 58.52]]
SOUTHW = [[28.1, 59.2], [25.2, 57.3], [22.8, 55.2], [21.0, 52.4]]
TOPOL = [[21.0, 52.4], [27.0, 52.6], [31.0, 51.4], [34.4, 49.8]]
TOBEN = [[34.5, 49.6], [32.0, 48.0], [29.6, 46.9]]

LEG_W = [{"icon": "ally", "text": "스웨덴", "color": SWE_C}, {"icon": "enemy", "text": "러시아", "color": RUS_C}, {"icon": "enemy", "text": "덴마크", "color": DEN_C}, {"icon": "enemy", "text": "폴란드·작센", "color": POL_C}]
LEG_R = [{"icon": "ally", "text": "스웨덴군", "color": SWE_C}, {"icon": "enemy", "text": "러시아군", "color": RUS_C}]
LEG_F = LEG_R + [{"icon": "line", "text": "진지·양군 위치는 개략", "color": WALL_C}]

WALLS = lambda at=0, on=None, inn=True: [dict(zone(CAMPS, None, at, on, "#d9b27a"), op=0.40)] + [line(OUT, at, RUS_C, on)] + ([line(INN, at, "#8c5a2b", on)] if inn else [])
RIV = lambda: []
GOL = lambda at=0, on=None, t=None, c=RUS_C: PHX([off(at_(0.68), 0.005), off(at_(0.88), 0.006)], c, -1, (3, 3, 3), on, at, px=6, **({"text": t} if t else {}))
TRU = lambda at=0, on=None, t=None, c=RUS_C: PHX([off(at_(0.42), 0.005), off(at_(0.58), 0.005)], c, -1, (3, 3, 3), on, at, px=6, **({"text": t} if t else {}))
WEID = lambda at=0, on=None, t=None, c=RUS_C: PHX([off(at_(0.10), 0.005), off(at_(0.30), 0.005)], c, -1, (3, 3, 3), on, at, px=6, **({"text": t} if t else {}))
RUS3 = lambda at=0, on=None: [WEID(at, on), TRU(at, on), GOL(at, on)]
COLN = lambda at=0, on=None, run=0, runOn=None: PHX([off(BN, -0.011, -0.0014), off(BN, -0.011, 0.0034)], SWE_C, 1, (7, 7), on, at, run, runOn, px=9)
COLS = lambda at=0, on=None, run=0, runOn=None: PHX([off(BS, -0.011, -0.0034), off(BS, -0.011, 0.0014)], SWE_C, 1, (7, 7), on, at, run, runOn, px=9)
BRIDGE = lambda at=0, on=None, c="#5b3a1c": line([BRW, off([(BRW[0] + BRE[0]) / 2, (BRW[1] + BRE[1]) / 2], 0, 0.0001), BRE], at, c, on)
SNOW = {"n": 210, "op": 0.8}
SNOW_S = {"n": 90, "op": 0.6, "wind": 420, "fall": 260, "haze": 0.05}

def mv(view, base, leg, scale, dem=False, tilt=0):
    def f(n, items, flight=None, vil=True, **kw):
        vis = {k: kw.pop(k) for k in ("counters", "tone", "stamp", "hud", "flightDur", "snow") if k in kw}
        if flight:
            vis["flight"] = flight
        sc(n, m(flight[0] if flight else view, view, (base() if vil else []) + items, tilt=tilt, **({"demSea": True} if dem else {}), **vis), legend=leg, scale=scale, **kw)
    return f


EUROPE = mv("europe", lambda: [], LEG_W, "300 km")
BALTIC = mv("baltic", lambda: [], LEG_W, "200 km")
DEN = mv("denmark", lambda: [], LEG_W, "50 km")
ESTO = mv("estonia", lambda: [], LEG_R, "50 km")
ROAD = mv("road", lambda: [], LEG_R, "20 km")
NEAR = mv("near", lambda: [], LEG_R, "5 km")
INGRIA = mv("ingria", lambda: [], LEG_R, "50 km")
SOUTHE = mv("south_e", lambda: [], LEG_W, "300 km")
FIELD = mv("field", lambda: WALLS(), LEG_F, "1 km", False, 6)
NORTH = mv("north", lambda: WALLS(), LEG_F, "500 m", False, 6)
BREACH = mv("breach", lambda: WALLS(), LEG_F, "500 m", False, 6)
A = lambda n, img, title, sub=None, date=None, vis=None, **kw: sc(n, ai(img, lower={**({"date": date} if date else {}), "title": title, **({"sub": sub} if sub else {})}, **(vis or {})), label="재연 일러스트", **kw)
PHO = lambda n, key, text=None, on=None, pos="50% 40%", vis=None, my=0.12, **kw: sc(n, ph(key, pos=pos, marks=[mk(text, 0.5, my, on)] if text else None, **(vis or {})), label=plabel(key), **kw)
QUESTION = "열여덟 살 왕은 왜\n눈이 그치기를\n기다리지 않았을까"
SN, SS, NI = {"snow": SNOW}, {"snow": SNOW_S}, {"tone": "night"}
WIND = lambda at=0: [{"id": "wind", "at": at, "db": -28}]
MID = []

# ===== 제1막 · 콜드 오프닝 (첫 화면 = 눈보라 속 재연 그림, 날짜는 HUD로만) =====
A(1, "snow_faces", "눈보라를 정면으로 맞는 참호", "러시아군", vis=SN, hook={"hud": [HUD("나르바", "1700년 11월 30일", "오후 2시 무렵", on="러시아군의")]}, sfx=WIND(0), src=[1, 6])
FIELD(2, [COLN(on="스웨덴군"), COLS(on="스웨덴군"), swarm(SWN, SWE_C, 90, 3.0, on="다가오고"), swarm(SWS, SWE_C, 90, 3.0, on="다가오고")] + RUS3(on="참호"), snow=SNOW, hook={"hud": [HUD("1만 명", "눈 속의 스웨덴군", on="스웨덴군"), HUD("3배 이상", "참호 안의 러시아군", color=RUS_C, on="참호")]}, sfx=SW(0), src=[1, 2])
A(1, "hungry_soldiers", "며칠째 굶은 군대", "스웨덴군", vis=SS, src=[2, 6])
FIELD(1, [COLN(0), COLS(0), badge(off(HB, -0.012), "기다리자", "#111", on="기다리자고", dy=0)] + RUS3(), snow=SNOW, src=[1])
PHO(2, "karl", pos="50% 31%", vis={"tag": ""}, hook={"hud": [HUD("18살", "스웨덴 왕 칼 12세", on="열여덟")]}, src=[1, 7])
FIELD(1, [swarm(ROLLN, SWE_C, 90, 1.6, on="세 토막이"), swarm(ROLLS, SWE_C, 90, 1.6, on="세 토막이"), clash(BN, at=0.2, size=1.1), clash(BS, at=0.2, size=1.1)] + RUS3(), snow=SNOW, hook={"hud": [HUD("30분 남짓", "세 토막 난 방어선", color=RUS_C, on="삼십")]}, src=[3, 4])
A(1, "armed_night", "이긴 군대의 밤", "무기를 내려놓지 못하다", vis=SS, src=[3])
sc(2, black("눈보라 덕분에 얻은 행운?", "계획은 눈보다 먼저 있었다"), hook={"neg": {"text": "눈보라 덕분에 얻은 행운", "on": "눈보라", "xOn": "아니"}}, src=[2])
BREACH(1, [COLN(0), COLS(0)] + RUS3(), snow=SNOW, hook={"question": {"text": QUESTION, "at": 0.02}}, src=[1])
sc(1, {"type": "titlecard", "title": "눈보라 속으로 돌격한 왕", "sub": "나르바 전투 · 1700년", "at": 0, "q": pin("kotzebue")}, flash=True)
next_act()

# ===== 제2막 · 소년 왕을 얕본 세 나라 =====
A(1, "three_kings", "지금이 기회다", "세 군주의 밀약", chapter={"num": "제2막", "title": "소년 왕을 얕본 세 나라"}, sfx=SW(0))
BALTIC(1, [badge("copenhagen", "덴마크", DEN_C, on="덴마크와", dy=-60), badge([23.4, 55.8], "폴란드", POL_C, on="폴란드", dy=0), badge([31.0, 57.6], "러시아", RUS_C, on="러시아의", dy=0)], date="1700", clock="", src=[1])
BALTIC(2, SWEZ(on="발트해를") + [LOCK("stockholm", on="스웨덴은"), badge("finland", "핀란드", SWE_C, on="핀란드도", dy=0), badge("estonia", "에스토니아", SWE_C, on="에스토니아도", dy=-20), badge("livonia", "라트비아 북부", SWE_C, on="라트비아", dy=40)], src=[1, 9])
BALTIC(1, SWEZ() + [arr([[13.0, 54.9], [13.3, 55.7]], DEN_C, on="빼앗긴", w=0.8), arr([[23.6, 55.2], [24.6, 56.7]], POL_C, on="빼앗긴", w=0.8), arr([[31.6, 58.6], [29.6, 59.4]], RUS_C, on="되찾고", w=0.8)])
A(2, "boy_king", "열네 살의 왕", "칼 12세", src=[7])
A(2, "crown_snow", "눈밭에 떨어진 왕관", "전해지는 이야기", vis=SS, src=[11])
sc(2, doc("비밀 동맹", ["덴마크", "폴란드 · 작센", "러시아"], "밀약", "세 나라의 반스웨덴 동맹 요지"), src=[1, 9])
BALTIC(1, SWEZ() + [arr(AUG, POL_C, on="리가로", w=1.1), LOCK("riga", on="리가로")], date="1700. 2", src=[2, 5])
BALTIC(2, SWEZ() + [arr(DENHOL, DEN_C, on="홀슈타인을", w=1.0), LOCK("holstein", on="홀슈타인을"), badge("riga", "공격", POL_C, 0, dy=-60), badge([30.6, 58.3], "?", RUS_C, on="세 곳에서", dy=0)], src=[2])
sc(1, punch("소년 왕의 선택은?"), src=[1])
DEN(2, [LOCK("copenhagen", on="심장부터"), blue_a(SEA_DEN, on="영국과", w=1.1), LOCK("humle", on="상륙시킨")], date="1700. 여름", src=[2, 5])
DEN(2, [LOCK("humle", 0), badge([14.2, 56.3], "앞장선 왕", SWE_C, on="앞장섰다는", dy=0), mark("copenhagen", "red", text="덴마크 · 전쟁에서 빠짐", on="평화")], date="1700. 8", src=[2, 5])

BALTIC(1, SWEZ() + [mark("copenhagen", "#777777", text="X 덴마크", on="하나가"), badge([23.4, 55.8], "폴란드", POL_C, 0, dy=0), badge([31.0, 57.6], "러시아", RUS_C, 0, dy=0)], src=[2])
EUROPE(1, [red_a(RUSN, on="세 번째", w=1.1), LOCK("moscow", 0.1)], date="1700. 8~9", src=[1])
PHO(2, "peter", "차르 표트르 1세", "표트르", pos="50% 10%", my=0.70, src=[1])
BALTIC(1, SWEZ() + [LOCK("narva", on="나르바였죠"), arr([[31.6, 58.6], [28.6, 59.3]], RUS_C, on="길목을", w=0.9)], src=[1])
ROAD(1, [LOCK("narva", on="국경에")], src=[1])
FIELD(2, RUS3(on="에워쌉니다") + [LOCK("town", 0.1)], counters=[cnt(35000, "명", "러시아군 · 안팎", on="삼만", fmt="comma")], date="1700. 9~11", src=[1, 4])
FIELD(1, [LOCK("town", 0), ring("town", 0.5, None, SWE_C, on="수비대는")] + RUS3(), counters=[cnt(2000, "명", "스웨덴 수비대 · 못 미침", on="이천", fmt="comma")], src=[1])
A(3, "gift_cannons", "선물로 준 대포", "스웨덴이 보냈다는 300문", src=[2, 10])
BALTIC(2, SWEZ() + [LOCK("narva", 0), LOCK("humle", 0, "칼 12세")])
sc(2, cmp("가지 않으면", "성이 무너진다", "가면", "군대가 무너진다", "red", "blue"), src=[2])
next_act()

# ===== 제3막 · 굶으면서 걸은 일주일 ===== (초반 이탈 방지: 3분대 광고 자리는 넣지 않음)
BALTIC(1, SWEZ() + [blue_a(SEA_PER, on="건넙니다", w=1.1)], pauseBefore=0.5, chapter={"num": "제3막", "title": "굶으면서 걸은 일주일"}, date="1700. 10", sfx=SW(0), src=[2])
A(1, "storm_fleet", "흩어진 함대", "가을 폭풍", src=[2])
ESTO(2, [LOCK("pernau", on="페르나우에")], src=[2])
BALTIC(2, [LOCK("pernau", 0), dash_b([[24.5, 58.38], [24.4, 57.7], [24.15, 57.05]], on="리가로"), LOCK("riga", on="리가로"), mark("riga", "#777777", text="적은 물러남", on="물러간")], src=[2])
ESTO(1, [LOCK("narva", on="나르바였습니다"), LOCK("pernau", 0)])
A(3, "council_rain", "미친 짓이다?", "고개를 젓는 장군들", src=[2])
ESTO(1, [LOCK("narva", 0), badge([26.6, 58.75], "가을비 · 진창길", "#111", on="진창이", dy=0)], src=[2, 6])
ESTO(2, [blue_a(WAY1, on="베젠베르크에", w=1.0), LOCK("wesen", on="베젠베르크에"), blue_a(WAY2, on="동쪽으로", w=1.0)], counters=[cnt(10500, "명", "스웨덴군 · 남짓", on="만 명", fmt="comma")], date="1700. 11", src=[1, 2])
sc(2, punch("진짜 적은 배고픔", "러시아군보다 먼저 만난 상대"), src=[2, 3])
ROAD(1, [LOCK("wesen", 0)] + [mark([26.65 + 0.24 * i, 59.36 + (0.05 if i % 2 else -0.04)], "red", at=0.12 * i) for i in range(5)] + [badge([27.1, 59.24], "불탄 마을 · 사라진 식량", RUS_C, on="불태우고", dy=0)], src=[3])
A(3, "moldy_bread", "곰팡이 핀 빵", "남은 식량", src=[2])
A(2, "mud_march", "진창길의 행군", "비 · 진눈깨비 · 눈", vis=SS, src=[2])
A(3, "king_sleeping", "맨땅에서 잔 왕", "천막도 없이", vis=SS, src=[2])
ROAD(1, [blue_a(WAY1[2:] + WAY2[1:3], 0.1, 0.9), LOCK("wesen", 0)])
ROAD(2, [LOCK("wesen", 0), LOCK("narva", 0), mark([26.75, 59.36], "red", on="세 곳"), badge([26.75, 59.36], "고개 1", RUS_C, on="세 곳", dy=70), mark([27.12, 59.385], "red", on="세 곳"), badge([27.12, 59.385], "고개 2", RUS_C, on="세 곳", dy=150), mark("pyha", "red", on="세 곳"), badge("pyha", "고개 3", RUS_C, on="세 곳", dy=70)], src=[2])
A(1, "narrow_pass", "하나뿐인 길", "늪과 골짜기 사이")
ROAD(1, [LOCK("wesen", 0), blue_a(WAY2, 0.1, 1.0), mark([26.85, 59.37], "#777777", text="비어 있음", on="텅"), mark([27.2, 59.39], "#777777", at=0.6)], src=[2])
ROAD(2, [LOCK("pyha", on="퓌하요기에서"), red_a([[27.95, 59.38], [27.6, 59.405]], on="기병과", w=0.9), badge([27.75, 59.24], "셰레메테프", RUS_C, on="셰레메테프였습니다", dy=0)], src=[1, 2])
sc(1, weapon([{"kind": "cannon", "x": 0.26 + 0.2 * i, "y": 0.64, "w": 300, "at": 0.12 * i} for i in range(3)], title="앞세운 대포", sub="퓌하요기 고개", bg="blueprint"), src=[1])
ROAD(3, [LOCK("pyha", 0), dash_r([[27.6, 59.40], [28.0, 59.30]], on="물러나고"), blue_a(WAY3 + [[28.15, 59.38]], on="열린", w=1.1), LOCK("narva", on="나르바까지")], src=[1, 2])
NEAR(2, [LOCK("lagena", on="라게나에"), LOCK("narva", 0)], counters=[cnt(11, "km", "라게나~나르바 · 약", on="십일")], date="1700. 11. 29", src=[1])
A(2, "signal_gun", "약속된 신호", "라게나의 저녁", vis=NI, src=[1])
NEAR(3, [LOCK("lagena", 0), ring("narva", 2.2, "응답한 포성", "#ffd400", on="포성이"), badge("narva", "아직 살아 있다", SWE_C, on="아직", dy=110)], tone="night", src=[1])
FIELD(2, RUS3() + [badge(off(MIDP, -0.012), "주인이 사라진 군대", RUS_C, on="주인이", dy=0)], tone="night", src=[1])
next_act()

# ===== 제4막 · 사라진 차르와 칠 킬로미터의 함정 =====
MID.append(nid())
ESTO(1, [LOCK("narva", 0), dash_r(PET_OUT, on="떠났습니다")], pauseBefore=0.5, chapter={"num": "제4막", "title": "사라진 차르와 7km의 함정"}, date="1700. 11. 29", clock="밤", tone="night", sfx=SW(0), src=[1, 2])
A(1, "tsar_leaving", "진영을 떠나는 차르", "전투 전날 밤", vis=NI, src=[1])
PHO(3, "peter", "도망이었을까?", "생각은", pos="50% 10%", my=0.70, src=[1])
FIELD(1, RUS3() + [badge(off(MIDP, -0.012), "남겨진 총사령관", RUS_C, on="남기고", dy=0)], tone="night")
A(3, "croy_alone", "드 크루이", "러시아 말을 모르는 총사령관", vis=NI, src=[1, 2])
A(2, "croy_wine", "포도주 한 잔", "떠맡은 군대", src=[1])
sc(1, punch("출근 첫날의 사장", "말도 안 통하는 군대"))
FIELD(2, [LOCK("town", 0.1)] + RUS3(on="치명적인"), date="", clock="")
FIELD(2, [LOCK("town", 0), badge(off(MIDP, 0.026), "안쪽 줄 → 도시", "#8c5a2b", on="안쪽", dy=60), badge(off(at_(0.30), -0.016), "바깥쪽 줄 → 구원군", RUS_C, on="바깥쪽", dy=60)], src=[4, 5])
A(2, "earthworks", "흙벽과 도랑", "러시아군의 진지", src=[2])
FIELD(2, RUS3(0) + [badge(MIDP, "약 7km", RUS_C, on="칠", dy=-90)], counters=[cnt(7, "km", "바깥 방어선 · 약", on="칠")], src=[4])
FIELD(1, [mark(at_(0.06 + 0.11 * i), "red", at=0.1 * i) for i in range(9)] + [badge(off(MIDP, 0.018), "어디나 얇다", "#111", on="얇을", dy=0)], src=[4])
A(1, "thin_line", "길고 얇은 줄", "흩어진 수비병")
BREACH(2, RUS3() + [ring(off(at_(0.36), 0.004), 0.25, "좁은 곳은 100m 미만", "#ffd400", on="백 미터도")], src=[1, 4])
NORTH(1, RUS3() + [BRIDGE(0.1), ring(off(BRW, 0.004), 0.35, "하나뿐인 다리", "#ffd400", on="다리가")], src=[4])
FIELD(3, RUS3() + [LOCK("hermans", on="헤르만스베르크")], date="1700. 11. 30", clock="아침", src=[1, 2])
FIELD(2, RUS3() + [mark(HB, SWE_C, at=0), line([HB, at_(0.12)], 0.1, "#ffd400"), line([HB, at_(0.88)], 0.1, "#ffd400"), badge(off(HB, -0.012), "적의 줄이 너무 길다", SWE_C, 0.2, dy=-80)], src=[2])
FIELD(3, RUS3() + [LOCK("hermans", 0), ring(BN, 0.3, None, "#ffd400", on="두 곳에만"), ring(BS, 0.3, None, "#ffd400", on="두 곳에만"), blue_a(SWN, on="뚫는", w=1.0), blue_a(SWS, on="뚫는", w=1.0)], src=[2, 4])
BREACH(1, RUS3() + [COLN(on="왼쪽은"), COLS(on="오른쪽은"), badge(off(BN, -0.014), "렌셸드", SWE_C, on="렌셸드가", dy=-90), badge(off(BS, -0.014), "벨링크", SWE_C, on="벨링크가", dy=90)], src=[1])
sc(1, cmp("스웨덴군", "1만여 명", "러시아군", "약 3만 5천 명", "blue", "red"), src=[1])
BREACH(1, RUS3() + [COLN(0), COLS(0), ring(BN, 0.3, None, "#ffd400", at=0.2), ring(BS, 0.3, None, "#ffd400", at=0.2), badge(off(MIDP, -0.026), "여기서는 밀리지 않는다", SWE_C, on="결코", dy=0)], src=[4])
FIELD(3, RUS3() + [COLN(on="모습을"), COLS(on="모습을")], clock="오전 10시", src=[1, 2])
FIELD(1, RUS3() + [COLN(0), COLS(0)], counters=[cnt(4, "시간", "마주 선 채", on="네", frm=0)], src=[1])
A(2, "storm_coming", "서쪽에서 밀려온 눈보라", "오후 2시 무렵", sfx=WIND(0), src=[1, 2])
FIELD(1, RUS3() + [COLN(0), COLS(0), badge(off(HB, -0.014), "그치기를 기다리자", "#111", on="기다리자고", dy=0)], snow=SNOW, clock="오후 2시", src=[1])
A(3, "king_snow", "왕의 대답", "눈은 우리 등 뒤에서 분다", vis=SN, src=[2])
next_act()

# ===== 제5막 · 눈 속에서 나타난 군대 =====
MID.append(nid())
BREACH(1, [COLN(0), COLS(0), badge(off(HB, -0.010), "신호 로켓 2발", SWE_C, on="로켓", dy=0)] + RUS3(), pauseBefore=0.5, snow=SNOW, chapter={"num": "제5막", "title": "눈 속에서 나타난 군대"}, sfx=SW(0) + WIND(0.6), src=[3])
BREACH(2, [COLN(0, None, 150, "걸어"), COLS(0, None, 150, "걸어")] + RUS3(), snow=SNOW, src=[3])
A(2, "white_blind", "하얗기만 한 눈앞", "러시아군 참호", vis=SN, src=[6])
A(1, "shapes_in_snow", "저기 뭔가 움직인다", "눈 속의 그림자", vis=SN)
BREACH(3, RUS3() + [swarm(SWN, SWE_C, 130, 1.6, on="장막을"), swarm(SWS, SWE_C, 130, 1.6, on="장막을"), clash(BN, on="나타난", size=1.0), clash(BS, on="나타난", size=1.0)], snow=SNOW, src=[1])
A(2, "fascines", "도랑을 메우는 척탄병", "나뭇가지 묶음", vis=SN, src=[2, 3])
A(2, "bayonet_charge", "한 번 쏘고 곧장", "흙벽 위의 싸움", vis=SN, src=[2, 4])
BREACH(2, RUS3() + [clash(BN, at=0.1, size=1.2), clash(BS, at=0.1, size=1.2)], snow=SNOW, counters=[cnt(15, "분", "돌파까지 · 기록", on="십오"), cnt(30, "분", "돌파까지 · 연구", on="삼십")], sfx=FAR(0.2), src=[1, 3, 4])
sc(1, punch("한 시간도 못 버텼다", "두 달 가까이 판 진지"), src=[1, 4])
FIELD(2, RUS3() + [blue_a(ROLLN, on="북쪽과", w=1.1), blue_a(ROLLS, on="남쪽으로", w=1.1), clash(BN, 0, 0.8), clash(BS, 0, 0.8)], snow=SNOW, src=[1, 4])
FIELD(3, RUS3() + [badge(off(at_(0.80), 0.02), "골로빈", RUS_C, on="골로빈과", dy=-50), badge(off(at_(0.50), 0.022), "트루베츠코이", RUS_C, on="트루베츠코이", dy=0), badge(off(at_(0.18), 0.02), "바이데", RUS_C, on="바이데였죠", dy=60), clash(BN, 0, 0.7), clash(BS, 0, 0.7)], snow=SNOW, src=[1, 4])
PHO(1, "stawert", "소 떼 같았다", "소 떼", pos="50% 50%", src=[2])
A(3, "mutiny", "배신당했다", "무너지는 러시아 진영", vis=SS, src=[1, 2])
A(4, "croy_surrender", "적에게 달려간 총사령관", "드 크루이의 항복", vis=SS, src=[1])
FIELD(3, RUS3() + [red_a(FLEES, on="강물로", w=1.0), badge(off(JOALA, -0.030, 0.002), "셰레메테프의 기병", RUS_C, on="셰레메테프의", dy=0)], snow=SNOW_S, src=[3, 4])
NORTH(1, [BRIDGE(0), swarm(FLEEN, RUS_C, 140, 2.2, on="몰려들었습니다")], snow=SNOW_S, src=[1])
A(2, "bridge_collapse", "하나뿐인 다리", "나르바강", vis=SS, src=[1, 2])
FIELD(1, [line(OUT, 0.1, "#ffd400", on="흙벽이"), badge(off(MIDP, -0.016), "달아날 길을 막은 벽", "#111", on="막는", dy=0)], snow=SNOW_S, src=[5])
A(2, "king_ditch", "진흙 도랑에 빠진 왕", "잃어버린 말과 장화", vis=SS, src=[2])
A(4, "king_horse", "세 번째 말", "승마 연습을 시키는군", vis=SS, src=[2])
NORTH(2, [ring(GUARD, 0.35, "?", RUS_C, on="위험한"), BRIDGE(0)], snow=SNOW_S)
next_act()

# ===== 제6막 · 이긴 군대의 가장 긴 밤 =====
MID.append(nid())
NORTH(2, [blue_a(ROLLN, 0, 1.0), ring(GUARD, 0.3, "버티는 부대", RUS_C, on="않은")], pauseBefore=0.5, chapter={"num": "제6막", "title": "이긴 군대의 가장 긴 밤"}, clock="해 질 무렵", sfx=SW(0), src=[1, 3])
NORTH(2, [ring(GUARD, 0.3, None, RUS_C, 0), badge(GUARD, "프레오브라젠스키 · 세묘놉스키", RUS_C, on="프레오브라젠스키와", dy=-100)], src=[1, 3])
A(4, "wagon_fort", "수레로 쌓은 벽", "러시아 근위대", vis=SS, src=[1, 3])
NORTH(2, [ring(GUARD, 0.3, "수레 벽", RUS_C, 0)] + [blue_a([off(GUARD, -0.018, d), off(GUARD, -0.005, d / 3)], on="공격을", w=0.8) for d in (-0.004, 0.0, 0.004)] + [clash(off(GUARD, -0.005), on="뚫리지", size=0.9)], src=[1, 3])
FIELD(3, [WEID(0.1), ring(WEI, 0.6, "바이데 사단", RUS_C, on="바이데")], counters=[cnt(6000, "명", "남은 병력 · 쯤", on="육천", fmt="comma")], src=[2, 3])
FIELD(1, [WEID(0), red_a([off(at_(0.24), 0.004), off(at_(0.36), 0.006)], on="밀어내기까지", w=0.9), blue_a([off(at_(0.44), 0.006), off(at_(0.37), 0.006)], 0, 0.8)], src=[3])
FIELD(3, [WEID(on="바이데가"), ring(GUARD, 0.35, "근위대", RUS_C, on="근위대가"), badge(off(MIDP, 0.006), "지친 스웨덴군", SWE_C, on="지칠", dy=0)], src=[1, 3])
FIELD(2, [WEID(0), ring(GUARD, 0.35, None, RUS_C, 0), red_a([off(GUARD, -0.004, -0.001), off(at_(0.60), 0.008)], on="동시에", w=1.1), red_a([off(at_(0.28), 0.006), off(at_(0.44), 0.008)], on="동시에", w=1.1), badge(off(MIDP, 0.006), "스웨덴군", SWE_C, 0, dy=0)], src=[2])
FIELD(2, [WEID(0), ring(GUARD, 0.35, None, RUS_C, 0), dash_r([off(GUARD, 0.0, -0.002), off(TOWN, -0.016), WEI], 0.2), mark(off(TOWN, -0.016), "red", text="연락 끊김", on="연락할")], tone="night", clock="저녁", src=[3])
FIELD(2, [WEID(0), ring(GUARD, 0.35, None, RUS_C, 0)], tone="night", clock="오후 4시 무렵", src=[3])
A(3, "night_guard", "무기를 쥔 채 맞은 밤", "스웨덴군", vis={"tone": "night", "snow": SNOW_S}, src=[3])
FIELD(1, [badge(off(MIDP, -0.014), "우리는 몇 명 안 된다", SWE_C, on="걱정을", dy=0), WEID(0), ring(GUARD, 0.35, None, RUS_C, 0)], tone="night")
A(3, "envoy", "먼저 내민 손", "수레 벽에서 온 협상자", vis=NI, src=[3])
sc(1, doc("칼 12세의 답", ["무기를 내려놓으면", "너그럽게 대하겠다"], "협상", "스웨덴 측 기록 요지"), src=[3])
FIELD(3, [mark(GUARD, SWE_C, text="항복 · 밤 8~11시", on="항복을"), mark(WEI, SWE_C, text="항복 · 새벽 2시", on="새벽")], tone="night", clock="밤", src=[3, 6])
sc(2, cmp("이긴 군대", "약 1만 명", "항복한 군대", "훨씬 더 많다", "blue", "red"), src=[1, 3])
A(1, "empty_bread", "먹일 빵이 없다", "텅 빈 보급 수레", vis=SS)
FIELD(2, [badge(off(at_(0.35), 0.026), "장군·장교는 포로", SWE_C, on="장교들만", dy=0), arr([off(MIDP, 0.02), BRW, BRE, off(BRE, 0.02, 0.002)], "#6b6b6b", on="집으로", w=0.9), BRIDGE(0)], clock="", src=[1, 2])
NORTH(1, [BRIDGE(0.1, None, "#777777"), mark(off([(BRW[0] + BRE[0]) / 2, (BRW[1] + BRE[1]) / 2], 0), "red", text="무너진 다리", at=0.2)], tone="night")
A(2, "bridge_repair", "함께 고친 다리", "러시아와 스웨덴의 공병", vis=NI, src=[3, 4])
PHO(2, "ceder", "왕 앞을 지나는 러시아군", "만 오천", pos="50% 45%", date="1700. 12. 1", clock="아침", src=[3])
sc(1, punch("눈이 그친 아침", "누가 누구를 이겼는가"))
next_act()

# ===== 제7막 · 눈보라가 남긴 것 =====
FIELD(1, [LOCK("town", 0)], pauseBefore=0.5, chapter={"num": "제7막", "title": "눈보라가 남긴 것"}, counters=[cnt(667, "명", "스웨덴군 전사", on="육백육십칠"), cnt(1200, "명", "스웨덴군 부상 · 여", on="천이백여", fmt="comma")], date="1700. 12", clock="", sfx=SW(0), src=[1, 2])
FIELD(1, RUS3(), counters=[cnt(9000, "명", "러시아군 피해 · 최대", on="팔천에서", fmt="comma")], src=[1, 5])
A(2, "snow_road", "돌아가는 눈길", "1700년 겨울", vis=SS, src=[5, 12])
sc(1, weapon([{"kind": "cannon", "x": 0.2 + 0.2 * i, "y": 0.64, "w": 270, "at": 0.12 * i} for i in range(4)], title="넘어간 대포", sub="100문이 넘었다", bg="blueprint"), src=[1, 2])
FIELD(2, [COLN(0), COLS(0)] + RUS3(), snow=SNOW, hook={"question": {"text": QUESTION, "at": 0.4}}, date="1700. 11. 30", src=[1])
A(2, "hungry_camp", "첫째 · 기다릴 수 없었다", "먹을 것이 떨어진 군대", vis=SS, src=[2])
FIELD(2, [badge(off(MIDP, 0.030), "약 7km의 얇은 줄", RUS_C, on="칠", dy=0), blue_a(SWN, on="두 곳에서", w=1.0), blue_a(SWS, on="두 곳에서", w=1.0)] + RUS3(), src=[2, 4])
FIELD(2, [COLN(0), COLS(0), badge(off(HB, -0.015), "겨우 1만 명", SWE_C, on="숫자가", dy=0)] + RUS3(), snow=SNOW, src=[1])
FIELD(2, [COLN(0), COLS(0), badge(off(HB, -0.010), "눈 = 가림막", SWE_C, on="가림막이었던", dy=0)] + RUS3(), snow=SNOW, src=[2])
FIELD(1, RUS3() + [badge(off(MIDP, 0.014), "형편없는 군대?", RUS_C, on="형편없는", dy=-90)])
FIELD(2, [WEID(0), ring(GUARD, 0.35, "근위대", RUS_C, on="근위대와"), ring(WEI, 0.6, "바이데 사단", RUS_C, on="바이데의")], src=[1, 3])
PHO(1, "peter", "승자가 다시 쓴 이야기", "개혁을", pos="50% 10%", my=0.70, src=[8])
BALTIC(2, SWEZ() + [LOCK("narva", 0.1)], date="1700. 겨울", src=[1])
EUROPE(2, [blue_a(SOUTHW, on="남쪽으로", w=1.1), LOCK("warsaw", on="폴란드")], date="1701~1706", src=[1])
A(3, "bell_melting", "종을 녹여 만든 대포", "표트르의 러시아", src=[9, 13])
EUROPE(2, [LOCK("moscow", 0.1), badge([33.0, 53.6], "새 대포 300문 이상", RUS_C, 0, dy=0)], date="1701", clip=CLIP("표트르가 돌아본 나르바 · 전해지는 말", "이 불행이 [[게으름을 쫓아내고]]\n밤낮으로 일하게 만들었다", at=0.2, pos="left"), src=[12, 13])
INGRIA(2, [LOCK("peterburg", on="상트페테르부르크입니다"), LOCK("narva", 0)], date="1703", src=[14])
PHO(1, "take1704", "4년 만의 복수", "나르바를", pos="50% 35%", my=0.22, date="1704", src=[1])
SOUTHE(2, [blue_a(TOPOL, on="우크라이나의", w=1.0), red_a([[37.6, 55.75], [36.4, 52.6], [34.8, 50.0]], on="두 왕의", w=1.0), LOCK("poltava", on="폴타바에서"), clash([34.55, 49.59], on="맞붙죠", size=1.1)], date="1709", src=[7, 13])
SOUTHE(1, [LOCK("poltava", 0), dash_b(TOBEN, on="오스만")], src=[7])
EUROPE(1, [badge([27.5, 57.6], "발트해의 새 강자 러시아", RUS_C, on="새 강자는", dy=0)], date="1721", src=[7, 14])
A(2, "melting_snow", "상대를 얕본 대가", "눈 녹은 들판")
A(2, "two_castles", "마주 선 두 요새", "오늘날의 나르바와 이반고로드", src=[1])
sc(2, cmp("그날 이긴", "칼 12세", "지고 달라진", "표트르 1세", "blue", "red"), date="")
A(2, "narva_winter", "나르바의 겨울", "강가의 저녁")
sc(2, {"type": "endcard", "title": "나르바의 눈 속에 잠든 모든 이들을 기억하며", "q": pin("stawert")}, tail=1.0)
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
RE = "Cinematic photorealistic historical reenactment, late autumn 1700 in Estonia, natural film color, 35mm documentary still, "
SWE = "Swedish infantry soldiers in plain dark blue wool coats with yellow cuffs and black tricorne hats, carrying flintlock muskets"
RUS = "Russian soldiers in long plain dark green and brown wool coats and fur-trimmed caps, carrying muskets"
KNG = "a tall slim very young clean-shaven king in a simple plain dark blue wool coat, tall black boots and a black tricorne hat"
TSR = "a very tall man with short dark curly hair and a small moustache in a dark green coat"
END = ", people seen from behind or at a distance, calm restrained scene, bare wooden poles, plain empty sky, clean image without any writing or symbols."
ERA = "Cinematic photorealistic historical reenactment, year 1700, baroque era northern Europe, natural film color, 35mm documentary still, "
SWE2 = "soldiers in long dark blue wool coats and black three-cornered hats with long flintlock muskets"
END2 = ", authentic early 18th century clothing, calm restrained scene, clean simple background, clean image without any writing or symbols."
AI = {
    "snow_faces": RE + RUS + " crouching behind a high earthen rampart, driving snow blowing straight at them, one soldier shielding his eyes with his arm, almost total whiteout beyond the rampart" + END,
    "hungry_soldiers": RE + "a small group of exhausted hungry " + SWE + " resting on frozen muddy ground, hollow cheeks, wet coats dusted with snow, an empty bread sack" + END,
    "armed_night": ERA + "dark winter night, exhausted "+SWE2+" sitting close around a small campfire in deep snow, muskets across their knees, watchful faces lit by firelight, black night behind them" + END2,
    "three_kings": ERA + "dark candlelit palace chamber with heavy curtains, three baroque noblemen in long curled periwigs and embroidered velvet coats leaning together over a large blank map on a table, seen from behind" + END2,
    "boy_king": ERA + "a slender teenage prince in a simple dark blue coat standing alone in front of an ornate empty golden throne in a vast baroque palace hall, soft winter light from tall windows, seen from behind" + END2,
    "crown_snow": RE + "close view of a golden royal crown lying in fresh white snow beside horse hooves, soft falling snow" + END,
    "gift_cannons": RE + "a long row of new iron cannons on wooden carriages standing on a stone harbour quay beside sailing ships, grey northern light" + END,
    "storm_fleet": RE + "a fleet of 17th century wooden sailing ships scattered by a violent autumn storm on a dark grey sea, huge waves, torn plain sails" + END,
    "council_rain": ERA + "heavy autumn rain, three older officers in dark blue coats and black three-cornered hats standing under the eaves of a rough log farmhouse, looking doubtfully at a flooded muddy country track through a forest, seen from behind" + END2,
    "moldy_bread": ERA + "close view of two dirty cold hands holding a broken piece of hard dark rye bread with patches of green mould, worn dark blue wool sleeves, blurred snowy ground" + END2,
    "mud_march": RE + "a long column of " + SWE + " trudging knee-deep through a flooded muddy forest road, sleet falling, seen from behind" + END,
    "king_sleeping": RE + KNG + " asleep on bare frozen ground wrapped in a cloak beside a dying campfire, light snow on the cloak, sleeping soldiers around, seen from a distance" + END,
    "narrow_pass": RE + "a single narrow muddy road crossing a deep wooded ravine between wide frozen marshes, bare birch trees, grey sky, no people" + END,
    "signal_gun": RE + "dusk, two bronze field cannons firing into the dark sky from a snowy field, bright muzzle flash and white smoke, gunners in dark blue coats seen from behind" + END,
    "tsar_leaving": RE + "night, " + TSR + " climbing into a horse-drawn sleigh carriage at the edge of a huge military camp with many campfires, a few attendants with lanterns, seen from behind" + END,
    "croy_alone": ERA + "dusk, an elderly clean-shaven nobleman wearing a long grey curled periwig, a white lace cravat and a red velvet justaucorps coat, standing alone and worried in a snowy military camp of canvas tents" + END2,
    "croy_wine": ERA + "candlelit canvas tent interior, an elderly clean-shaven nobleman wearing a long grey curled periwig and a red velvet coat holding a small glass of red wine with a worried look, a tall man with dark curly hair in a dark green coat standing beside him" + END2,
    "earthworks": RE + "a high long earthen rampart with a deep ditch in front and rows of sharpened wooden stakes crossing a snowy plain, a few sentries on top, low grey light" + END,
    "thin_line": RE + "a very long earthen trench line curving away into the distance across a snowy plain, only a few widely spaced lonely sentries in long coats" + END,
    "storm_coming": RE + "a gigantic dark snow cloud wall rolling over a snowy plain toward rows of tiny soldiers, dramatic sky" + END,
    "king_snow": ERA + "snowstorm, a tall slim young officer in a plain dark blue coat and black three-cornered hat pointing forward with his arm, cloak blown forward by the wind, rows of "+SWE2+" waiting behind him in driving snow, seen from the side" + END2,
    "white_blind": RE + "view from inside a trench over an earthen rampart into a complete white wall of driving snow, silhouettes of two soldiers in fur caps leaning on the rampart" + END,
    "shapes_in_snow": RE + "dark ghostly silhouettes of a wide line of soldiers with tricorne hats and muskets just emerging from a thick white snowstorm" + END,
    "fascines": RE + SWE + " throwing large bundles of brushwood into a deep ditch in front of an earthen rampart, heavy snowstorm, seen from behind" + END,
    "bayonet_charge": RE + SWE + " climbing over an earthen rampart with bayonets in a heavy snowstorm, musket smoke, chaotic motion, seen from behind at a distance" + END,
    "mutiny": RE + "a panicked crowd of " + RUS + " running between wooden huts and tents in a snowy camp, overturned carts, smoke" + END,
    "croy_surrender": RE + "an elderly nobleman in a red velvet coat and grey curled wig on horseback raising his hat toward a group of officers in dark blue coats in the falling snow, seen from a distance" + END,
    "bridge_collapse": ERA + "a long low wooden bridge over a wide icy grey river with its middle section broken and fallen into the water, splintered beams and planks drifting, crowds of soldiers in long coats stopped at the broken edge, winter mist, wide view from the riverbank" + END2,
    "king_ditch": RE + KNG + " without his hat climbing out of a deep muddy ditch, covered with mud, one foot in only a stocking, two soldiers reaching down to help him, falling snow" + END,
    "king_horse": ERA + "falling snow, a slim young officer in a mud-stained dark blue coat and black three-cornered hat climbing onto a brown horse held by a soldier in a dark blue coat and three-cornered hat, gun smoke behind, seen from behind" + END2,
    "wagon_fort": ERA + "winter dusk, a tight barricade of heavy wooden supply wagons pushed together side by side in the snow, soldiers in dark green coats and fur-trimmed caps firing long flintlock muskets from behind the wagons, thick white gun smoke, orange muzzle flashes" + END2,
    "night_guard": RE + "dark snowy night, " + SWE + " standing in a row in the cold with muskets ready, a cavalryman still sitting on his horse, faint fires far away" + END,
    "envoy": ERA + "snowy night, a lone officer in a long dark green coat and black three-cornered hat walking through the snow holding a lantern, dark wagons far behind him, two "+SWE2+" waiting in the foreground seen from behind" + END2,
    "empty_bread": ERA + "close view of an open empty old wooden supply cart standing in the snow, one flat empty burlap sack and a few crumbs on the boards, cold morning light, no people" + END2,
    "bridge_repair": RE + "night, soldiers in dark blue coats and soldiers in long dark green coats working side by side with hammers and planks on a broken wooden bridge over an icy river, torches and lanterns" + END,
    "snow_road": ERA + "a long thin line of exhausted men in long coats walking away on a white snowy track across an endless empty plain, very wide view from far behind, light snowfall" + END2,
    "hungry_camp": ERA + "an empty black iron cooking pot lying on its side in the snow beside cold grey ashes, two tired "+SWE2+" sitting on a log behind it, grey winter morning" + END2,
    "bell_melting": ERA + "inside a dark old brick foundry, a huge bronze church bell hanging on thick ropes above a glowing furnace, craftsmen in leather aprons and linen shirts, sparks, a bronze cannon barrel in the foreground" + END2,
    "melting_snow": RE + "early spring, melting snow on an empty plain with an old earthen rampart, a rusty cannonball in the wet grass, soft sunrise, no people" + END,
    "two_castles": "Cinematic photo, two old medieval stone fortresses facing each other on opposite high banks of a wide calm river, one with a tall white square tower, late afternoon light, clean image without any writing or symbols.",
    "narva_winter": "Cinematic photo, winter evening over a wide river between snowy banks, a tall stone castle tower, soft falling snow, calm, clean image without any writing or symbols.",
    # 썸네일 배경: 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical battle illustration, year 1700, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a young king in a bright blue coat and black three-cornered hat on a galloping white horse in the center, leading a charge of hundreds of running soldiers in bright blue coats with yellow cuffs and black three-cornered hats holding long muskets with bayonets, across white snow toward the viewer, a swirling white snowstorm behind them. Clean image, no writing.",
    "thumb_bg2": "Epic historical battle illustration, bright snowy day, pale blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide high aerial shot. Scene: two compact columns of soldiers in bright blue coats piercing a very long curved red-brown earthen trench line on a white snow plain, a stone fortress town and a wide blue river behind. Bare poles, no writing.",
    "thumb_bg3": "Epic historical illustration, bright cold daylight, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 shot. Scene: seen from behind, a slim young king in a bright blue coat and black tricorne hat standing on a snowy hill, facing an enormous army camp with a long earthen rampart, a stone castle and a wide river in the distance. Bare poles, no writing.",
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
         {"id": "march", "from": sid(chap[1]), "to": sid(chap[2] - 1), "volume": 0.16},
         {"id": "analysis", "from": sid(chap[2]), "to": sid(chap[3] - 1), "volume": 0.16},
         {"id": "tension", "from": sid(chap[3]), "to": sid(chap[4] - 1), "volume": 0.16},
         {"id": "drone", "from": sid(chap[4]), "to": sid(chap[5] - 1), "volume": 0.17},
         {"id": "somber", "from": sid(chap[5]), "to": ids[-1], "volume": 0.16}]
(HERE / "photo_pins.json").write_text(json.dumps(PINS, ensure_ascii=False, indent=1), encoding="utf-8")
chars = sum(len(say(l)) for s in S for l in s["lines"])
# target_sec: 승현 eleven_v3 실측(EP20 7,855자 = 19:33 → 초당 약 6.7자)
board = {"title": "눈보라 속으로 돌격한 왕: 나르바 전투", "subtitle": "세 배의 적에게 걸어 들어간 열여덟 살 왕 · 1700년",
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
