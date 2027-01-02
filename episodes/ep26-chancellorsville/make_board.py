# EP26 (한국어 《격전의 세계사》) 챈슬러즈빌 전투 (1863) 스토리보드 생성기 — 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식 + DocuKit + 승현 eleven_v3 · 롱폼·후킹·말투 표준 · 자막 영구 규칙(sub_max 18 · sub_ideal 14)
# 전장: 챈슬러즈빌 네거리 중심, 서쪽 와일더니스 숲 · 동쪽 프레더릭스버그 · 북쪽 래퍼해넉강 — 길·숲·행군로·양군은 모식, 강은 OSM
# 색: 북군 파랑 · 남군 빨강

SUBS_EP = [
    ("이만 명", "2만 명"), ("네 시간 뒤", "4시간 뒤"), ("십삼만 명", "13만 명"), ("육만 명", "6만 명"), ("사백 문", "400문"), ("이백 문", "200문"), ("천팔백육십삼년", "1863년"), ("이 년째", "2년째"),
    ("만 명이 넘는 병사", "1만 명이 넘는 병사"), ("사만 명", "4만 명"), ("칠만여 명", "7만여 명"), ("칠만 명", "7만 명"), ("칠만 대군", "7만 대군"), ("사월 마지막", "4월 마지막"), ("사월 삼십일", "4월 30일"), ("만 오천 명", "1만 5천 명"), ("만 명쯤만", "1만 명쯤만"),
    ("오월 일일", "5월 1일"), ("오월 이일", "5월 2일"), ("오월 삼일", "5월 3일"), ("오월 육일", "5월 6일"), ("오월 십일", "5월 10일"), ("서른아홉 살", "39살"), ("이십 킬로미터", "20km"), ("만 사천 명", "1만 4천 명"), ("아침 일곱 시", "아침 7시"),
    ("삼만 명", "3만 명"), ("십 킬로미터", "10km"), ("한 시간 만에", "1시간 만에"), ("아홉 시 반", "9시 반"), ("삼백 명", "300명"), ("오후 두 시 사십오 분", "오후 2시 45분"), ("오후 두 시", "오후 2시"), ("삼 킬로미터", "3km"), ("두 시간", "2시간"),
    ("이십 분을", "20분을"), ("한 시간 반", "1시간 반"), ("이천오백 명", "2,500명"), ("서른일곱 문", "37문"), ("일곱 시가", "7시가"), ("밤 아홉 시", "밤 9시"), ("서른 문", "30문"), ("여섯 시 반", "6시 반"), ("세 시간", "3시간"), ("아홉 시 십오 분", "9시 15분"),
    ("오전 열 시", "오전 10시"), ("만 칠천 명", "1만 7천 명"), ("만 삼천 명", "1만 3천 명"), ("십삼 퍼센트", "13%"), ("이십이 퍼센트", "22%"), ("백오십 명", "150명"),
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

SUBS = sorted(SUBS_EP, key=lambda x: -len(x[0]))  # 긴 표현부터 (사십오 분 → 십오 분 오치환 방지)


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


# 사진: 사진 후보 수집(2027-01-02)에서 실제로 보고 고른 것만
PH = {
    "hooker": ("File:Major General Joseph Hooker.jpg", "조지프 후커 · 1860년대", ("조지프 후커", "브래디 사진관 · 1860년대")),
    "hooker2": ("File:General Joseph Hooker, Union Army (4072043161).jpg", "조지프 후커 · 1860년대", ("조지프 후커", "초상 사진 · 1860년대")),
    "lee": ("File:Robert E. Lee, 1865 (edit).jpg", "로버트 리 · 1865년", ("로버트 리", "초상 사진 · 1865년")),
    "jackson": ("File:Jackson-Stonewall-LOC.jpg", "토머스 잭슨 · 1863년 4월", ("토머스 잭슨", "초상 사진 · 1863년 4월")),
    "elder": ("File:Painting of Stonewall Jackson by John Adams Elder.jpg", "스톤월 잭슨 · 존 애덤스 엘더", ("스톤월 잭슨", "존 애덤스 엘더 · 19세기")),
    "howard": ("File:Oliver Otis Howard, 1830-1909, bust portrait, facing left; in uniform LCCN2006681382.jpg", "올리버 하워드 · 19세기", ("올리버 하워드", "초상 사진 · 1860년대")),
    "stuart": ("File:Gen. J.E.B. Stuart.jpg", "젭 스튜어트 · 1860년대", ("젭 스튜어트", "초상 사진 · 1860년대")),
    "fitz": ("File:FitzhughLee.jpg", "피츠휴 리 · 1860년대", ("피츠휴 리", "초상 · 1860년대")),
    "lincoln": ("File:Abraham Lincoln O-77 by Gardner, 1863.jpg", "에이브러햄 링컨 · 1863년 11월", ("에이브러햄 링컨", "알렉산더 가드너 · 1863년 11월")),
    "sickles": ("File:Daniel Edgar Sickles.jpg", "대니얼 시클스 · 1860년대", ("대니얼 시클스", "초상 사진 · 1860년대")),
    "kurz": ("File:Battle of Chancellorsville LCCN91482103.jpg", "챈슬러즈빌 전투 · 쿠르츠 앤드 앨리슨 · 1889년", ("챈슬러즈빌 전투", "쿠르츠 앤드 앨리슨 · 1889년")),
    "fredburg": ("File:Battle of Fredericksburg, Dec 13, 1862.png", "프레더릭스버그 전투 · 쿠르츠 앤드 앨리슨 · 1888년", ("프레더릭스버그 전투", "쿠르츠 앤드 앨리슨 · 1888년")),
    "kelly": ("File:The Right wing of Hooker's army crossing the Rappahannock at Kelly's Ford - from a war-time sketch. LCCN93509696.jpg", "래퍼해넉강을 건너는 후커의 군대 · 당시 스케치", ("래퍼해넉강을 건너는 후커의 군대", "전쟁 중의 스케치")),
    "march": ("File:The Army of the Potomac, on the march to Chancellorsville LCCN2004661428.jpg", "챈슬러즈빌로 행군하는 북군 · 에드윈 포브스 · 1863년", ("챈슬러즈빌로 가는 북군", "에드윈 포브스 · 1863년")),
    "waud": ("File:Scene at Chancellorsville during the battle, May 1st 1863 LCCN2004660480.jpg", "챈슬러즈빌의 북군 · 1863년 5월 1일 스케치", ("챈슬러즈빌의 전투 장면", "현장 스케치 · 1863년 5월 1일")),
    "forbes": ("File:Battlefield of Chancellorsville - E. Forbes. LCCN2004661866.jpg", "챈슬러즈빌 싸움터 · 에드윈 포브스", ("챈슬러즈빌의 큰 집", "에드윈 포브스 · 19세기")),
    "chouse": ("File:Ruins of Chancellorsville house in 1865 LCCN2012646924.jpg", "챈슬러즈빌 저택의 폐허 · 1865년", ("챈슬러즈빌 저택의 폐허", "1865년")),
    "lastmeet": ("File:Last Meeting of Robert E. Lee and Stonewall Jackson at Chancellorsville.jpg", "리와 잭슨의 마지막 만남 · 19세기 판화", ("리와 잭슨의 마지막 만남", "에버렛 줄리오 원화 · 19세기")),
    "wound": ("File:Wearing of the Gray - Death Wound of Stonewall Jackson.png", "잭슨의 부상 · 1867년 책 삽화", ("잭슨의 부상", "책 삽화 · 1860년대")),
    "camp": ("File:Camp of the 114th Penn. Vols. Winter quarters - DPLA - 799d599f329c2459569981fe69b5ce7a.jpg", "버지니아의 북군 숙영지 · 1860년대", ("버지니아의 북군 숙영지", "1860년대 사진")),
    "shrine": ("File:Stonewall Jackson Death Site (8d14433e-f666-4d72-ab77-98408c87adfe).jpg", "잭슨이 숨진 집 · 버지니아 기니역", ("잭슨이 숨진 집", "버지니아 기니역 · 오늘날")),
    "arm": ("File:Ellwood grounds in springtime. Stone marking the burial of Stonewall Jackson's arm. (b8e374b3-3064-4d22-8113-29c5419be911).jpg", "잭슨의 왼팔을 묻은 곳 · 엘우드", ("잭슨의 왼팔을 묻은 곳", "엘우드 농장 · 오늘날")),
    "gettp": ("File:Thure de Thulstrup - L. Prang and Co. - Battle of Gettysburg - Restoration by Adam Cuerden (cropped).jpg", "게티즈버그 전투 · 투레 데 툴스트룹 · 1887년", ("게티즈버그 전투", "투레 데 툴스트룹 · 1887년")),
}
# ===== 좌표 (경도, 위도) — 네거리·강·도시는 오늘날 위치, 길·숲·행군로·양군은 개략 =====
P = {
    "dc": [-77.0365, 38.8977, "워싱턴"], "rich": [-77.4360, 37.5407, "리치먼드"], "frb": [-77.4605, 38.3017, "프레더릭스버그"], "chan": [-77.6349, 38.3101, "챈슬러즈빌"], "guinea": [-77.4380, 38.1480, "기니역"],
    "gett": [-77.2311, 39.8309, "게티즈버그"], "suff": [-76.5836, 36.7282, "롱스트리트"], "ny": [-74.006, 40.713, "뉴욕"],
    "hazel": [-77.6440, 38.2965, "헤이즐 그로브"], "furn": [-77.6480, 38.2830, "제철소 터"], "church": [-77.6800, 38.3175, "숲속 교회"], "camp": [-77.6140, 38.2950, "리의 모닥불"],
    "salem": [-77.5340, 38.2900, "세일럼 교회"], "usford": [-77.5760, 38.3560, "돌아갈 나루"],
}
US_C, CS_C = "#1f5fbf", "#c9242c"
WOODZ = [[-77.7850, 38.3350], [-77.7250, 38.3500], [-77.6400, 38.3480], [-77.5950, 38.3330], [-77.5880, 38.3000], [-77.6000, 38.2680], [-77.6500, 38.2480], [-77.7200, 38.2450], [-77.7700, 38.2650], [-77.7950, 38.3000]]


def road(pts, w=0.0005):
    L1, R1 = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dy = (b[0] - a[0]) * 0.785, b[1] - a[1]
        n = math.hypot(dx, dy) or 1
        ox, oy = -dy / n * w / 0.785, dx / n * w
        L1.append([round(x + ox, 5), round(y + oy, 5)])
        R1.append([round(x - ox, 5), round(y - oy, 5)])
    return dict(zone(L1 + R1[::-1], None, 0, None, "#8a6a3a"), op=0.55)


PIKE = [[-77.7900, 38.3400], [-77.7200, 38.3245], [-77.6950, 38.3200], [-77.6800, 38.3165], [-77.6560, 38.3115], [-77.6349, 38.3101], [-77.6000, 38.3040], [-77.5650, 38.2950], [-77.5340, 38.2900], [-77.4950, 38.2960], [-77.4605, 38.3017]]
PLANK = [[-77.6349, 38.3101], [-77.6230, 38.3010], [-77.6130, 38.2950], [-77.5950, 38.2850], [-77.5650, 38.2820], [-77.5340, 38.2900]]
ROADS = lambda: [road(PIKE), road(PLANK)]
WOOD = lambda text=None, on=None: dict(zone(WOODZ, text, 0, on, "#3f7d4f"), op=0.34, dy=-150)
BASE = lambda: [WOOD()] + ROADS()
BASEF = lambda: [dict(zone([[-77.7900, 38.3700], [-77.5600, 38.3700], [-77.5600, 38.2250], [-77.7900, 38.2250]], None, 0, None, "#3f7d4f"), op=0.22)] + ROADS()
# 북군
XI = lambda at=0, on=None, **kw: PHX([[-77.7030, 38.3225], [-77.6740, 38.3165]], US_C, 1, (3, 3, 3, 3), on, at, px=7, **kw)
MIDU = lambda at=0, on=None: PHX([[-77.6660, 38.3110], [-77.6380, 38.3010]], US_C, 1, (5, 5, 5), on, at, px=7)
EASTU = lambda at=0, on=None: PHX([[-77.6230, 38.3260], [-77.6260, 38.3040]], US_C, -1, (5, 6, 5), on, at, px=7)
UN = lambda at=0, on=None: [XI(at, on), MIDU(at, on), EASTU(at, on)]
UN2 = lambda at=0, on=None: [MIDU(at, on), EASTU(at, on)]
# 남군
LEEL = lambda at=0, on=None: [PHX([[-77.6110, 38.3130], [-77.6100, 38.3010]], CS_C, 1, (2, 2, 2), on, at, px=7), PHX([[-77.6400, 38.2890], [-77.6180, 38.2935]], CS_C, -1, (2, 2, 2), on, at, px=7)]
ATK = lambda at=0, on=None, **kw: PHX([[-77.7120, 38.3330], [-77.7105, 38.3115]], CS_C, -1, (6, 7, 7, 6), on, at, px=7, **kw)
JACKN = lambda at=0, on=None: PHX([[-77.6690, 38.3240], [-77.6670, 38.3060]], CS_C, -1, (6, 7, 6), on, at, px=7)
RT = [[-77.6160, 38.2940], [-77.6330, 38.2860], [-77.6480, 38.2820], [-77.6600, 38.2710], [-77.6760, 38.2660], [-77.6930, 38.2730], [-77.7050, 38.2860], [-77.7110, 38.2990], [-77.7200, 38.3100], [-77.7230, 38.3190], [-77.7170, 38.3235]]

V = {
    "us": {"center": [-76.6, 38.9], "span": 11.0}, "virg": {"center": [-77.25, 38.20], "span": 5.7}, "area": {"center": [-77.62, 38.37], "span": 0.86},
    "front": {"center": [-77.5850, 38.3080], "span": 0.46}, "field": {"center": [-77.6700, 38.2990], "span": 0.26}, "west": {"center": [-77.6900, 38.3170], "span": 0.15}, "mid": {"center": [-77.6450, 38.3030], "span": 0.16}, "furn": {"center": [-77.6460, 38.2900], "span": 0.17},
}
LAND = {"home": ["840", "124"], "foreign": []}
LEG_W = [{"icon": "ally", "text": "북군", "color": US_C}, {"icon": "enemy", "text": "남군", "color": CS_C}]
LEG_T = LEG_W + [{"icon": "line", "text": "길·숲·양군은 개략", "color": "#8a6a3a"}]


def mv(view, base, leg, scale, dem=False, tilt=0):
    def f(n, items, flight=None, vil=True, **kw):
        vis = {k: kw.pop(k) for k in ("counters", "counterTop", "tone", "stamp", "hud", "flightDur", "snow", "temp") if k in kw}
        if flight:
            vis["flight"] = flight
        sc(n, m(flight[0] if flight else view, view, (base() if vil else []) + items, tilt=tilt, **vis), legend=leg, scale=scale, **kw)
    return f


US = mv("us", lambda: [], LEG_W, "200 km")
VIRG = mv("virg", lambda: [], LEG_W, "50 km")
AREA = mv("area", lambda: [WOOD()], LEG_T, "10 km")
FRONT = mv("front", BASE, LEG_T, "5 km", False, 6)
FIELD = mv("field", BASEF, LEG_T, "2 km", False, 6)
WEST = mv("west", BASEF, LEG_T, "1 km", False, 6)
FURN = mv("furn", BASEF, LEG_T, "1 km", False, 6)
MIDV = mv("mid", BASEF, LEG_T, "1 km", False, 6)
A = lambda n, img, title, sub=None, vis=None, **kw: sc(n, ai(img, lower={"title": title, **({"sub": sub} if sub else {})}, **(vis or {})), label="재연 일러스트", **kw)
PHO = lambda n, key, text=None, on=None, pos="50% 12%", vis=None, my=0.75, **kw: sc(n, ph(key, pos=pos, marks=[mk(text, 0.8 if my > 0.7 else 0.5, 0.52 if my > 0.7 else my, on)] if text else None, **(vis or {})), label=plabel(key), **kw)
QUESTION = "왜 두 배가 넘는 적 앞에서\n군대를 둘로 나눴을까"
NI = {"tone": "night"}
MID = []
bd = lambda p, t, c="#111", at=0, on=None: badge(p, t, c, at, on=on, dy=1)

# ===== 제1막 · 콜드 오프닝 (사슴 떼 → 이만 명 → 쪼갠 군대 → 아군의 총 → 질문) =====
A(1, "deer_run", "숲에서 뛰쳐나온 사슴 떼", "저녁밥을 짓던 북군 진영", hook={"hud": [HUD("사슴 떼", "북군 진영으로 돌진", "1863년 5월 2일 저녁 · 미국 버지니아", on="저녁밥을", color=US_C)]}, src=[3, 9])
A(1, "rabbits", "토끼와 여우까지", "숲 가장자리", src=[9])
A(1, "laugh", "웃음을 터뜨린 병사들", "북군 제11군단", src=[3])
WEST(1, [XI(0), bd([-77.6880, 38.3120], "저녁 먹던 북군", US_C), dash_r([[-77.7220, 38.3225], [-77.7120, 38.3222], [-77.7050, 38.3220]], on="무엇을"), bd([-77.7180, 38.3300], "?", CS_C, on="무엇을")])
A(1, "burst_out", "사슴 뒤에서 나온 2만 명", "남군의 기습", vis={"counters": [cnt(20000, "명", "숲에서 나온 병력 (약)", on="이만", fmt="comma")]}, src=[3, 9])
WEST(1, [XI(0), ATK(0), bd([-77.6880, 38.3120], "경고는 여섯 번", "#111", on="몇 번이나")], src=[6])
A(1, "dismiss", "겁먹은 소리 아닌가", "경고를 들은 사령부", src=[1, 6])
sc(2, cmp("북군", "13만 명", "기습을 보낸 남군", "6만 명", "blue", "red"), src=[2, 9])
FIELD(1, [*UN(0), *LEEL(0), red_a(RT, on="쪼갰습니다", w=1.0), bd([-77.6900, 38.2790], "또 나눈 군대", CS_C, on="쪼갰습니다")], src=[1, 2])
sc(2, black("누가 봐도 미친 짓이었다?", "그 미친 짓이 통했다"), hook={"neg": {"text": "미친 짓", "on": "미친 짓이었을까요", "xOn": "아니"}})
A(2, "night_shot", "쏜 것은 적이 아니었다", "기습 4시간 뒤", vis=NI, src=[5, 9])
FIELD(1, [*UN(0), *LEEL(0), red_a(RT, 0, 1.0)], hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "숲에서 사슴이 뛰쳐나왔다", "sub": "챈슬러즈빌 전투 · 1863년", "at": 0, "q": pin("kurz")}, flash=True)
next_act()

# ===== 제2막 · 완벽한 계획 =====
A(3, "hooker_boast", "내 계획은 완벽하다", "북군 사령관의 큰소리", chapter={"num": "제2막", "title": "완벽한 계획"}, date="1863. 4월", clock="", sfx=SW(0), src=[2, 9])
PHO(2, "hooker", "싸움꾼 조", "싸움꾼", src=[2])
A(2, "union_host", "13만 대군", "북군 포토맥군", vis={"counters": [cnt(130000, "명", "후커가 이끈 병력 (약)", on="십삼만", fmt="comma")]}, src=[2, 9])
VIRG(1, [LOCK("frb", 0, "남군 6만 명"), bd([-77.35, 38.88], "북군 13만 명", US_C)], src=[2])
sc(2, cmp("북군 대포", "약 400문", "남군 대포", "약 220문", "blue", "red"), src=[2])
US(2, [dict(zone([[-80.2, 38.4], [-79.2, 39.1], [-77.6, 39.0], [-77.2, 38.4], [-76.4, 37.8], [-76.1, 36.9], [-76.1, 36.3], [-80.2, 36.3]], None, 0, "남과", CS_C), op=0.4), LOCK("dc", on="남과", text="북부 수도 워싱턴"), LOCK("rich", on="북으로", text="남부 수도 리치먼드")], date="1863. 봄", src=[14])
A(1, "enslaved", "노예로 살아야 했던 사람들", "남부의 목화밭", src=[14])
PHO(1, "lincoln", "노예 해방 선언", "노예", pos="50% 40%", date="1863. 1. 1", src=[14])
VIRG(2, [LOCK("dc", 0), LOCK("rich", 0), blue_a([[-77.05, 38.80], [-77.25, 38.55], [-77.42, 38.35]], on="바로", w=1.2), clash("frb", on="졌거든요", size=1.2)], date="1862", src=[14])
PHO(2, "fredburg", "프레더릭스버그의 돌격", "프레더릭스버그", pos="50% 45%", my=0.12, date="1862. 12. 13", src=[14])
PHO(1, "hooker2", "새 사령관", "새로", pos="50% 48%", date="1863. 1월", src=[2])
FRONT(3, [LOCK("frb", 0), PHX([[-77.4760, 38.3170], [-77.4700, 38.2830]], CS_C, -1, (5, 6, 5), None, 0, px=7), bd([-77.5150, 38.2780], "언덕 위의 남군", CS_C, on="언덕에"), blue_a([[-77.4250, 38.3100], [-77.4420, 38.3060], [-77.4570, 38.3020]], on="정면으로", w=1.2)], date="1863. 4월", src=[11])
AREA(1, [LOCK("frb", 0), bd([-77.5600, 38.2750], "앞에 4만 명", US_C, on="사만"), blue_a([[-77.50, 38.42], [-77.66, 38.50], [-77.78, 38.47], [-77.77, 38.39], [-77.70, 38.335], [-77.645, 38.315]], on="칠만여", w=1.3), bd([-77.6200, 38.4450], "7만여 명", US_C, on="칠만여")], src=[11])
sc(1, punch("앞문을 두드리고 뒷문으로", "후커의 작전"))
PHO(1, "march", "강 상류로 가는 북군", "상류로", pos="50% 50%", my=0.12, date="1863. 4월 말", src=[4])
PHO(1, "kelly", "강을 건너는 북군", "두 개의", pos="50% 32%", my=0.12, src=[4])
AREA(1, [LOCK("frb", 0, "남군"), LOCK("chan", on="남군의"), blue_a([[-77.78, 38.47], [-77.77, 38.39], [-77.70, 38.335], [-77.645, 38.315]], 0, 1.3)], date="1863. 4. 30", src=[4])
FRONT(2, [LOCK("frb", 0, "남군")], clip=CLIP("북군의 미드 장군", "우리가 리의 옆구리에 와 있는데\n[[리는 그걸 모른다]]", on="우리가"), src=[9])
PHO(1, "waud", "챈슬러즈빌의 북군", "완벽해", pos="50% 50%", my=0.12)
PHO(2, "forbes", "네거리의 벽돌집", "벽돌집", pos="50% 50%", my=0.12, src=[9, 10])
FRONT(3, [LOCK("chan", 0), bd([-77.6900, 38.2750], "와일더니스", "#2f6b40", on="와일더니스라고")], src=[1])
A(1, "stumps", "숯을 굽느라 베어 낸 숲", "옛 제철소의 땅", src=[1])
A(3, "thicket", "벽처럼 들어찬 덤불", "와일더니스의 숲", src=[1])
FRONT(3, [LOCK("chan", 0), blue_a([[-77.6250, 38.3080], [-77.6000, 38.3040], [-77.5700, 38.2960]], on="빠져나가야", w=1.5), bd([-77.5450, 38.3180], "트인 땅", "#7a4d17", on="트인")], src=[9])
PHO(2, "hooker", "갑자기 멈춰 선 사령관", "멈춰", date="1863. 5. 1", src=[4, 9])
next_act()

# ===== 제3막 · 과자 상자 위의 작전 =====
PHO(1, "lee", "로버트 리", "로버트", chapter={"num": "제3막", "title": "과자 상자 위의 작전"}, pauseBefore=0.5, date="1863. 4. 30", clock="", sfx=SW(0), src=[2])
FRONT(1, [LOCK("frb", 0, "리의 군대"), bd([-77.4850, 38.2680], "앞에 4만 명", US_C, on="사만"), bd([-77.6500, 38.3330], "등 뒤에 7만 명", US_C, on="칠만")], src=[11])
VIRG(1, [LOCK("frb", 0, "리의 군대"), bd([-77.05, 37.62], "롱스트리트 1만 5천 명", CS_C, on="롱스트리트"), dash_r([[-77.40, 38.20], [-77.28, 37.98], [-77.16, 37.78]], on="멀리")], src=[9])
sc(2, black("교과서의 답", "어서 물러나라"))
FRONT(1, [LOCK("frb", 0, "리의 군대"), dash_r([[-77.4700, 38.2850], [-77.4600, 38.2500], [-77.4500, 38.2150]], on="당연히")], src=[5])
A(1, "lee_stand", "물러나지 않은 장군", "로버트 리")
FRONT(2, [LOCK("frb", 0), PHX([[-77.4740, 38.3090], [-77.4710, 38.2900]], CS_C, -1, (3, 3, 3), None, 0, px=7), bd([-77.5000, 38.2780], "남은 1만 명", CS_C, on="만 명쯤만")], src=[9])
FRONT(2, [LOCK("frb", 0, "1만 명"), red_a([[-77.4800, 38.2950], [-77.5340, 38.2890], [-77.5900, 38.3000]], on="서쪽", w=1.6), LOCK("chan", 0, "북군 7만 명")], src=[9])
FRONT(2, [LOCK("chan", 0), clash([-77.5850, 38.3020], on="부딪쳤죠", size=1.3), blue_a([[-77.6250, 38.3080], [-77.6080, 38.3055], [-77.5930, 38.3030]], 0, 1.3), red_a([[-77.5400, 38.2900], [-77.5600, 38.2940], [-77.5780, 38.2990]], 0, 1.3)], date="1863. 5. 1", clock="한낮", sfx=FAR(0.2), src=[4, 9])
FRONT(1, [LOCK("chan", 0), bd([-77.6349, 38.2800], "북군 유리", US_C, on="북군이")], src=[9])
sc(2, punch("전군 돌아오라", "후커의 명령"), src=[9, 10])
A(2, "generals_shock", "이기고 있는데 왜?", "앞줄의 북군 장군들", src=[9, 10])
sc(2, doc("카우치 장군의 회고", ["우리 사령관은", "이미 진 사람이라고 믿으며", "물러나왔다"], "훗날의 기록", "북군 카우치 장군이 남긴 글의 요지"), src=[10])
FRONT(1, [LOCK("chan", 0), blue_a([[-77.5900, 38.3020], [-77.6080, 38.3050], [-77.6270, 38.3090]], on="숲속으로", w=1.6)], clock="오후", src=[9])
FIELD(1, [*UN(0), LOCK("camp", on="모닥불")], tone="night", clock="밤", src=[1])
A(1, "crackers", "과자 상자를 의자 삼아", "숲속의 마지막 회의", vis=NI, src=[1])
PHO(1, "lee", "로버트 리", "리였습니다", src=[1])
PHO(2, "jackson", "돌벽 잭슨", "돌벽이라고", src=[14])
PHO(2, "elder", "돌벽처럼 서 있던 장군", "돌벽처럼", pos="50% 8%", src=[14])
PHO(2, "lastmeet", "어떻게 하면 닿을 수 있겠소?", "닿을", pos="50% 12%", my=0.75, src=[5])
FIELD(1, [*UN(0), *LEEL(0), bd([-77.6450, 38.2930], "통나무 벽과 대포", US_C, on="통나무")], tone="night", src=[1])
PHO(1, "stuart", "기병대장 스튜어트", "스튜어트가", clock="자정 무렵", src=[1])
FIELD(2, [*UN(0), ring([-77.7030, 38.3225], 0.9, None, "#ffd400", on="서쪽"), bd([-77.7020, 38.3120], "텅 빈 끝", "#111", on="텅 비어")], tone="night", src=[1])
sc(1, black("문은 잠갔는데", "담장 끝이 뚫린 집"))
FIELD(2, [*UN(0), *LEEL(0), dash_r(RT, on="가로질러야")], counters=[cnt(19, "km", "돌아가야 할 길 (약)", on="이십")], tone="night", src=[1])
A(2, "map_dawn", "지도를 사이에 둔 두 사람", "전설이 된 대화", date="1863. 5. 2", clock="새벽", vis=NI, src=[13])
PHO(1, "lee", "무엇을 데리고 가겠소?", "무엇을", src=[13])
PHO(1, "jackson", "제 군단 전부입니다", "전부입니다", src=[13])
A(2, "lee_silent", "잠깐의 침묵", "모닥불 앞의 리", vis=NI, src=[13])
sc(2, cmp("잭슨이 데려갈 병력", "약 3만 명", "리에게 남는 병력", "약 1만 4천 명", "red", "red"), src=[1, 2])
FIELD(1, [*UN(0), *LEEL(0), bd([-77.6490, 38.3240], "7만 명", US_C, on="칠만"), bd([-77.6290, 38.2830], "1만 4천 명", CS_C, on="만 사천")], tone="night", src=[1, 2])
A(1, "lee_silent", "여러분이라면?", "리의 선택", vis=NI)
sc(2, punch("좋소. 그렇게 하시오", "리의 대답"), src=[5, 13])
FRONT(2, [LOCK("frb", 0, "1만 명"), *LEEL(0), bd([-77.6000, 38.2800], "1만 4천 명", CS_C), red_a(RT, on="나눈", w=1.2), bd([-77.6900, 38.2640], "3만 명", CS_C, on="나눈")], src=[1])
FIELD(1, [*UN(0), *LEEL(0), blue_a([[-77.6230, 38.3150], [-77.6150, 38.3080], [-77.6060, 38.2990]], on="밀고", w=1.6), blue_a([[-77.6450, 38.3030], [-77.6350, 38.2960], [-77.6250, 38.2860]], on="밀고", w=1.6)], tone="night", src=[1])
A(3, "sword_fall", "쓰러진 칼", "부관 롱의 회상", vis=NI, src=[5])
sc(2, black("칼은 왜 쓰러졌을까", "그 답은 다음 날 밤에"))
next_act()

# ===== 제4막 · 경고는 여섯 번 있었다 =====
MID.append(nid())
A(1, "jackson_march", "움직이기 시작한 잭슨", "숲길의 남군", chapter={"num": "제4막", "title": "경고는 여섯 번 있었다"}, pauseBefore=0.5, date="1863. 5. 2", clock="아침 7시 무렵", sfx=SW(0), src=[9])
A(1, "four_abreast", "네 줄로 선 3만 명", "좁은 숲길", src=[1, 5])
FIELD(2, [*UN(0), *LEEL(0), red_a(RT[:5], 0, 1.3)], counters=[cnt(10, "km", "행렬의 길이 (약)", on="십 킬로미터")], src=[5])
FIELD(2, [*UN(0), red_a(RT[:4], 0, 1.3), LOCK("hazel", on="들켰습니다")], clock="아침 8시 무렵", src=[9])
FURN(1, [LOCK("hazel", 0, "북군 정찰병"), red_a(RT[:4], 0, 1.3), ring([-77.6480, 38.2830], 0.5, None, "#ffd400", on="빈터에서")], src=[1, 9])
FURN(1, [LOCK("furn", 0), blue_a([[-77.6440, 38.2970], [-77.6455, 38.2920], [-77.6475, 38.2860]], on="대포가", w=1.0), red_a(RT[:4], 0, 1.3)], sfx=FAR(0.1), src=[1, 9])
PHO(1, "hooker2", "정확한 판단", "정확한", pos="50% 48%", src=[1])
FIELD(1, [*UN(0), red_a(RT, on="돌아가고", w=1.1)], src=[1, 6])
WEST(1, [XI(0), blue_a([[-77.6560, 38.3130], [-77.6680, 38.3150], [-77.6780, 38.3170]], on="경고를", w=0.9), bd([-77.6900, 38.3100], "경고 1", "#b8860b", on="경고를")], clock="아침 9시 반", src=[6])
PHO(1, "howard", "오른팔을 잃은 하워드", "오른팔을", pos="50% 33%", src=[6])
sc(2, doc("하워드의 답장", ["서쪽의 공격을 막을", "조치를 하고 있습니다"], "오전 10시 50분", "하워드가 후커에게 보낸 통신의 요지"), src=[6])
WEST(2, [XI(0), PHX([[-77.7070, 38.3255], [-77.7065, 38.3225]], US_C, 1, (2, 2), "서쪽을", 0, px=7), bd([-77.7080, 38.3310], "서쪽을 보는 연대 2개", US_C, on="연대"), bd([-77.6880, 38.3120], "모두 남쪽을 본다", US_C)], src=[1])
sc(1, black("첫 번째 경고", "그냥 흘러갔다"))
FIELD(2, [*UN(0), red_a(RT[:5], 0, 1.3), ring([-77.6600, 38.2710], 0.8, None, "#ffd400", on="남쪽으로")], clock="낮", src=[1, 9])
A(2, "retreat_belief", "리가 도망치고 있다", "북군의 착각", src=[1, 9])
PHO(3, "hooker", "지워 버린 판단", "지워", clock="오후", src=[1, 9])
FURN(1, [LOCK("furn", 0), blue_a([[-77.6450, 38.3000], [-77.6455, 38.2930], [-77.6475, 38.2850]], on="남쪽으로", w=1.7), MIDU(0)], src=[1, 9])
A(1, "taunt", "붙잡힌 남군 포로", "조지아의 병사들", vis={"counters": [cnt(300, "명", "포로 (약)", on="삼백")]}, src=[9])
A(3, "taunt", "기다려 봐라", "끌려가는 포로의 말", src=[9])
FURN(3, [LOCK("furn", 0), bd([-77.6660, 38.2960], "경고 2", "#b8860b", on="두 번째")], src=[9])
FIELD(2, [XI(0), EASTU(0), blue_a([[-77.6450, 38.3040], [-77.6460, 38.2940], [-77.6480, 38.2850]], on="꼬리를", w=2.0), bd([-77.6280, 38.2800], "2만 명", US_C, on="이만")], src=[1])
WEST(1, [XI(0), ring([-77.6650, 38.3140], 0.55, None, "#ffd400", on="이웃조차"), bd([-77.6700, 38.3080], "텅 빈 옆자리", "#111", on="이웃조차")], src=[1])
FIELD(1, [XI(0), red_a(RT[:8], 0, 1.3)])
PHO(1, "fitz", "피츠휴 리 장군", "기병", clock="오후 2시 무렵", src=[5, 9])
A(3, "resting_union", "총을 세워 두고 쉬는 북군", "잭슨이 본 장면", src=[9])
A(1, "jackson_watch", "말없이 바라본 잭슨", "언덕 위", src=[9])
WEST(2, [XI(0), red_a([[-77.7120, 38.3000], [-77.7030, 38.3080], [-77.6930, 38.3150]], on="여기서", w=1.0), bd([-77.6780, 38.3050], "여기서 치면 정면", "#111", on="정면이")], src=[5])
FIELD(2, [XI(0), red_a(RT[:8], 0, 1.0), red_a(RT[7:], on="삼 킬로미터쯤을", w=1.6)], src=[5])
A(1, "picket_listen", "숲에서 들려오는 소리", "북군의 앞줄 병사들", src=[6])
WEST(1, [XI(0), blue_a([[-77.7060, 38.3245], [-77.6950, 38.3225], [-77.6820, 38.3185]], on="쪽지를", w=0.9), bd([-77.6900, 38.3100], "경고 3", "#b8860b", on="쪽지를")], clock="오후 2시 45분", src=[6])
sc(3, doc("라이스 소령의 쪽지", ["적의 큰 부대가", "제 앞에 모이고 있습니다", "제발 막을 준비를 해 주십시오"], "오후 2시 45분", "북군 소령이 여단장에게"), src=[6])
WEST(1, [XI(0), blue_a([[-77.7040, 38.3245], [-77.6900, 38.3215], [-77.6740, 38.3180]], on="직접", w=1.2), bd([-77.6660, 38.3120], "하워드의 본부", US_C)], src=[6])
PHO(2, "howard", "그럴 군대는 없다", "없다", pos="50% 33%", src=[6])
A(2, "colonel_report", "세 번이나 찾아간 연대장", "사단 본부", src=[6])
A(4, "devens_dismiss", "그건 내가 안다", "사단장 데번스", src=[6])
WEST(1, [XI(0), bd([-77.6900, 38.3100], "경고 4 · 5", "#b8860b", on="네 번째")], src=[6])
WEST(2, [XI(0), ATK(on="이만")], counters=[cnt(3, "km", "공격선의 길이 (약)", on="삼 킬로미터에")], clock="오후 5시 무렵", src=[1, 9])
A(1, "forest_line", "숲속에 줄을 선 2만 명", "해 지기 2시간 전", src=[1, 5])
A(2, "pocket_watch", "준비됐소 로즈 장군?", "잭슨의 시계", src=[3, 5])
sc(2, punch("그럼 전진하시오", "잭슨의 명령"), src=[3, 5])
WEST(1, [XI(0), ATK(0), dash_r([[-77.7100, 38.3240], [-77.7040, 38.3230], [-77.6960, 38.3215]], on="튀어나옵니다"), bd([-77.6880, 38.3110], "경고 6", "#b8860b", on="여섯 번째")], sfx=PING(0.8))
next_act()

# ===== 제5막 · 사슴 뒤의 이만 명 =====
MID.append(nid())
A(2, "deer_run", "바로 그 사슴 떼", "북군 진영", chapter={"num": "제5막", "title": "사슴 뒤의 2만 명"}, pauseBefore=0.5, clock="오후 5시 넘어", sfx=SW(0), src=[3, 9])
A(1, "laugh", "아직 웃고 있는 병사들", "저녁 시간", src=[3])
A(2, "bugle", "숲속의 나팔 소리", "공격 신호", src=[1, 9])
A(1, "laugh_stop", "뚝 그친 웃음", "북군 진영")
WEST(1, [XI(0), ATK(0, run=90, runOn="뒤흔들었죠")], sfx=FAR(0.2), src=[1])
WEST(1, [XI(0), ATK(0, run=90), ring([-77.7080, 38.3225], 1.1, None, "#ffd400", on="화산이")], src=[9])
A(2, "grey_wall", "벽처럼 밀려온 회색 군복", "남군의 돌격", src=[3, 9])
WEST(2, [XI(0), red_a([[-77.7120, 38.3260], [-77.7000, 38.3240], [-77.6850, 38.3200]], on="옆구리부터", w=1.8), red_a([[-77.7110, 38.3170], [-77.6980, 38.3170], [-77.6840, 38.3150]], on="옆구리부터", w=1.8)], src=[6])
WEST(1, [XI(0), red_a([[-77.7140, 38.3235], [-77.7090, 38.3230], [-77.7040, 38.3225]], on="세 방향에서", w=1.4), red_a([[-77.7080, 38.3320], [-77.7045, 38.3290], [-77.7020, 38.3245]], on="세 방향에서", w=1.4), red_a([[-77.7080, 38.3130], [-77.7045, 38.3160], [-77.7020, 38.3205]], on="세 방향에서", w=1.4)], src=[6])
A(1, "rout", "동쪽으로 달아나는 행렬", "오렌지 가도", src=[1, 3])
A(4, "howard_flag", "깃발을 끼운 한팔 장군", "길을 막아선 하워드", src=[5])
WEST(1, [blue_a([[-77.6950, 38.3200], [-77.6800, 38.3170], [-77.6640, 38.3130]], 0, 2.2), ATK(0, run=170)], src=[3])
sc(2, black("싸우지도 않고 도망쳤다?", "사실과 다르다"), src=[6])
WEST(2, [LOCK("church", on="교회"), PHX([[-77.6790, 38.3250], [-77.6775, 38.3110]], US_C, 1, (3, 3, 3), None, 0, px=7), red_a([[-77.7060, 38.3225], [-77.6960, 38.3205], [-77.6840, 38.3185]], 0, 1.7)], counters=[cnt(20, "분", "교회 옆에서 버틴 시간", on="이십")], src=[3, 9])
A(1, "rally_line", "다시 세운 줄", "북군의 저항", src=[6])
A(3, "german_soldiers", "겁쟁이라고 불린 병사들", "북군 제11군단", src=[4, 6, 9])
PHO(1, "howard", "경고를 무시한 사령부", "사령부였는데", pos="50% 33%", src=[6])
WEST(1, [ATK(0, run=170)], counters=[cnt(2500, "명", "제11군단의 손실 (가까이)", on="이천오백", fmt="comma")], src=[3])
A(1, "hooker_porch", "저녁 바람을 쐬는 사령관", "챈슬러 하우스", clock="저녁 6시 무렵", src=[9])
FIELD(1, [*UN2(0), LOCK("chan", 0, "후커"), ATK(0, run=70), bd([-77.6800, 38.3050], "소리를 삼킨 숲", "#2f6b40", on="삼켜서")])
A(2, "spyglass", "저기 그들이 옵니다", "전해지는 이야기")
MIDV(3, [LOCK("chan", 0, "후커"), red_a([[-77.6760, 38.3130], [-77.6680, 38.3115], [-77.6590, 38.3100]], 0, 1.5), blue_a([[-77.6360, 38.3110], [-77.6430, 38.3105], [-77.6510, 38.3100]], on="막아라", w=1.6)], src=[3])
MIDV(1, [LOCK("chan", 0), PHX([[-77.6500, 38.3120], [-77.6495, 38.3040]], US_C, 1, (4, 4, 4), "대포", 0, px=7), red_a([[-77.6760, 38.3130], [-77.6680, 38.3115], [-77.6590, 38.3100]], 0, 1.5)], counters=[cnt(37, "문", "언덕에 늘어선 북군 대포", on="서른일곱")], src=[3])
FIELD(3, [*UN2(0), JACKN(0), bd([-77.6900, 38.3270], "뒤섞인 남군", CS_C, on="뒤섞여")], tone="night", clock="저녁 7시 넘어", src=[1, 3])
FIELD(2, [*UN2(0), *LEEL(0), red_a([[-77.7120, 38.3225], [-77.6950, 38.3190], [-77.6740, 38.3140]], 0, 2.0), JACKN(0)], counters=[cnt(3, "km", "2시간 만에 빼앗은 땅 (이상)", on="삼 킬로미터가")], tone="night", src=[12])
PHO(2, "jackson", "오늘 밤 끝내야 한다", "오늘", src=[1, 5])
FRONT(1, [*UN2(0), JACKN(0), red_a([[-77.6660, 38.3230], [-77.6400, 38.3420], [-77.6000, 38.3520]], on="끊으면", w=1.5), bd([-77.5750, 38.3600], "북군이 돌아갈 나루", US_C, on="돌아가는")], tone="night", src=[1, 5])
A(2, "moon_ride", "달빛 아래의 정찰", "잭슨과 참모들", vis=NI, clock="밤 9시 무렵", src=[5, 9])
PHO(2, "jackson", "말리는 부하", "말립니다", src=[5])
sc(3, doc("잭슨의 대답", ["위험은 끝났소", "적은 무너졌소"], "밤 9시 무렵", "참모에게 했다고 전해지는 말"), src=[2, 5])
sc(1, black("마지막 잘못된 판단"), src=[5])
next_act()

# ===== 제6막 · 어둠 속의 총소리 =====
MID.append(nid())
MIDV(1, [JACKN(0), LOCK("chan", 0), dash_r([[-77.6660, 38.3135], [-77.6600, 38.3125], [-77.6540, 38.3118]], on="나아갔습니다"), bd([-77.6590, 38.3190], "잭슨", CS_C, on="나아갔습니다")], tone="night", chapter={"num": "제6막", "title": "어둠 속의 총소리"}, pauseBefore=0.5, clock="밤 9시 넘어", sfx=SW(0), src=[5, 9])
A(2, "axes", "어둠 속의 도끼 소리", "통나무 벽을 쌓는 북군", vis=NI, src=[5])
MIDV(2, [JACKN(0), LOCK("chan", 0), dash_r([[-77.6540, 38.3118], [-77.6590, 38.3135], [-77.6650, 38.3140]], on="돌려"), bd([-77.6730, 38.3030], "모르는 아군", CS_C, on="몰랐다는")], tone="night", src=[1, 5])
A(2, "tense_line", "어둠을 노려보는 병사들", "노스캐롤라이나 제18연대", vis=NI, src=[5, 9])
sc(2, black("총소리 한 발", "그리고 말발굽 소리"), src=[9])
A(2, "volley", "적의 기병이다", "어둠 속의 사격", vis=NI, clock="밤 9시 반 무렵", src=[5, 9])
A(3, "brother_shout", "당신들은 아군을 쏘고 있소", "잭슨의 처남 모리슨", vis=NI, src=[9])
sc(3, punch("거짓말이다. 퍼부어라", None, "#FF3B30"), src=[9])
A(1, "volley", "두 번째 일제 사격", "숲길", vis=NI, src=[1, 9])
PHO(2, "wound", "쓰러진 잭슨", "세 발을", pos="50% 45%", my=0.12, src=[9])
A(2, "litter", "들것에 실린 장군", "포탄이 떨어지는 길", vis=NI, src=[9])
A(1, "hospital_tent", "새벽의 야전 병원", "와일더니스 주막 근처", vis=NI, date="1863. 5. 3", clock="새벽", src=[5])
A(1, "sword_fall", "쓰러졌던 칼", "하룻밤 전의 징조", vis=NI, src=[5])
PHO(2, "lee", "나는 오른팔을 잃었다", "오른팔을", src=[15])
FIELD(2, [JACKN(0), *UN2(0), *LEEL(0), bd([-77.6920, 38.3270], "지휘관을 잃은 3만 명", CS_C, on="뒤이어")], tone="night", src=[1, 9])
PHO(1, "stuart", "기병대장이 떠맡은 보병", "기병대장", src=[9])
FIELD(2, [JACKN(0), *UN2(0), *LEEL(0), ring([-77.6200, 38.2980], 1.3, None, "#ffd400", on="리였던")], tone="night", src=[1, 7])
FIELD(2, [JACKN(0), *UN2(0), *LEEL(0), bd([-77.6920, 38.3120], "스튜어트", CS_C, on="스튜어트의"), bd([-77.6160, 38.2850], "리", CS_C, on="리의"), bd([-77.6430, 38.3230], "사이에 낀 북군", US_C, on="사이에")], tone="night", src=[1, 7])
FIELD(2, [JACKN(0), *UN2(0), *LEEL(0), blue_a([[-77.5950, 38.3480], [-77.6100, 38.3380], [-77.6280, 38.3240]], on="새 부대까지", w=1.4), blue_a([[-77.6500, 38.3130], [-77.6560, 38.3140], [-77.6630, 38.3150]], on="부술", w=1.2)], tone="night", src=[7])
MIDV(3, [LOCK("hazel", on="헤이즐"), JACKN(0), *LEEL(0), MIDU(0)], tone="night", src=[7])
PHO(1, "sickles", "언덕을 지키는 시클스", "시클스", src=[7])
MIDV(2, [LOCK("hazel", 0), JACKN(0), *LEEL(0), red_a([[-77.6660, 38.3080], [-77.6590, 38.3030], [-77.6490, 38.2985]], on="총공격으로", w=1.7)], tone="night", src=[7])
A(2, "hill_empty", "스스로 내려가는 북군", "헤이즐 그로브", clock="해 뜰 무렵", src=[7])
MIDV(1, [mark([-77.6440, 38.2965], CS_C, text=None), bd([-77.6440, 38.2925], "헤이즐 그로브", "#7a4d17"), blue_a([[-77.6440, 38.2990], [-77.6430, 38.3030], [-77.6410, 38.3070]], 0, 1.7), bd([-77.6200, 38.3000], "누구의 명령인가", "#111", on="누가")], src=[7])
next_act()

# ===== 제7막 · 이긴 자가 잃은 것 =====
PHO(1, "hooker2", "명령을 내린 사람", "후커였습니다", pos="50% 48%", chapter={"num": "제7막", "title": "이긴 자가 잃은 것"}, pauseBefore=0.5, date="1863. 5. 3", clock="새벽", sfx=SW(0), src=[2, 7])
MIDV(2, [LOCK("hazel", 0), *LEEL(0), JACKN(0), bd([-77.6440, 38.2880], "두 번째 양보", US_C, on="두 번째로")], src=[2, 7])
A(2, "guns_hill", "언덕에 올라온 대포", "헤이즐 그로브의 남군 포병", vis={"counters": [cnt(30, "문", "언덕에 올린 남군 대포 (약)", on="서른")]}, src=[2, 7])
MIDV(1, [LOCK("chan", 0), mark([-77.6440, 38.2965], CS_C, text=None), bd([-77.6440, 38.2925], "헤이즐 그로브", "#7a4d17"), red_a([[-77.6670, 38.3140], [-77.6580, 38.3120], [-77.6470, 38.3105]], on="처참한", w=1.8), red_a([[-77.6440, 38.2990], [-77.6420, 38.3030], [-77.6380, 38.3075]], on="처참한", w=1.6), red_a([[-77.6140, 38.3000], [-77.6220, 38.3040], [-77.6300, 38.3080]], on="처참한", w=1.4)], clock="아침 6시 반", sfx=FAR(0.2), src=[7])
A(2, "forest_fire", "불타는 숲", "5월 3일 아침", src=[7])
MIDV(1, [LOCK("chan", 0)], counters=[cnt(20000, "명", "하루 동안 양쪽의 손실 (이상)", on="이만", fmt="comma")], src=[2])
A(1, "hooker_porch", "집 앞에 나온 후커", "챈슬러 하우스", clock="아침 9시 15분", src=[2])
A(3, "pillar_hit", "쪼개진 기둥", "정신을 잃은 사령관", src=[2, 7])
A(2, "lee_arrives", "불타는 집 앞의 리", "챈슬러즈빌", clock="오전 10시 무렵", src=[2, 7])
MIDV(2, [LOCK("chan", 0), red_a([[-77.6650, 38.3140], [-77.6520, 38.3115], [-77.6380, 38.3102]], 0, 1.7), red_a([[-77.6150, 38.2960], [-77.6230, 38.3020], [-77.6320, 38.3085]], 0, 1.7)], src=[7])
FRONT(2, [LOCK("frb", on="프레더릭스버그가"), LOCK("chan", 0, "리의 군대"), blue_a([[-77.4450, 38.3040], [-77.4750, 38.2980], [-77.5150, 38.2930]], on="언덕을", w=1.7)], clock="한낮", src=[7])
sc(3, punch("또 나눴다", "세 번째"), src=[7, 12])
FRONT(1, [bd([-77.6349, 38.3430], "북군 7만", US_C), PHX([[-77.6560, 38.3190], [-77.6160, 38.3190]], CS_C, -1, (3, 3, 3), None, 0, px=7), red_a([[-77.6250, 38.3050], [-77.5900, 38.2990], [-77.5480, 38.2910]], on="동쪽으로", w=1.6)], src=[7])
FRONT(2, [LOCK("salem", on="세일럼"), clash([-77.5250, 38.2900], on="가로막혔죠", size=1.2), blue_a([[-77.5060, 38.2920], [-77.5010, 38.3100], [-77.5050, 38.3340]], on="건너로", w=1.5)], date="1863. 5. 3~5", clock="", src=[2, 7])
PHO(2, "camp", "싸워 보지 못한 4만 명", "사만", pos="50% 50%", my=0.12, src=[8])
A(2, "council_night", "한밤의 회의", "북군 사령부", vis=NI, date="1863. 5. 4", clock="자정 무렵", src=[2])
FRONT(1, [LOCK("chan", 0), blue_a([[-77.6200, 38.3260], [-77.6000, 38.3430], [-77.5780, 38.3600]], on="건넜습니다", w=1.9)], date="1863. 5. 6", clock="새벽", src=[2, 5])
PHO(2, "lincoln", "나라가 뭐라고 하겠는가", "나라가", pos="50% 40%", date="1863. 5. 6", clock="", src=[2, 12])
FIELD(2, [*UN(0), *LEEL(0), red_a(RT, 0, 1.0)], hook={"question": {"text": QUESTION, "at": 1}}, date="1863. 5. 2")
FRONT(2, [LOCK("frb", 0, "북군 4만"), LOCK("chan", 0, "북군 7만"), blue_a([[-77.4600, 38.2960], [-77.4900, 38.2950], [-77.5250, 38.2930]], on="눌리는", w=1.6), blue_a([[-77.6250, 38.3080], [-77.5950, 38.3030], [-77.5620, 38.2960]], on="눌리는", w=1.6), bd([-77.5430, 38.2720], "첫째 · 가만히 있으면 진다", CS_C, on="첫째는")], src=[11])
FIELD(2, [*UN(0), *LEEL(0), bd([-77.6330, 38.2800], "둘째 · 숫자를 가린 숲", "#2f6b40", on="둘째는")], src=[1, 2])
PHO(3, "lee", "셋째 · 사람을 읽었다", "읽었던", src=[9])
sc(2, black("먼저 덤비지 않는다", "그 믿음 하나에 건 군대"))
WEST(2, [XI(0), ATK(0), bd([-77.6880, 38.3110], "경고 6번", "#b8860b", on="여섯")], src=[6])
sc(1, punch("정보가 아니라 귀가 부족했다"))
A(1, "after_field", "이긴 쪽은 행복했을까", "전투가 끝난 들판", date="1863. 5월")
sc(2, cmp("북군의 손실", "1만 7천 명 · 13%", "남군의 손실", "1만 3천 명 · 22%", "blue", "red"), src=[8])
VIRG(1, [LOCK("dc", 0), LOCK("rich", 0), blue_a([[-77.0, 39.15], [-77.05, 38.95], [-77.2, 38.65]], on="다시", w=1.6)], src=[8])
PHO(1, "jackson", "채울 수 없는 한 사람", "채울", src=[8])
VIRG(1, [LOCK("guinea", 0, "잭슨이 숨진 곳")], date="1863. 5. 10", src=[4, 16])
PHO(2, "shrine", "잭슨이 숨진 집", "마지막", pos="50% 50%", my=0.12, src=[4])
PHO(1, "arm", "잭슨의 왼팔 무덤", "왼팔은", pos="50% 50%", my=0.12, date="", src=[16])
PHO(2, "lee", "위험한 믿음", "위험한", date="1863. 6월", src=[8])
sc(2, m("north", "north", [LOCK("chan", 0), red_a([[-77.70, 38.38], [-78.15, 38.90], [-77.95, 39.45], [-77.35, 39.78]], on="북쪽으로", w=1.5), LOCK("gett", on="게티즈버그였죠")]), legend=LEG_W, scale="50 km", date="1863. 7. 1", src=[8])
PHO(2, "gettp", "숲도 잭슨도 없는 들판", "잭슨도", pos="50% 50%", my=0.12, date="1863. 7. 3", src=[8])
sc(1, cmp("챈슬러즈빌", "눈부신 승리", "게티즈버그", "가장 큰 패배", "red", "blue"), date="", src=[8])
FIELD(1, [LOCK("chan", 0)], date="")
sc(1, cmp("리의", "도박", "후커의", "망설임", "red", "blue"))
A(2, "field_now", "오늘날의 챈슬러즈빌 숲", "버지니아")
sc(2, {"type": "endcard", "title": "이름 없이 그 숲에 남은 사람들을 기억하며", "q": pin("chouse")}, tail=1.0)
V["north"] = {"center": [-77.60, 38.98], "span": 6.3}
assert CUR["i"] == len(ACTS[CUR["act"]]) and CUR["act"] == len(ACTS) - 1, CUR

# ===== 그림 프롬프트 (긍정 묘사만 · 막대 문구 금지) =====
ERA = "Cinematic photorealistic historical reenactment, year 1863, American Civil War, Virginia, natural film color, 35mm documentary still, "
UNI = "Union infantry soldiers in dark navy blue wool coats, light blue trousers and dark blue forage caps"
CON = "Confederate infantry soldiers in worn grey and butternut brown jackets and wide brimmed slouch hats, carrying long rifled muskets"
HOO = "a tall handsome clean shaven forty-eight year old Union general with wavy light hair, in a dark navy blue double breasted frock coat with gold buttons"
LEE = "a dignified fifty-six year old Confederate general with a full grey beard and grey hair, in a plain grey double breasted frock coat and a grey felt hat"
JAC = "a lean thirty-nine year old Confederate general with a full dark brown beard and intense blue eyes, in a worn grey double breasted frock coat and a grey cap"
HOW = "a thirty-two year old bearded Union general whose empty right coat sleeve is pinned up, in a dark navy blue frock coat with gold buttons"
END = ", authentic American Civil War clothing and equipment, calm restrained scene, clean simple background, clean image without any writing or symbols."
AI = {
    "deer_run": ERA + "a wild white-tailed deer with antlers galloping at full speed on the ground straight toward the camera across a grassy forest clearing, more deer running on the ground behind it, white canvas tents and a small cooking fire at the side, two startled adult soldiers in dark navy blue coats stepping back, golden evening light, motion blur, realistic wildlife photography" + END,
    "rabbits": ERA + "ground level wildlife photograph, three brown wild rabbits running fast through grass out of a dark forest edge toward the camera, a red fox running behind them, golden evening light, animals only" + END,
    "laugh": ERA + "a group of young " + UNI + " sitting around a cooking fire with tin cups and iron pots, laughing and pointing to the side, evening light" + END,
    "burst_out": ERA + "a long dense line of " + CON + " charging out of a dark green forest toward the camera, mouths open shouting, evening light" + END,
    "dismiss": ERA + "two smiling bearded adult Union generals in dark navy blue frock coats with brass buttons sitting at a field table in front of a white canvas tent, bareheaded, one waves his hand dismissively, a tired adult Union soldier in a dark blue sack coat stands before them seen from behind, daylight" + END,
    "night_shot": ERA + "night, moonlit narrow forest road, silhouettes of several officers on horses facing a line of bright orange musket flashes among dark trees, white smoke" + END,
    "hooker_boast": ERA + "medium shot with space above his head, a tall clean shaven forty-eight year old Union general with wavy light hair in a dark navy blue double breasted frock coat with brass buttons, smiling confidently with his arms crossed, rows of plain white canvas tents and green hills behind him, bright spring day" + END,
    "union_host": ERA + "wide aerial view of an enormous army camp with thousands of white tents in neat rows on green hills and long columns of soldiers in dark blue, bright spring day" + END,
    "enslaved": ERA + "respectful documentary view from behind of African American men and women in worn simple work clothes walking home across a wide cotton field at dusk, quiet and dignified" + END,
    "thicket": ERA + "a lone Union soldier in a dark blue coat and forage cap pushing through an extremely dense wall of thorny brambles and thin young trees, barely able to see ahead, dim green light" + END,
    "stumps": ERA + "a strange dense young forest of thin trees and brambles growing among many old cut tree stumps, a ruined old stone iron furnace, gloomy light, no people" + END,
    "lee_stand": ERA + LEE + " standing on a hill beside a light grey horse, calmly looking into the distance, morning mist, river valley below" + END,
    "generals_shock": ERA + "three Union generals in dark navy blue frock coats on horses in an open green field, staring at a messenger in disbelief, one throwing up his hands" + END,
    "crackers": ERA + "night, forest clearing with a small campfire, two bearded Confederate generals in grey uniforms with brass buttons sitting on low wooden crates and leaning toward each other in quiet talk, the older one has white hair and a white beard and is bareheaded, the younger one has a dark brown beard and is bareheaded, warm firelight on their faces" + END,
    "map_dawn": ERA + "before dawn, " + LEE + " and " + JAC + " leaning over a blank map on a wooden box beside a dying campfire in the forest, blue light, lantern" + END,
    "lee_silent": ERA + "night, close portrait of " + LEE + " looking down in silent thought, warm campfire light on his face, dark forest behind" + END,
    "sword_fall": ERA + "night, close view of a cavalry sword in its dark scabbard lying flat on dry brown leaves at the foot of a large pine tree, warm glow of a small campfire behind, quiet forest, empty of people" + END,
    "jackson_march": ERA + "a lean Confederate general with a full dark brown beard in a grey double breasted frock coat and a soft grey forage cap riding a small brown horse, followed by a column of Confederate soldiers in grey jackets and soft brown slouch hats on a narrow forest track, early morning sunlight through trees" + END,
    "four_abreast": ERA + "a very long column of " + CON + " marching four abreast along a narrow dirt track through dense green forest, seen from slightly above, dust" + END,
    "retreat_belief": ERA + "two Union officers in dark navy blue frock coats on a hilltop pointing at a distant column of soldiers walking away into a green forest, satisfied smiles" + END,
    "taunt": ERA + "close view of a bearded Confederate prisoner in a worn brown jacket and slouch hat grinning over his shoulder at a guard in a dark blue coat" + END,
    "resting_union": ERA + "seen from a hilltop through leaves, " + UNI + " resting in a wide clearing, playing cards and writing letters beside stacked muskets and white tents, sunny afternoon" + END,
    "jackson_watch": ERA + "close portrait of " + JAC + " on horseback behind green leaves, staring intently into the distance, lips slightly parted, afternoon light" + END,
    "picket_listen": ERA + "two bearded adult Union soldiers in dark navy blue sack coats and soft dark blue forage caps kneeling behind a fallen log at the edge of a dense dark forest, listening nervously, holding long muskets" + END,
    "colonel_report": ERA + "an anxious Union colonel in a dark blue frock coat explaining urgently and pointing toward the forest, in front of a small wooden farmhouse, afternoon" + END,
    "devens_dismiss": ERA + "a stern clean shaven middle aged Union general with a mustache sitting on a farmhouse porch chair, shaking his head and raising one palm to refuse, a worried officer standing before him" + END,
    "forest_line": ERA + "a silent long line of " + CON + " standing shoulder to shoulder among dense green trees, waiting, low golden sunlight between trunks" + END,
    "pocket_watch": ERA + JAC + " on a small brown horse in the forest looking down at an open gold pocket watch in his hand, another mounted officer in grey beside him, golden evening light" + END,
    "bugle": ERA + "close side view of an adult bearded Confederate soldier in a grey wool jacket and a soft grey forage cap blowing a brass bugle among dense green trees, golden evening light" + END,
    "laugh_stop": ERA + "close view of four bearded adult Union soldiers in dark navy blue sack coats beside a cooking fire, suddenly silent with fear, all staring wide eyed toward the forest, evening light" + END,
    "grey_wall": ERA + "a massive dense line of hundreds of Confederate soldiers in light grey and butternut brown jackets and soft slouch hats bursting out of a green forest edge into a clearing, rifles in hand, white smoke, low golden evening sun, wide shot" + END,
    "rout": ERA + "a chaotic crowd of Union soldiers in dark blue running along a dirt road together with horses, covered wagons and brown cattle, dust and smoke, evening light" + END,
    "howard_flag": ERA + "wide shot seen from behind, a lone Union general in a dark navy blue frock coat on a brown horse standing in the middle of a dirt road, facing a huge crowd of fleeing soldiers in dark blue who run toward him through smoke and dust, golden evening light" + END,
    "rally_line": ERA + "a firm line of " + UNI + " kneeling and standing with muskets behind a low earth bank beside a small wooden church, white smoke, evening" + END,
    "german_soldiers": ERA + "group portrait of serious bearded immigrant " + UNI + " standing together in a camp, tired dignified faces, soft light" + END,
    "hooker_porch": ERA + HOO + " sitting relaxed in a chair on the wide porch of a large red brick house with white columns, two young officers beside him, calm evening light" + END,
    "spyglass": ERA + "a bearded Union officer in a dark navy blue frock coat holding a long brass telescope to one eye with both hands, standing on a dirt road between green trees, golden evening light, side view" + END,
    "moon_ride": ERA + "night, full moon above a dark forest, seen from behind, five Confederate officers in long grey coats and soft slouch hats riding horses slowly along a pale narrow dirt road between tall trees" + END,
    "axes": ERA + "night, Union soldiers in dark blue swinging axes and piling logs into a low wall in a dark forest, lantern light" + END,
    "tense_line": ERA + "night, a line of nervous " + CON + " kneeling in dark underbrush aiming into the darkness, moonlight on their faces" + END,
    "volley": ERA + "night, a long row of bright orange musket flashes and white smoke in a dark forest, seen from the side, silhouettes of kneeling soldiers" + END,
    "brother_shout": ERA + "night, a bearded young Confederate cavalry officer in a grey frock coat with two rows of brass buttons and a soft wide brimmed felt hat, standing on a moonlit forest road with one arm raised high, shouting, musket smoke behind him" + END,
    "litter": ERA + "night, four soldiers in grey carrying a covered stretcher on their shoulders along a dark forest road, seen from behind, distant flashes of light" + END,
    "hospital_tent": ERA + "a large white canvas tent glowing from warm lantern light inside, seen from outside in a dark forest clearing before dawn, a wooden covered wagon beside it, quiet, empty of people" + END,
    "hill_empty": ERA + "dawn, a column of Union soldiers in dark blue and horse drawn cannons walking down from a broad open grassy hilltop surrounded by forest, mist" + END,
    "guns_hill": ERA + "a long row of bronze cannons with large wooden wheels on an open grassy hilltop, Confederate gunners in grey working, white smoke, morning sun" + END,
    "forest_fire": ERA + "ground level view of dry leaves and brambles burning with low orange flames in a dense forest of thin trees, thick drifting smoke, a lost dark blue forage cap lying on the ground, empty of people" + END,
    "pillar_hit": ERA + "a tall white wooden porch column of a red brick mansion broken in the middle and leaning over, splintered white wood pieces and a cloud of dust on the porch floor, morning light, empty of people" + END,
    "lee_arrives": ERA + LEE + " riding a light grey horse through smoke in front of a burning large brick house, cheering soldiers in grey raising their hats" + END,
    "council_night": ERA + "night, inside a large tent, five Union generals in dark navy blue frock coats around a table with one lantern and a blank map, arguing, tense faces" + END,
    "after_field": ERA + "a quiet smoky forest clearing after a battle at sunset, broken trees, an abandoned cannon wheel and a lost forage cap on the grass, no people" + END,
    "field_now": "Cinematic photo, a quiet green forest of thin trees in Virginia with an old bronze cannon on wooden wheels in a grassy clearing, soft morning light, no people, clean image without any writing or symbols.",
    # 썸네일 배경: 밝고 선명 · 무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical illustration, year 1863, American Civil War, bright clear daylight, blue sky with white clouds at the top, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: realistic wildlife photography style, one big brown stag with large antlers galloping on the ground straight toward the camera in the lower center, four more deer running on the grass beside it, behind them a huge line of soldiers in light grey jackets and brown slouch hats running out of a bright green forest edge. Clean image, no writing.",
    "thumb_bg2": "Epic historical illustration, year 1863, American Civil War, bright clear daylight, blue sky with white clouds at the top, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a dignified general with a grey beard in a grey coat and grey hat on a white horse in the lower center, two long columns of soldiers in grey marching away from him to the left and to the right through green fields. Clean image, no writing.",
    "thumb_bg3": "Epic historical illustration, year 1863, American Civil War, bright clear daylight, blue sky with white clouds at the top, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: seen from above, a huge army of soldiers in dark blue with white tents in a green clearing in the lower half, a wall of soldiers in grey charging out of the forest on the left side. Clean image, no writing.",
}

# 얼굴이 위쪽에 있는 그림은 위를 살려 자른다
for _s in S:
    if _s["visual"]["type"] == "ai":
        _s["visual"].setdefault("pos", "50% 12%")

used = {s["visual"]["img"] for s in S if s["visual"]["type"] == "ai"}
assert not used - set(AI), used - set(AI)
assert not {k for k in AI if not k.startswith("thumb_")} - used, {k for k in AI if not k.startswith("thumb_")} - used

# ===== 검사 =====
co = [s["visual"]["type"] for s in S if s["act"] == 1]
assert all(a != b for a, b in zip(co[2:], co[3:])), co  # 첫 세 장면은 사슴→토끼→웃음으로 빠르게 이어 붙임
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
board = {"title": "숲에서 사슴이 뛰쳐나왔다: 챈슬러즈빌 전투", "subtitle": "두 배의 적 앞에서 군대를 쪼갠 장군 · 1863년",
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
