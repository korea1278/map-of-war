# EP23 (한국어 《격전의 세계사》) 로이텐 전투 (1757) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식 + DocuKit + 승현 eleven_v3 · 롱폼·후킹·말투 표준 · 자막 영구 규칙(sub_max 18 · sub_ideal 14)
# 전장: 로이텐(오늘날 루티니아) 들판 · 오스트리아군 남북 약 8km 전열(서쪽 정면) · 프로이센군은 서쪽 언덕 뒤로 남하 → 남쪽 끝 공격 — 언덕·양군은 모식
# 색: 프로이센 파랑 · 오스트리아 빨강 · 언덕 갈색

SUBS_EP = [
    ("천칠백오십칠년", "1757년"), ("천칠백육십삼년", "1763년"), ("삼만여 명", "3만여 명"), ("만 명이 넘는", "1만 명이 넘는"), ("삼만 오천 명", "3만 5천 명"),
    ("오만에서 오만 오천 명", "5만에서 5만 5천 명"), ("육만 오천 명", "6만 5천 명"), ("사만 명", "4만 명"), ("이만 이천 명", "2만 2천 명"), ("만 이천 명", "1만 2천 명"), ("만 칠천 명", "1만 7천 명"),
    ("육천삼백여 명", "6,300여 명"), ("팔만 명분", "8만 명분"), ("칠백 명", "700명"), ("병사는 천 명", "병사는 1천 명"),
    ("장교 다섯 명과 병사 서른세 명", "장교 5명과 병사 33명"), ("예순 발", "60발"), ("백팔십 발", "180발"), ("세 개 대대", "3개 대대"), ("한 개 대대", "1개 대대"), ("오십 걸음", "50걸음"),
    ("이백칠십 킬로미터", "270km"), ("팔 킬로미터", "8km"), ("십칠 년", "17년"), ("마흔다섯", "45살"), ("한 시간 반", "1시간 반"), ("두 시간", "2시간"), ("삼십 분", "30분"), ("열이틀", "12일"),
    ("프리드리히 이세", "프리드리히 2세"), ("십이월 사일", "12월 4일"), ("십이월 오일", "12월 5일"), ("십이월 초", "12월 초"), ("십일월", "11월"), ("이해 유월", "이해 6월"), ("이듬해 시월", "이듬해 10월"),
    ("오전 열한 시", "오전 11시"), ("오후 한 시", "오후 1시"), ("오후 세 시 반", "오후 3시 반"), ("세 배", "3배"), ("두 배", "2배"), ("삼분의 일", "3분의 1"), ("이차 대전", "2차 대전"),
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
    "fritz": ("File:Friedrich Zweite Alt.jpg", "프리드리히 2세 · 안톤 그라프 · 1781년", ("프리드리히 2세", "안톤 그라프 · 1781년")),
    "menzel": ("File:1860 Menzel Ansprache Friedrich des Großen vor der Schlacht bei Leuthen anagoria.JPG", "로이텐 전투 전의 연설 · 아돌프 멘첼 · 1859~1861년(미완성)", ("로이텐 전투 전의 연설", "아돌프 멘첼 · 1859~1861년")),
    "church": ("File:Schlacht von Leuthen.JPG", "로이텐 교회 담장 돌격 · 카를 뢰클링 · 1900년 무렵", ("로이텐 교회 돌격", "카를 뢰클링 · 1900년 무렵")),
    "choral": ("File:Choral von Leuthen.jpg", "로이텐의 찬송가 · 빌헬름 캄프하우젠 · 19세기", ("로이텐의 찬송가", "빌헬름 캄프하우젠 · 19세기")),
    "karl": ("File:Martin van Meytens 007.jpg", "로트링겐 공자 카를 · 마르틴 판 마이텐스 · 1743년", ("로트링겐 공자 카를", "마르틴 판 마이텐스 · 1743년")),
    "daun": ("File:Leopold Joseph Graf Daun.jpg", "레오폴트 다운 원수 · 18세기", ("다운 원수", "마르틴 판 마이텐스 화파 · 18세기")),
    "maria": ("File:Keizerin Maria Theresia geschilderd door Martin van Meytens, 1752-53.jpg", "마리아 테레지아 · 마르틴 판 마이텐스 · 1752~1753년", ("마리아 테레지아", "마르틴 판 마이텐스 · 1752~1753년")),
}

# ===== 좌표 (경도, 위도) — 마을은 오늘날 위치, 언덕·전선은 개략 =====
P = {
    "berlin": [13.40, 52.52, "베를린"], "vienna": [16.37, 48.21, "빈"], "breslau": [17.033, 51.11, "브레슬라우"], "schweid": [16.489, 50.845, "슈바이트니츠"], "kolin": [15.20, 50.03, "콜린"],
    "rossbach": [11.93, 51.27, "로스바흐"], "parch": [16.365, 51.274, "파르히비츠"], "neumarkt": [16.594, 51.164, "노이마르크트"], "leuthen": [16.782, 51.135, "로이텐"], "liegnitz": [16.16, 51.21, "리그니츠"],
    "lissa": [16.866, 51.146, "리사"], "borne": [16.712, 51.152, "보르네"], "frobel": [16.779, 51.156, "프로벨비츠"], "nippern": [16.797, 51.184, "니페른"], "sag": [16.784, 51.1135, "자크쉬츠"],
    "lobetinz": [16.744, 51.113, "로베틴츠"], "hochkirch": [14.57, 51.149, "호흐키르히"], "dresden": [13.74, 51.05, "드레스덴"],
}


def ell(c, rx, ry, rot=0, n=26):
    """언덕 모양(타원) 다각형 — rx·ry는 경도 도 단위, 위도는 cos 보정"""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        r = math.radians(rot)
        out.append([round(c[0] + x * math.cos(r) - y * math.sin(r), 5), round(c[1] + (x * math.sin(r) + y * math.cos(r)) * 0.627, 5)])
    return out


HILL_C = "#a9743a"
HC = [[16.737, 51.1475], [16.739, 51.1365], [16.744, 51.1250]]   # 슐라이어베르크 · 소피엔베르크 · 바흐베르크 (개략)
HILLS = lambda at=0, on=None, op=0.62: [dict(zone(ell(c, k * 0.0135, k * 0.0088, 80), None, at, on, HILL_C), op=o) for c in HC for k, o in ((1.0, 0.45), (0.55, 0.75))]
VILL_Z = lambda at=0: [dict(zone([[16.7725, 51.1367], [16.7937, 51.1353], [16.7934, 51.1329], [16.7722, 51.1343]], None, at, None, "#6d5a49"), op=0.85)]
WEIS = [[16.7789, 51.0148], [16.7875, 51.0353], [16.7919, 51.0548], [16.7926, 51.0677], [16.8029, 51.0774], [16.8218, 51.085], [16.8201, 51.0979], [16.8321, 51.1173], [16.8321, 51.1302], [16.8441, 51.141], [16.8733, 51.1539], [16.911, 51.1686], [16.9299, 51.1733]]  # 바이스트리츠강 (지형 그림의 물길을 읽음)
RIVW = lambda at=0: [dict(line(WEIS, at, "#6f93ad"), glow=False)]
AUS = [[16.790, 51.1105], [16.787, 51.124], [16.786, 51.137], [16.788, 51.153], [16.800, 51.181]]   # 남→북
PRU_C, AUS_C, RUS_C, FRA_C, SWE_C = "#1f5fbf", "#c9242c", "#3f7d4f", "#7a4fa0", "#b58a1c"
AC = AUS_C
A_S = lambda at=0, on=None, c=AUS_C, **kw: PHX([[16.788, 51.111], [16.786, 51.127]], c, -1, (3, 3, 3, 3), on, at, px=7, **kw)
A_C = lambda at=0, on=None, c=AUS_C, **kw: PHX([[16.786, 51.131], [16.787, 51.149]], c, -1, (3, 3, 3, 3), on, at, px=7, **kw)
A_N = lambda at=0, on=None, c=AUS_C, **kw: PHX([[16.790, 51.158], [16.799, 51.179]], c, -1, (3, 3, 3, 3), on, at, px=7, **kw)
A3 = lambda at=0, on=None: [A_S(at, on), A_C(at, on), A_N(at, on)]
P_W = lambda at=0, on=None, **kw: PHX([[16.700, 51.146], [16.700, 51.158]], PRU_C, 1, (5, 5, 5), on, at, px=8, **kw)     # 보르네의 본대
BAIT = [[16.716, 51.156], [16.742, 51.158], [16.766, 51.161]]
MARCH = [[16.704, 51.150], [16.722, 51.146], [16.724, 51.134], [16.728, 51.121], [16.744, 51.107], [16.764, 51.1015]]
MARCH2 = [[16.699, 51.147], [16.716, 51.142], [16.718, 51.131], [16.722, 51.118], [16.739, 51.103], [16.762, 51.0975]]
RESN = [[16.800, 51.139], [16.808, 51.156], [16.808, 51.176]]
RESS = [[16.808, 51.176], [16.810, 51.156], [16.796, 51.141]]
# 사선 대형: 오른쪽(동쪽) 끝이 먼저, 왼쪽으로 갈수록 뒤로 — 간격은 보이도록 과장
STEPS = [[16.7820 - 0.0062 * i, 51.1050 - 0.00125 * i] for i in range(6)]
ECH = lambda k=6, at=0, on=None, c=PRU_C, dy=0.0, run=0, runOn=None, frm=0: [PHX([[round(x, 5), round(y + dy, 5)], [round(x + 0.0050, 5), round(y + dy, 5)]], c, -1, (4, 4, 4), on, at, run, runOn, px=8) for x, y in STEPS[frm:k]]
PLINE = lambda at=0, on=None, run=0, runOn=None: PHX([[16.765, 51.1265], [16.789, 51.1285]], PRU_C, -1, (4, 4, 4, 4), on, at, run, runOn, px=8)      # 로이텐 남쪽까지 올라온 전선
ALINE = lambda at=0, on=None, c=AUS_C, **kw: PHX([[16.767, 51.1415], [16.795, 51.1400]], c, 1, (6, 7, 7, 6), on, at, px=8, **kw)   # 로이텐 북쪽에 다시 세운 줄
LUC = [[16.790, 51.163], [16.776, 51.157], [16.765, 51.148], [16.761, 51.140]]
DRI0 = [16.7420, 51.1405]
DRI = [[16.744, 51.142], [16.755, 51.147], [16.766, 51.151]]
DRI2 = [[16.744, 51.145], [16.756, 51.154], [16.768, 51.156]]
CHUR = [16.7835, 51.1352]
P["church"] = CHUR + ["로이텐 교회"]
P["butter"] = [16.7625, 51.1345, "대포 언덕"]
P["schon"] = [16.694, 51.153, "정찰 언덕"]

V = {
    "europe": {"center": [16.5, 51.3], "span": 40.0}, "march": {"center": [14.3, 51.0], "span": 11.5}, "silesia": {"center": [16.55, 51.0], "span": 3.6}, "near": {"center": [16.69, 51.195], "span": 1.45},
    "field": {"center": [16.764, 51.1350], "span": 0.335}, "south": {"center": [16.768, 51.1120], "span": 0.165}, "step": {"center": [16.771, 51.1055], "span": 0.105}, "vill": {"center": [16.779, 51.1395], "span": 0.150},
}
LAND = {"home": ["616", "276", "203", "040", "703", "348", "208", "752", "440", "428", "643", "112", "804", "528", "056", "250", "442", "756", "380", "705", "191", "642", "826", "undefined"], "foreign": []}

LEG_W = [{"icon": "ally", "text": "프로이센", "color": PRU_C}, {"icon": "enemy", "text": "오스트리아", "color": AUS_C}]
LEG_F = [{"icon": "ally", "text": "프로이센군", "color": PRU_C}, {"icon": "enemy", "text": "오스트리아군", "color": AUS_C}, {"icon": "line", "text": "언덕·양군 위치는 개략", "color": HILL_C}]


def mv(view, base, leg, scale, dem=False, tilt=0):
    def f(n, items, flight=None, vil=True, **kw):
        vis = {k: kw.pop(k) for k in ("counters", "tone", "stamp", "hud", "flightDur", "snow") if k in kw}
        if flight:
            vis["flight"] = flight
        sc(n, m(flight[0] if flight else view, view, (base() if vil else []) + items, tilt=tilt, **vis), legend=leg, scale=scale, **kw)
    return f


EUROPE = mv("europe", lambda: [], LEG_W, "300 km")
MARCHV = mv("march", lambda: [], LEG_W, "100 km")
SILESIA = mv("silesia", lambda: [], LEG_W, "20 km")
NEAR = mv("near", lambda: RIVW(), LEG_W, "10 km")
FIELD = mv("field", lambda: RIVW() + HILLS() + VILL_Z(), LEG_F, "1 km", False, 6)
SOUTH = mv("south", lambda: HILLS() + VILL_Z(), LEG_F, "500 m", False, 6)
STEP = mv("step", lambda: [], LEG_F, "300 m", False, 6)
VILL = mv("vill", lambda: HILLS() + VILL_Z(), LEG_F, "500 m", False, 6)
A = lambda n, img, title, sub=None, date=None, vis=None, **kw: sc(n, ai(img, lower={**({"date": date} if date else {}), "title": title, **({"sub": sub} if sub else {})}, **(vis or {})), label="재연 일러스트", **kw)
PHO = lambda n, key, text=None, on=None, pos="50% 40%", vis=None, my=0.12, **kw: sc(n, ph(key, pos=pos, marks=[mk(text, 0.5, my, on)] if text else None, **(vis or {})), label=plabel(key), **kw)
QUESTION = "그 많은 군대는\n도대체 어디로\n사라졌을까"
NI = {"tone": "night"}
SNOW_S = {"n": 90, "op": 0.6, "wind": 260, "fall": 260, "haze": 0.04}
SS = {"snow": SNOW_S}
GONE = lambda t="?": badge([16.722, 51.135], t, "#111", 0, dy=0)
MID = []

# ===== 제1막 · 콜드 오프닝 (첫 화면 = 사라지는 군대, 날짜는 HUD로만) =====
A(1, "vanish_field", "언덕 뒤로 사라지는 군대", "로이텐의 겨울 들판", hook={"hud": [HUD("3만여 명", "프로이센군", "1757년 12월 5일", on="삼만여")]}, src=[1, 2])
FIELD(1, A3() + [swarm(MARCH, PRU_C, 150, 3.4, at=0.1), GONE()], sfx=SW(0), src=[1, 3])
A(3, "tower_watch", "우리 친구들이 떠나는군", "오스트리아군 총사령부", src=[2])
FIELD(2, A3() + [dash_b([[16.722, 51.140], [16.706, 51.128], [16.688, 51.120]], on="도망친다고"), badge([16.700, 51.118], "후퇴?", "#111", on="도망친다고", dy=0)], hook={"hud": [HUD("2배 가까이", "오스트리아군의 병력", color=AUS_C, on="두 배에")]}, src=[1, 5])
A(1, "ridge_appear", "다시 나타난 군대", "2시간쯤 뒤", hook={"hud": [HUD("2시간쯤 뒤", "왼쪽 옆구리에 나타나다", on="두 시간쯤")]}, src=[3, 4])
FIELD(1, [A_C(0), A_N(0), swarm([[16.788, 51.112], [16.800, 51.122], [16.820, 51.130]], AUS_C, 110, 1.8, at=0.2), blue_a([[16.768, 51.101], [16.784, 51.111], [16.786, 51.128]], 0.1, 1.2), clash([16.787, 51.118], at=0.3, size=1.1)], hook={"hud": [HUD("1만 명 이상", "포로가 된 오스트리아군", color=AUS_C, on="만 명이")]}, src=[1, 2])
sc(2, black("방심 덕분에 얻은 행운?", "사라지는 것까지 계획이었다"), hook={"neg": {"text": "방심 덕분에 얻은 행운", "on": "행운", "xOn": "아니"}}, src=[4])
FIELD(1, A3() + [GONE()], hook={"question": {"text": QUESTION, "at": 0.02}}, src=[1])
sc(1, {"type": "titlecard", "title": "들판에서 사라진 군대", "sub": "로이텐 전투 · 1757년", "at": 0, "q": pin("church")}, flash=True)
next_act()

# ===== 제2막 · 떠나고 싶으면 오늘 떠나라 =====
PHO(2, "menzel", "떠나도 좋다", "떠나도", pos="50% 45%", chapter={"num": "제2막", "title": "떠나고 싶으면 오늘 떠나라"}, date="1757. 12. 3", clock="", sfx=SW(0), src=[6])
A(2, "tired_king", "지친 왕", "파르히비츠의 진영", src=[6])
PHO(2, "fritz", "프리드리히 2세", "프리드리히", pos="50% 12%", my=0.72, src=[1])
A(4, "officers_listen", "규칙을 어기겠다", "숨죽인 장군들", src=[6, 7])
sc(2, doc("왕의 경고", ["망설인 기병 → 말에서 내린다", "멈칫한 보병 → 깃발과 칼을 뺏는다", "군복 장식도 잘라 낸다"], "엄명", "파르히비츠 연설 요지"), src=[6, 4])
sc(1, punch("죽음보다 무서운 말", "군인의 명예를 건 경고"))
SILESIA(2, [LOCK("parch", 0.1), badge([16.98, 51.30], "빼앗긴 슐레지엔", AUS_C, on="물러설", dy=0), LOCK("breslau", on="물러설")])
EUROPE(2, [LOCK("berlin", 0.1), ring("berlin", 330, "프로이센", PRU_C, on="프로이센은")], date="1757", src=[1])
EUROPE(2, [LOCK("berlin", 0), arr([[15.6, 48.6], [14.9, 50.0], [14.2, 51.4]], AUS_C, on="오스트리아가", w=1.2), badge([16.6, 47.2], "오스트리아", AUS_C, on="오스트리아가", dy=0), arr([[4.8, 49.6], [8.4, 50.8], [11.2, 51.9]], FRA_C, on="프랑스가", w=1.2), badge([4.8, 48.6], "프랑스", FRA_C, on="프랑스가", dy=0),
           arr([[27.0, 54.6], [22.4, 54.2], [17.6, 53.2]], RUS_C, on="러시아가", w=1.2), badge([24.0, 52.3], "러시아", RUS_C, on="러시아가", dy=0), arr([[14.0, 57.6], [13.8, 55.6], [13.6, 53.8]], SWE_C, on="스웨덴이", w=1.0), badge([19.0, 55.3], "스웨덴", SWE_C, on="스웨덴이", dy=0)], src=[1])
A(1, "burning_house", "네 방향에서 난 불", "사방이 적")
SILESIA(2, [dict(zone([[15.35, 51.55], [16.6, 51.72], [17.75, 51.35], [17.7, 50.55], [16.7, 50.45], [15.5, 50.95]], None, 0, "슐레지엔이라는", "#d9a441"), op=0.45), badge([16.6, 51.12], "슐레지엔", "#8a5a12", on="슐레지엔이라는", dy=0), LOCK("breslau", on="기름진")], src=[1])
SILESIA(1, [blue_a([[15.4, 51.72], [16.1, 51.45], [16.9, 51.16]], on="젊은", w=1.2), LOCK("breslau", 0), badge([15.75, 51.18], "1740년", PRU_C, on="십칠", dy=0)], date="1740", src=[1])
PHO(1, "maria", "잊지 못한 땅", "잊지", pos="50% 12%", my=0.72, src=[1])
MARCHV(2, [LOCK("kolin", on="콜린에서"), clash([15.20, 50.03], on="크게", size=1.0), badge([17.3, 50.25], "프리드리히의 패배", AUS_C, on="신화에", dy=0)], date="1757. 6", src=[8])
MARCHV(2, [LOCK("rossbach", on="프랑스와"), blue_a([[13.4, 52.0], [12.7, 51.6], [12.1, 51.32]], 0.1, 1.0), clash([11.93, 51.27], on="무너뜨렸습니다", size=1.0)], counters=[cnt(90, "분", "로스바흐 전투", on="한 시간 반")], date="1757. 11. 5", src=[1])
SILESIA(2, [red_a([[15.6, 50.55], [16.1, 50.72], [16.42, 50.83]], on="오스트리아 대군이", w=1.2), red_a([[16.55, 50.88], [16.8, 51.0], [16.98, 51.08]], on="휩쓸어", w=1.2), LOCK("breslau", 0)], date="1757. 11", src=[1, 4])
SILESIA(2, [LOCK("schweid", on="슈바이트니츠가"), mark("schweid", "red", text="함락", on="떨어지고"), LOCK("breslau", on="브레슬라우를"), clash([17.0, 51.11], on="무너졌죠", size=1.0), badge("breslau", "성문이 열리다", AUS_C, on="성문을", dy=80)], date="1757. 11. 22~25", src=[1, 2, 4])
SILESIA(1, [LOCK("schweid", 0), LOCK("breslau", 0), badge([16.7, 51.32], "슐레지엔의 심장", AUS_C, on="심장이", dy=0)])
A(2, "king_map", "이대로 겨울이 오면", "왕의 계산")
MARCHV(2, [blue_a([[11.95, 51.27], [13.0, 51.32], [14.6, 51.2], [16.3, 51.27]], on="동쪽으로", w=1.2), LOCK("rossbach", 0), LOCK("parch", on="넘는")], counters=[cnt(270, "km", "12일 동안 · 넘게", on="이백칠십")], date="1757. 11 하순", src=[1])
A(1, "long_march", "12일의 강행군", "지친 병사들", src=[1])
NEAR(2, [LOCK("parch", 0.1), blue_a([[16.17, 51.30], [16.26, 51.29], [16.34, 51.277]], on="합칩니다", w=1.0), blue_a([[16.42, 51.36], [16.40, 51.32], [16.37, 51.285]], on="합칩니다", w=1.0)], counters=[cnt(35000, "명", "프로이센군 · 안팎", on="삼만", fmt="comma")], date="1757. 12. 2", src=[1, 3, 4])
A(2, "beaten_soldiers", "얼마 전 참패한 병사들", "셋 중 둘", src=[4])
sc(1, cmp("기가 꺾인 군대", "약 3만 5천 명", "막 이긴 군대", "2배 가까이", "blue", "red"), src=[1])
next_act()

# ===== 제3막 · 빵집이 알려 준 비밀 =====
A(2, "camp_walk", "진영을 걷는 왕", "파르히비츠 · 12월 3일 밤", vis=NI, chapter={"num": "제3막", "title": "빵집이 알려 준 비밀"}, pauseBefore=0.5, date="1757. 12. 3", clock="", sfx=SW(0), src=[4])
A(2, "mixed_troops", "나란히 섞인 두 부대", "이긴 병사와 진 병사", src=[4])
A(2, "campfire_king", "같은 불을 쬐는 왕", "모닥불 곁", vis=NI)
NEAR(1, [LOCK("parch", 0.1), badge("parch", "떠난 장교 없음 · 전해지는 말", PRU_C, on="떠난 장교는", dy=80)], src=[6])
NEAR(2, [LOCK("parch", 0), blue_a([[16.38, 51.262], [16.48, 51.215], [16.575, 51.172]], on="브레슬라우를", w=1.1), LOCK("breslau", on="브레슬라우를"), LOCK("neumarkt", on="노이마르크트라는")], date="1757. 12. 4", src=[2, 5])
A(2, "gate_storm", "성문을 부순 기병", "노이마르크트", src=[2, 5])
A(2, "field_bakery", "뜻밖의 야전 빵집", "오스트리아군이 남긴 것", src=[2, 3])
A(2, "bread_pile", "빵 8만 명분", "배고픈 병사들의 선물", vis={"counters": [cnt(80000, "명분", "남아 있던 빵", on="팔만", fmt="comma")]}, src=[3])
NEAR(3, [LOCK("neumarkt", 0), badge("neumarkt", "빵집", "#8a5a12", 0, dy=70), LOCK("breslau", 0), red_a([[17.0, 51.12], [16.88, 51.145], [16.79, 51.14]], on="대군도", w=1.2)], src=[3])
NEAR(2, [LOCK("neumarkt", 0), red_a([[17.0, 51.12], [16.88, 51.145], [16.79, 51.14]], on="강을", w=1.1), badge([16.80, 51.235], "들판으로 나온 오스트리아군", AUS_C, on="들판으로", dy=0)], tone="night", clock="밤", src=[3, 5])
sc(1, punch("왕이 가장 바라던 소식", "적이 들판으로 나왔다"))
NEAR(1, [LOCK("breslau", 0), badge("breslau", "튼튼한 참호", "#6b4a2a", on="안전한", dy=80), LOCK("leuthen", on="나왔을까요")], clock="")
PHO(3, "daun", "강 뒤에서 기다리자", "강 뒤에서", pos="50% 10%", my=0.72, date="1757. 12. 2", src=[3, 8])
PHO(2, "karl", "총사령관 카를", "카를의", pos="50% 12%", my=0.72, src=[1])
A(3, "austrian_council", "무엇이 두려운가?", "막 이긴 군대의 자신감", src=[3])
A(2, "small_parade", "경비대 행렬이라는 놀림", "전해지는 이야기", src=[9])
FIELD(2, [A_S(on="길게"), A_C(on="로이텐이라는"), A_N(on="길게"), LOCK("leuthen", on="로이텐이라는"), badge([16.823, 51.178], "니페른", "#111", on="북쪽", dy=0), LOCK("sag", on="남쪽")], counters=[cnt(8, "km", "오스트리아군 전선 · 약", on="팔")], date="1757. 12. 5", src=[1, 2])
FIELD(1, A3(), counters=[cnt(65000, "명", "흔히 전해지는 병력", on="육만", fmt="comma")], src=[1, 5])
sc(2, black("6만 5천 명의 비밀", "이야기 끝에서 풀어 드립니다"), src=[7])
FIELD(2, A3() + [ring([16.789, 51.111], 0.9, "빈 옆구리", "#ffd400", on="왼쪽")], src=[2, 4])
SOUTH(1, [A_S(0), badge([16.812, 51.119], "동맹국에서 온 부대", AUS_C, on="동맹국에서", dy=0)], src=[1, 3])
A(1, "open_door", "열려 있는 옆문", "빗장 없는 문")
SOUTH(1, [A_S(0), badge([16.762, 51.107], "옆문?", "#111", on="옆문을", dy=0)])
next_act()

# ===== 제4막 · 들판에서 사라진 군대 =====
MID.append(nid())
A(2, "dawn_march", "안개 낀 새벽의 출발", "프로이센군", chapter={"num": "제4막", "title": "들판에서 사라진 군대"}, pauseBefore=0.5, date="1757. 12. 5", clock="새벽", sfx=SW(0), src=[1, 4])
NEAR(1, [LOCK("neumarkt", 0), blue_a([[16.60, 51.163], [16.66, 51.158], [16.705, 51.153]], 0.1, 1.2), LOCK("borne", 0.2)], src=[1, 4])
A(2, "fog_cavalry", "안개 속의 긴 줄", "보르네 마을 앞", src=[2])
FIELD(1, [P_W(0), blue_a([[16.690, 51.157], [16.710, 51.158], [16.730, 51.156]], on="달려들었습니다", w=1.1), clash([16.730, 51.156], on="달려들었습니다", size=1.0)], src=[2, 5])
FIELD(2, [P_W(0), LOCK("borne", 0), dash_r([[16.728, 51.157], [16.752, 51.162], [16.780, 51.164]], on="달아났습니다"), badge([16.732, 51.170], "수백 명 포로", PRU_C, on="수백", dy=0)], src=[2, 4, 5])
A(2, "prisoners_pass", "포로 행렬", "벌써 이기고 있다는 신호", src=[4])
FIELD(2, [LOCK("schon", on="언덕에"), P_W(0), A_S(on="전선이"), A_C(on="전선이"), A_N(on="전선이"), line([P["schon"][:2], [16.797, 51.182]], 0, "#ffd400", on="끝에서"), line([P["schon"][:2], [16.788, 51.111]], 0, "#ffd400", on="끝에서")], clock="오전", src=[1, 5])
FIELD(1, A3() + [P_W(0)], src=[1])
A(1, "flat_plain", "접시처럼 평평한 들판?", "로이텐 서쪽")
FIELD(3, A3() + [P_W(0)] + [ring(c, 0.75, None, "#ffd400", on="언덕") for c in HC] + [badge([16.739, 51.113], "낮은 언덕들", HILL_C, on="언덕", dy=0)], src=[1])
A(2, "king_ridge", "저 뒤로 걸으면", "왕이 읽은 땅")
FIELD(2, A3() + [P_W(0), blue_a(BAIT, on="미끼를", w=1.3), badge([16.742, 51.166], "미끼", PRU_C, on="미끼를", dy=0)], src=[1, 3, 4])
A(3, "lucchesi_alarm", "예비대를 보내 달라", "루케시 장군", src=[3, 4])
FIELD(2, A3() + [P_W(0), blue_a(BAIT, 0, 1.0), badge([16.822, 51.172], "루케시 · 도와 달라", AUS_C, 0, dy=0), badge([16.822, 51.138], "다운 · 아껴야 한다", "#6b4a2a", on="다운은", dy=0)], src=[3])
FIELD(2, A3() + [P_W(0), red_a(RESN, on="북쪽", w=1.3), badge([16.828, 51.158], "예비대", AUS_C, on="예비대를", dy=0), ring([16.789, 51.111], 0.9, None, "#ffd400", on="비싼")], src=[3, 4])
FIELD(2, A3() + [P_W(0), blue_a(BAIT, 0, 0.8), badge([16.700, 51.139], "본대", PRU_C, on="본대가", dy=0)], clock="오전 11시", src=[3])
FIELD(2, A3() + [blue_a(MARCH[:4], on="오른쪽으로", w=1.2), swarm(MARCH[1:4], PRU_C, 140, 2.6, on="하나둘")], src=[1, 5])
A(2, "telescope", "저들이 물러나는데?", "오스트리아군이 본 것")
A(2, "tower_watch", "우리 친구들이 떠나는군", "카를의 말로 전해진다", src=[2])
FIELD(1, A3() + [GONE("도망쳤다?")])
FIELD(2, A3() + [swarm(MARCH, PRU_C, 170, 3.6, at=0.1), swarm(MARCH2, PRU_C, 170, 3.6, at=0.1), blue_a(MARCH, on="나란한", w=0.9), blue_a(MARCH2, on="나란한", w=0.9)], src=[5])
A(2, "drill_columns", "한 치도 흐트러지지 않는 행군", "수없이 되풀이한 훈련", src=[1, 7])
SOUTH(3, [A_S(0), badge([16.812, 51.116], "나다스디", AUS_C, on="나다스디", dy=0), blue_a(MARCH[3:], 0.2, 1.1), blue_a(MARCH2[3:], 0.2, 1.1)], src=[2, 5])
FIELD(1, A3() + [badge([16.822, 51.172], "예비대는 북쪽 끝", AUS_C, 0, dy=0), blue_a(MARCH, 0, 1.0)], src=[2])
SOUTH(2, [A_S(0)] + ECH(6, on="모습을") + [ring([16.789, 51.111], 0.5, None, "#ffd400", on="옆문")], clock="오후 1시", sfx=PING(0.6), src=[2, 3, 4])
next_act()

# ===== 제5막 · 계단처럼 밀려온 공격 =====
MID.append(nid())
A(2, "winter_sun", "기울어 가는 겨울 해", "재촉하는 모리츠 공", chapter={"num": "제5막", "title": "계단처럼 밀려온 공격"}, pauseBefore=0.5, sfx=SW(0), src=[5])
STEP(2, ECH(6, on="모든") + [ring([16.7845, 51.1052], 0.24, "맨 앞 3개 대대", "#ffd400", on="세 개")], src=[2, 4])
STEP(2, ECH(1) + ECH(2, on="그다음", frm=1) + ECH(3, on="또", frm=2) + [badge([16.7690, 51.1068], "50걸음", PRU_C, on="오십", dy=0)], src=[5])
STEP(2, ECH(6) + [line([[16.7480, 51.1003], [16.7880, 51.1083]], 0, "#ffd400", on="계단"), badge([16.762, 51.1088], "사선 대형", "#111", on="사선", dy=0)], src=[1, 5])
sc(1, punch("왜 비스듬히 갔을까?"))
SOUTH(2, [A_S(0)] + ECH(6) + [blue_a([[16.784, 51.106], [16.787, 51.113]], on="한쪽", w=1.2), ring([16.787, 51.112], 0.4, None, "#ffd400", on="한쪽")])
A(1, "tablecloth", "모서리부터 걷어 내기", "사선 대형의 원리")
SOUTH(1, [A_S(0)] + ECH(6) + [ring([16.786, 51.1095], 0.55, "여기서는 프로이센군이 더 많다", "#ffd400", on="맞붙는")], src=[1])
A(2, "prussian_line", "총알 60발씩", "앞줄의 프로이센 보병", src=[2])
SOUTH(1, [A_S(0)] + ECH(6) + [mark([16.772, 51.1085], PRU_C, text="대포", on="대포들이"), line([[16.772, 51.1085], [16.786, 51.1115]], 0, "#ffb000", on="길을")], sfx=FAR(0.2), src=[2, 4])
SOUTH(1, [A_S(0), badge([16.812, 51.113], "뷔르템베르크 병사들", AUS_C, on="뷔르템베르크", dy=0)] + ECH(6), src=[1, 4])
A(1, "blue_wall", "연기 속의 파란 벽", "쉬지 않는 사격", src=[1])
SOUTH(2, [A_S(0, None, run=0)] + ECH(6, dy=0.002) + [clash([16.787, 51.112], at=0.1, size=1.2), swarm([[16.789, 51.112], [16.798, 51.119], [16.806, 51.127]], AUS_C, 130, 2.0, on="달아나는"), badge([16.814, 51.121], "바이에른 부대", AUS_C, on="바이에른", dy=0)], src=[1, 4])
SOUTH(2, ECH(6, dy=0.002) + [red_a([[16.812, 51.110], [16.803, 51.106], [16.794, 51.105]], on="기병을", w=1.0), badge([16.816, 51.114], "나다스디", AUS_C, 0, dy=0), blue_a([[16.794, 51.098], [16.803, 51.103], [16.812, 51.108]], on="치텐의", w=1.1), badge([16.800, 51.0985], "치텐", PRU_C, on="치텐의", dy=0), clash([16.804, 51.106], on="밀어냈죠", size=1.0)], src=[1, 4, 5])
A(1, "zieten", "기병 대장 치텐", "프로이센 후사르")
A(2, "empty_pouch", "바닥난 탄약 주머니", "여기서 멈추면 끝이다", src=[4])
A(1, "ammo_cart", "뒤따라온 탄약 수레", "총알을 나눠 받는 병사들", src=[2, 4])
SOUTH(2, ECH(6, dy=0.004), counters=[cnt(180, "발", "한 병사가 쏜 총알 · 최대", on="백팔십"), cnt(3, "배", "처음 가진 총알의", on="세 배를")], src=[1])
SOUTH(2, ECH(6, dy=0.006, on="계단이") + [A_C(0), swarm([[16.787, 51.114], [16.789, 51.124], [16.788, 51.134]], AUS_C, 150, 2.6, on="돌돌"), blue_a([[16.776, 51.110], [16.782, 51.120], [16.783, 51.130]], on="밀고", w=1.3)], src=[1])
A(2, "karl_shock", "떠난 게 아니라 돌아왔다", "깨달은 총사령관")
FIELD(2, [A_C(0), A_N(0), PLINE(0), red_a(RESS, on="예비대를", w=1.3), badge([16.828, 51.158], "예비대", AUS_C, on="예비대를", dy=0)], clock="오후 2시 무렵", src=[1, 3])
FIELD(1, [A_C(0), A_N(0), PLINE(0), arr([[16.783, 51.150], [16.772, 51.147], [16.772, 51.140]], AUS_C, on="남쪽으로", w=1.0), arr([[16.792, 51.166], [16.780, 51.158], [16.777, 51.146]], AUS_C, on="남쪽으로", w=1.0)], src=[4])
A(1, "jammed_road", "뒤엉킨 부대", "좁은 길의 이삿짐처럼")
VILL(1, [PLINE(0), ALINE(0.1), swarm([[16.797, 51.158], [16.790, 51.148], [16.786, 51.140]], AUS_C, 130, 2.2, on="뒤엉키고")], src=[4])
VILL(2, [PLINE(0), ALINE(0), badge([16.806, 51.1345], "로이텐", "#111", on="로이텐", dy=0), ring(CHUR, 0.16, "교회", "#ffd400", on="교회")])
next_act()

# ===== 제6막 · 교회 담장과 숨겨 둔 기병 =====
MID.append(nid())
VILL(1, [PLINE(0, None, 60, "들어갑니다"), ALINE(0)], chapter={"num": "제6막", "title": "교회 담장과 숨겨 둔 기병"}, pauseBefore=0.5, clock="오후 3시 반", sfx=SW(0), src=[2, 4, 5])
A(1, "walled_church", "돌담에 둘러싸인 교회", "로이텐", src=[2])
VILL(2, [PLINE(0), ALINE(0), ring(CHUR, 0.16, "뷔르츠부르크 대대", AUS_C, on="뷔르츠부르크에서")], src=[2])
A(1, "wall_attack", "담장 앞의 첫 공격", "사상자 700명", src=[2])
VILL(2, [PLINE(0), ALINE(0), ring(CHUR, 0.16, None, AUS_C, 0), blue_a([[16.780, 51.1285], [16.7825, 51.1322], [16.7833, 51.1345]], on="근위대가", w=1.0), badge([16.808, 51.1305], "묄렌도르프의 근위대", PRU_C, on="묄렌도르프라는", dy=0)], src=[1, 9])
PHO(1, "church", "담장의 틈", "틈으로", pos="50% 45%", src=[9])
A(2, "church_yard", "교회 마당", "1757년 12월 5일 오후", src=[1, 2])
A(1, "lone_flag", "돌아온 사람은 38명", "뷔르츠부르크 부대", src=[2])
VILL(1, [PLINE(0), ALINE(0), mark(CHUR, PRU_C, text="점령", on="손에")], counters=[cnt(30, "분", "마을 안의 싸움 · 쯤", on="삼십")], src=[5])
VILL(2, [ALINE(on="북쪽"), PHX([[16.767, 51.1372], [16.792, 51.1362]], PRU_C, -1, (4, 4, 4, 4), None, 0, px=8), badge([16.805, 51.1455], "다시 세운 줄", AUS_C, on="다시", dy=0)], src=[1])
VILL(2, [ALINE(0), PHX([[16.767, 51.1372], [16.792, 51.1362]], PRU_C, -1, (4, 4, 4, 4), None, 0, px=8), clash([16.774, 51.1393], on="불을", size=1.0), clash([16.787, 51.1386], on="불을", size=1.0)], sfx=FAR(0.2), src=[1])
A(1, "dusk_village", "기울어 가는 해", "로이텐 마을", src=[5])
sc(2, weapon([{"kind": "cannon", "x": 0.24 + 0.2 * i, "y": 0.64, "w": 300, "at": 0.12 * i} for i in range(3)], title="으르렁대는 놈", sub="요새에서 끌고 온 12파운드 대포", bg="blueprint"), src=[1, 2, 3])
VILL(1, [ALINE(0), PHX([[16.767, 51.1372], [16.792, 51.1362]], PRU_C, -1, (4, 4, 4, 4), None, 0, px=8), LOCK("butter", 0), line([[16.7625, 51.1345], [16.777, 51.1415]], 0, "#ffb000", on="포탄이"), line([[16.7625, 51.1345], [16.789, 51.1412]], 0, "#ffb000", on="포탄이"), clash([16.780, 51.1415], on="쏟아집니다", size=1.2)], src=[1, 3])
FIELD(2, [ALINE(0), red_a(LUC[:3], on="북쪽에서", w=1.4), badge([16.812, 51.166], "루케시의 기병", AUS_C, on="루케시", dy=0)], clock="오후 4시 반 무렵", src=[1, 2])
FIELD(1, [ALINE(0), badge([16.804, 51.167], "예비대를 조르던 루케시", AUS_C, 0, dy=0), red_a(LUC[:3], 0, 1.2)], src=[3])
A(2, "cavalry_view", "텅 빈 옆구리", "루케시가 본 것")
A(1, "austrian_charge", "수천 기병의 돌격", "오스트리아 기병", src=[1, 9])
VILL(1, [ALINE(0), PHX([[16.767, 51.1372], [16.792, 51.1362]], PRU_C, -1, (4, 4, 4, 4), None, 0, px=8), red_a([[16.786, 51.156], [16.770, 51.150], [16.762, 51.141]], 0.1, 1.5), ring([16.766, 51.1370], 0.35, "텅 빈 옆구리", "#ffd400", 0.3)])
sc(2, black("아직 사라진 채 남아 있던 부대", "두 번째로 숨겨 둔 카드"), src=[2, 5])
FIELD(2, [ALINE(0), PHX([[16.733, 51.1415], [16.744, 51.1435]], PRU_C, -1, (5, 5, 5), "왼쪽", 0, px=8), badge([16.708, 51.139], "드리젠의 기병", PRU_C, on="드리젠", dy=0), red_a(LUC, 0, 0.9)], src=[2, 9])
A(1, "driesen_wait", "언덕 뒤의 기다림", "드리젠의 기병", src=[2])
VILL(2, [ALINE(0), red_a([[16.786, 51.156], [16.772, 51.151], [16.765, 51.144]], 0, 1.2), blue_a([[16.744, 51.1415], [16.755, 51.1440], [16.765, 51.1475]], on="옆구리를", w=1.4), blue_a([[16.744, 51.1465], [16.758, 51.1535], [16.772, 51.1545]], on="뒤에서", w=1.2), clash([16.768, 51.1488], on="들이칩니다", size=1.3)], src=[1, 9])
sc(1, punch("거꾸로 맞은 옆구리", "옆구리를 치러 온 군대"))
A(1, "fallen_horse", "루케시의 최후", "들판에 남은 말", src=[1, 7])
VILL(2, [ALINE(0), swarm([[16.768, 51.150], [16.777, 51.146], [16.784, 51.141]], AUS_C, 160, 1.8, on="쫓기던"), swarm([[16.785, 51.1415], [16.802, 51.143], [16.822, 51.145]], AUS_C, 170, 2.0, on="끊어지고"), PHX([[16.767, 51.1372], [16.792, 51.1362]], PRU_C, -1, (4, 4, 4, 4), None, 0, 60, "끊어지고", px=8)], src=[1, 2])
A(2, "rout_snow", "다시 내리는 눈", "무너진 오스트리아군", vis=SS, src=[1])
next_act()

# ===== 제7막 · 들판에 남은 노래 =====
FIELD(1, [PHX([[16.767, 51.1415], [16.795, 51.1400]], PRU_C, -1, (4, 4, 4, 4), None, 0, px=8)], chapter={"num": "제7막", "title": "들판에 남은 노래"}, pauseBefore=0.5, counters=[cnt(6300, "명", "프로이센군 사상자 · 여", on="육천삼백여", fmt="comma")], date="1757. 12. 5", clock="밤", tone="night", sfx=SW(0), src=[1])
FIELD(2, [dash_r([[16.795, 51.142], [16.830, 51.146], [16.866, 51.147]], 0.1)], counters=[cnt(22000, "명", "오스트리아군 손실", on="이만", fmt="comma"), cnt(12000, "명", "그 가운데 포로 · 약", on="만 이천", fmt="comma")], tone="night", src=[1, 2])
A(2, "castle_door", "리사의 성", "뜻밖의 손님", vis=NI, src=[1])
A(3, "castle_hall", "내가 올 줄은 모르셨겠지요?", "전해지는 일화", src=[1])
NEAR(1, [LOCK("lissa", 0.1), LOCK("leuthen", 0)], tone="night", src=[9])
PHO(2, "choral", "노랫소리", "노랫소리가", pos="50% 45%", src=[1, 7])
A(1, "night_singing", "어둠 속의 노래", "살아남은 사람들", vis=NI)
sc(1, black("온 군대의 합창?", "뒷날 부풀려졌다는 지적"), src=[1])
NEAR(2, [blue_a([[16.80, 51.14], [16.90, 51.135], [17.0, 51.115]], 0.1, 1.1), LOCK("breslau", on="브레슬라우도"), mark("breslau", PRU_C, text="항복", on="항복하죠")], counters=[cnt(17000, "명", "브레슬라우의 포로", on="만 칠천", fmt="comma")], date="1757. 12. 20", clock="", src=[1, 2, 4])
FIELD(2, A3() + [GONE()], hook={"question": {"text": QUESTION, "at": 0.6}}, date="1757. 12. 5", src=[1])
FIELD(2, A3() + [swarm(MARCH, PRU_C, 160, 3.4, at=0.1), badge([16.690, 51.122], "첫째 · 낮은 언덕", PRU_C, on="첫째로", dy=0)], src=[1])
FIELD(2, A3() + [blue_a(BAIT, on="반대쪽으로", w=1.3), badge([16.722, 51.168], "둘째 · 미끼", PRU_C, on="둘째로", dy=0), red_a(RESN, on="예비대까지", w=1.3)], src=[3, 4])
A(2, "blindfold", "셋째 · 스스로 감은 눈", "가장 중요한 이유")
A(2, "tower_watch", "도망가는 게 당연하다", "믿고 싶었던 것")
FIELD(1, A3() + [badge([16.735, 51.113], "언덕 + 적의 자신감", "#111", on="자신감이었던", dy=0), blue_a(MARCH, 0, 0.9)])
sc(2, black("숫자의 비밀", "6만 5천 명은 사실일까?"))
sc(2, cmp("흔히 전해지는 수", "6만 5천 명", "다시 셈한 수", "5만~5만 5천 명", "red", "blue"), src=[3, 7])
FIELD(1, A3() + [P_W(0)], counters=[cnt(40000, "명", "프로이센군 · 가까이", on="사만", fmt="comma")], src=[3, 7])
PHO(1, "menzel", "더 위대해 보이는 왕", "위대해", pos="50% 45%", src=[7])
SOUTH(1, [A_S(0)] + ECH(6) + [blue_a([[16.784, 51.106], [16.787, 51.115], [16.787, 51.126]], 0.2, 1.2)], src=[3])
sc(1, doc("훗날의 평가", ["기동과 결단의 걸작"], "나폴레옹", "나폴레옹의 평가로 전해지는 말 요지"), src=[1])
sc(1, punch("마지막 반전"))
PHO(2, "daun", "강 뒤에서 기다리자던 사람", "강 뒤에서", pos="50% 10%", my=0.72, src=[1, 3])
MARCHV(1, [LOCK("hochkirch", on="호흐키르히에서")], date="1758. 10", src=[8])
A(2, "confident_king", "먼저 공격할 리 없다", "듣지 않은 왕", src=[8])
A(1, "dawn_attack", "새벽의 기습", "호흐키르히 · 1758년 10월 14일", vis=NI, src=[8])
MARCHV(2, [LOCK("hochkirch", 0), clash([14.57, 51.149], at=0.1, size=1.2), badge("hochkirch", "병력의 약 3분의 1", AUS_C, on="삼분의 일", dy=90)], src=[8])
SILESIA(1, [dict(zone([[15.35, 51.55], [16.6, 51.72], [17.75, 51.35], [17.7, 50.55], [16.7, 50.45], [15.5, 50.95]], None, 0, "슐레지엔은", PRU_C), op=0.35), LOCK("breslau", 0), badge([16.4, 51.12], "프로이센의 슐레지엔", PRU_C, on="슐레지엔은", dy=0)], date="1763", src=[7])
NEAR(1, [LOCK("leuthen", 0, "루티니아 · 옛 로이텐")], date="오늘날", src=[1])
A(1, "ruined_pedestal", "받침돌만 남은 기념탑", "로이텐 근처", src=[1])
A(1, "quiet_field", "함께 잠든 들판", "오늘날의 로이텐")
sc(2, cmp("프리드리히의", "치밀한 계획", "카를의", "방심", "blue", "red"), date="")
A(2, "evening_field", "겨울 저녁의 들판", "슐레지엔")
sc(2, {"type": "endcard", "title": "로이텐의 들판에 잠든 모든 이들을 기억하며", "q": pin("choral")}, tail=1.0)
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


# ===== 그림 프롬프트 (긍정 묘사만 · 막대 문구 금지 — EP17·EP22 교훈) =====
ERA = "Cinematic photorealistic historical reenactment, year 1757, eighteenth century Central Europe, winter, natural film color, 35mm documentary still, "
PRS = "Prussian soldiers in dark blue wool coats with red cuffs, white breeches and black three-cornered hats, carrying long flintlock muskets"
AUT = "Austrian soldiers in long white wool coats with red cuffs and black three-cornered hats, carrying long flintlock muskets"
KNG = "a thin middle-aged king with a tired narrow face in a worn plain dark blue coat, high black riding boots and an old black three-cornered hat"
END = ", authentic mid 18th century clothing, calm restrained scene, clean simple background, clean image without any writing or symbols."
AI = {
    "vanish_field": ERA + "very wide view over an open flat plain lightly dusted with snow, a very long column of tiny soldiers in dark blue coats marching away and disappearing behind a long low gentle hill, pale morning light" + END,
    "tower_watch": ERA + "two elegant Austrian generals in white coats with gold trim and powdered white wigs standing at the open stone window of a village church tower, one looking through a brass telescope over a wide snowy plain, seen from behind" + END,
    "ridge_appear": ERA + "a long dense battle line of " + PRS + " coming over the crest of a low snowy hill straight toward the viewer, winter sun behind them" + END,
    "tired_king": ERA + KNG + " leaning on a rough wooden table in a dim farmhouse room, exhausted, pale window light on his face" + END,
    "officers_listen": ERA + "a tight circle of Prussian officers in dark blue coats holding their black three-cornered hats, listening in tense silence in a dim farmhouse hall, faces serious" + END,
    "burning_house": ERA + "a lonely wooden farmhouse at night on a snowy plain with flames rising from every side of the roof, orange glow on the snow, wide view, no people" + END,
    "king_map": ERA + KNG + " bending over a large blank hand-drawn paper map by candlelight, his shadow on a plaster wall, seen from the side" + END,
    "long_march": ERA + "a long column of tired " + PRS + " marching along a frozen muddy road through bare fields, seen from behind, grey winter sky" + END,
    "beaten_soldiers": ERA + "a group of defeated exhausted soldiers in torn dark blue coats sitting on the frozen ground with lowered heads, one with a bandaged arm, muted morning light" + END,
    "camp_walk": ERA + "night, " + KNG + " walking alone between rows of white canvas tents and small campfires, soldiers in dark blue coats rising to look at him" + END,
    "mixed_troops": ERA + "two groups of " + PRS + " standing side by side and talking, one group with clean coats, the other with torn muddy coats, a hand on a shoulder" + END,
    "campfire_king": ERA + "night, " + KNG + " warming his hands at a small campfire together with ordinary soldiers in dark blue coats, faces lit by firelight" + END,
    "gate_storm": ERA + "Prussian hussars on galloping horses in fur caps and short dark jackets bursting through the broken wooden gate of a small walled town, splinters, dust and smoke" + END,
    "field_bakery": ERA + "a military field bakery in a town square, a row of round clay bread ovens with glowing fire, bakers' tables, flour sacks and wooden carts, steam in the cold air" + END,
    "bread_pile": ERA + "a huge pile of round dark brown loaves of bread stacked on wooden carts, happy hungry soldiers in dark blue coats taking loaves" + END,
    "austrian_council": ERA + "candlelit palace room, several Austrian generals in white coats with gold trim and powdered wigs around a table with a large blank map, one confident young prince standing in the middle" + END,
    "small_parade": ERA + "a small neat group of " + PRS + " marching in step across a vast empty palace square, seen from far above, long shadows" + END,
    "open_door": ERA + "a plain old wooden back door standing wide open in a bare white plaster farmhouse wall, dark room inside, fresh footprints in the snow leading to the door, soft evening light" + END,
    "dawn_march": ERA + "before dawn, thick fog, a dark column of " + PRS + " marching across a frozen field dusted with snow, only the first rows clearly visible" + END,
    "fog_cavalry": ERA + "a long line of cavalrymen on horses as faint grey silhouettes standing in thick morning fog on a snowy plain" + END,
    "prisoners_pass": ERA + "a group of disarmed captured cavalrymen in green and white coats walking along a country road past a long column of cheering " + PRS + END,
    "flat_plain": ERA + "an immense flat open plain under a pale sky, thin snow on ploughed fields, a tiny village with a church tower far away, no people" + END,
    "king_ridge": ERA + KNG + " on a grey horse on top of a low snowy hill, pointing with his arm along the far side of the hill, two officers on horses beside him, seen from behind" + END,
    "lucchesi_alarm": ERA + "an alarmed Austrian cavalry general in a white coat with gold trim on horseback handing a folded paper to a mounted messenger, rows of cavalry behind him" + END,
    "telescope": ERA + "view over the shoulder of an Austrian officer in a white coat looking through a brass telescope at a distant empty low hill on a snowy plain" + END,
    "drill_columns": ERA + "two perfectly parallel long columns of " + PRS + " marching in exact step on the hidden side of a low snowy hill, high aerial view" + END,
    "winter_sun": ERA + "a low pale winter sun over a snowy plain, a prince in a dark blue coat on horseback holding a pocket watch beside " + KNG + " on a grey horse, long shadows" + END,
    "tablecloth": "Cinematic close photo, a hand pulling a white linen tablecloth diagonally from one corner off an old wooden table, the cloth folding up on itself, soft window light, clean image without any writing or symbols.",
    "prussian_line": ERA + "close view along a tight front rank of " + PRS + " standing shoulder to shoulder, leather cartridge boxes on their hips, breath visible in the cold air" + END,
    "blue_wall": ERA + "a long wall of " + PRS + " advancing through thick white gun smoke, muzzle flashes along the line, seen from the front at a distance" + END,
    "zieten": ERA + "a short elderly Prussian hussar general in a fur cap and a red hussar jacket trimmed with fur leading a charge of hussars on galloping horses across a snowy field" + END,
    "empty_pouch": ERA + "close view of the cold dirty hands of a soldier in a dark blue wool coat with red cuffs turning a flat soft brown leather shoulder bag upside down, the bag is completely empty, a wooden flintlock musket leaning on his shoulder, snow behind" + END,
    "ammo_cart": ERA + "a covered wooden army wagon with two horses on a snowy field, soldiers in dark blue coats and black three-cornered hats passing small closed wooden kegs from hand to hand, white smoke in the distance" + END,
    "karl_shock": ERA + "a shocked Austrian prince in a white coat with gold trim and a powdered wig lowering his brass telescope, pale face, other officers pointing into the distance behind him" + END,
    "jammed_road": ERA + "a narrow village road completely jammed with crowded " + AUT + ", horses and gun carts all pushing in different directions, confusion, seen from above" + END,
    "walled_church": ERA + "high aerial view of a small old village church with a pointed steeple standing inside a complete high round stone wall, snow covered churchyard inside the wall, thatched village houses around it, thin smoke" + END,
    "wall_attack": ERA + PRS + " running toward a high stone churchyard wall, puffs of white musket smoke coming from the top of the wall, seen from behind" + END,
    "church_yard": ERA + "still life after a battle, a collapsed gap in an old stone wall with loose stones, two flintlock muskets and one black three-cornered hat lying in the snow, empty quiet yard, thin drifting smoke, low angle close view" + END,
    "lone_flag": ERA + "a very small group of exhausted soldiers in white coats walking away across a snowy field carrying one rolled plain cloth banner, seen from behind" + END,
    "dusk_village": ERA + "dusk over a snowy village with thatched roofs and a church tower, dark smoke columns, red low sun" + END,
    "cavalry_view": ERA + "a wide snowy plain seen from a low hill, far away the thin open end of a long line of tiny infantry soldiers in dark blue coats and black three-cornered hats, white gun smoke along the line, in the foreground the back of one Austrian officer in a white coat and black three-cornered hat on a brown horse" + END,
    "austrian_charge": ERA + "thousands of Austrian heavy cavalrymen in white coats and black three-cornered hats charging at full gallop across a snowy plain with drawn swords, snow flying, side view" + END,
    "driesen_wait": ERA + "a long hidden line of Prussian heavy cavalrymen in pale cream coats and black three-cornered hats sitting still on their horses behind a low snowy hill, waiting, late afternoon light" + END,
    "fallen_horse": ERA + "a riderless white horse with a gold trimmed saddle standing alone in a snowy field at dusk, smoke in the distance, a black three-cornered hat lying in the snow" + END,
    "rout_snow": ERA + "a scattered crowd of " + AUT + " running away over a snowy plain at dusk, muskets lying on the ground, falling snow, seen from behind" + END,
    "castle_door": ERA + "night, " + KNG + " with two officers holding lanterns standing before the lit doorway of a small baroque castle in falling snow, seen from behind" + END,
    "castle_hall": ERA + "candlelit hall of a small castle, " + KNG + " calmly raising his hat to a room full of astonished Austrian officers in white coats" + END,
    "night_singing": ERA + "dark night, a long column of soldiers in dark blue coats walking through the snow with a few lanterns, faces lifted, singing, breath visible" + END,
    "blindfold": ERA + "a proud Austrian general in a white coat with gold trim and a powdered wig standing on a hill with a white cloth tied over his eyes, wide snowy plain behind him" + END,
    "confident_king": ERA + "evening in a military tent, " + KNG + " waving his hand dismissively while two worried officers point to a dark window opening" + END,
    "dawn_attack": ERA + "dark foggy night before dawn, " + AUT + " rushing between white canvas tents of a sleeping camp, muzzle flashes and burning tents" + END,
    "ruined_pedestal": "Cinematic photo, a large weathered square stone pedestal of a destroyed monument standing alone among trees and grass, empty top, soft overcast light, clean image without any writing or symbols.",
    "quiet_field": "Cinematic photo, calm early morning over a wide flat field with a gentle low hill, thin mist, a small village church tower far away, clean image without any writing or symbols.",
    "evening_field": "Cinematic photo, winter evening over a wide flat plain with thin snow, a low red sun, one lonely tree, calm, clean image without any writing or symbols.",
    # 썸네일 배경: 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical battle illustration, year 1757, bright clear winter daylight, blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 high aerial wide shot. Scene: a long low snowy hill crosses the middle of the picture; in front of the hill hidden from view a huge column of soldiers in bright blue coats marches along its near side, on the far side a long line of soldiers in white coats stands on a wide snowy plain looking the wrong way, a village with a church tower. Clean image, no writing.",
    "thumb_bg2": "Epic historical battle illustration, year 1757, bright winter daylight, blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 shot. Scene: a king in a bright blue coat and black three-cornered hat on a white horse in the center on top of a snowy hill, behind him endless rows of soldiers in bright blue coats with red cuffs, facing a wide snowy plain. Clean image, no writing.",
    "thumb_bg3": "Epic historical battle illustration, year 1757, bright winter daylight, blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 shot. Scene: a surprised Austrian general in a white coat with gold trim holding a brass telescope in the foreground on the left, a massive wall of soldiers in bright blue coats with bayonets coming over a snowy hill in the background. Clean image, no writing.",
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
board = {"title": "들판에서 사라진 군대: 로이텐 전투", "subtitle": "언덕 뒤로 숨은 삼만 명의 행군 · 1757년",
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
