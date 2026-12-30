# EP25 (한국어 《격전의 세계사》) 아우스터리츠 전투 (1805) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식 + DocuKit + 승현 eleven_v3 · 롱폼·후킹·말투 표준 · 자막 영구 규칙(sub_max 18 · sub_ideal 14)
# 전장: 프라첸 고지(동) ↔ 골트바흐 개울(서) ↔ 텔니츠·소콜니츠·옛 연못(남) — 개울·연못·언덕 윤곽·양군은 모식
# 색: 프랑스군 파랑 · 연합군(러시아·오스트리아) 빨강

SUBS_EP = [
    ("천팔백오년", "1805년"), ("만 육천 명", "1만 6천 명"), ("십오 분", "15분"), ("이십 분", "20분"), ("몇십 분", "몇십 분"), ("이십만 명", "20만 명"), ("천 킬로미터", "1,000km"), ("백십 킬로미터", "110km"),
    ("시월에는", "10월에는"), ("십일월에는", "11월에는"), ("예순 살", "60살"), ("스물일곱 살", "27살"), ("팔만 오천 명", "8만 5천 명"), ("대포 열여덟 문", "대포 18문"), ("두 번 반", "2번 반"),
    ("십이월 이십육일", "12월 26일"), ("십이월 일일", "12월 1일"), ("십이월 이일", "12월 2일"), ("십이월의", "12월의"), ("일 년이", "1년이"), ("아침 일곱 시", "아침 7시"), ("한 개 연대", "1개 연대"), ("한 시간만", "1시간만"),
    ("아홉 시가", "9시가"), ("사만 명", "4만 명"), ("여덟 시 사십오 분", "8시 45분"), ("두 시간쯤", "2시간쯤"), ("오전 열한 시", "오전 11시"), ("오후 한 시", "오후 1시"), ("이백 명", "200명"),
    ("이만 칠천 명", "2만 7천 명"), ("이만 명", "2만 명"), ("서른여덟 문", "38문"), ("백 마리", "100마리"), ("삼분의 일", "3분의 1"), ("구천 명", "9천 명"), ("천삼백 명", "1,300명"), ("오후 네 시 반", "오후 4시 반"), ("칠 년 뒤", "7년 뒤"),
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


# 사진: 사진 후보 수집(2026-12-30)에서 실제로 보고 고른 것만
PH = {
    "gerard": ("File:François Pascal Simon Gérard - La bataille d'Austerlitz. 2 decembre 1805.jpg", "아우스터리츠 전투 · 프랑수아 제라르 · 1810년", ("아우스터리츠 전투", "프랑수아 제라르 · 1810년")),
    "gerard2": ("File:La bataille d'Austerlitz. 2 decembre 1805 (François Gérard).jpg", "아우스터리츠 전투 · 프랑수아 제라르 · 1810년", ("아우스터리츠 전투", "프랑수아 제라르 · 1810년")),
    "bacler": ("File:Bacler d’Albe, Eve of the Battle of Austerlitz.jpg", "전투 전날 밤 · 바클레 달브 · 1808년 무렵", ("아우스터리츠 전투 전날 밤", "바클레 달브 · 1808년 무렵")),
    "lejeune": ("File:Austerlitz-lejeune.jpg", "전투 전날의 야영지 · 루이 프랑수아 르죈 · 1808년", ("전투 전날의 야영지", "루이 프랑수아 르죈 · 1808년")),
    "eagle": ("File:Willewalde - Czar's Guard capture 4th line regiment's standard at Austerlitz.jpg", "독수리 깃발을 빼앗는 러시아 근위 기병 · 빌레발데 · 1884년", ("독수리를 빼앗는 러시아 근위 기병", "보그단 빌레발데 · 1884년")),
    "gros": ("File:Gros - Entrevue - 1812.jpg", "나폴레옹과 프란츠의 만남 · 앙투안 장 그로 · 1812년", ("나폴레옹과 프란츠의 만남", "앙투안 장 그로 · 1812년")),
    "kutuzov": ("File:Portrait of Mikhail Kutuzov.jpg", "미하일 쿠투조프 초상 · 19세기", ("미하일 쿠투조프", "초상화 · 19세기")),
    "alex": ("File:George Dawe (manner of) - Portrait of Tsar Alexander I of Russia.jpg", "러시아 황제 알렉산드르 1세 · 조지 도 화풍 · 19세기", ("알렉산드르 1세", "조지 도 화풍 · 19세기")),
    "nap": ("File:Napoleon I of France by Andrea Appiani.jpg", "나폴레옹 · 안드레아 아피아니 · 1805년", ("나폴레옹", "안드레아 아피아니 · 1805년")),
    "naphorse": ("File:Carle Vernet - Equestrian Portrait of Emperor Napoleon I - WGA24722.jpg", "말을 탄 나폴레옹 · 카를 베르네", ("말을 탄 나폴레옹", "카를 베르네 · 19세기 초")),
    "francis": ("File:Joseph Kreutzinger - Emperor Francis I of Austria, pair.jpg", "오스트리아 황제 프란츠 · 요제프 크로이칭거", ("오스트리아 황제 프란츠", "요제프 크로이칭거 · 19세기 초")),
    "david": ("File:Jacques-Louis David, The Coronation of Napoleon.jpg", "나폴레옹의 대관식 · 자크 루이 다비드 · 1805~1807년", ("나폴레옹의 대관식", "자크 루이 다비드 · 1805~1807년")),
    "mohyla": ("File:Mohyla miru 1.jpg", "평화의 무덤 기념탑 · 체코 프라체", ("평화의 무덤 기념탑", "체코 프라체 · 오늘날")),
    "cuir": ("File:1805 Napoleon at Austerlitz.jpg", "아우스터리츠의 기병 · 에르네스트 메소니에 원화", ("아우스터리츠의 기병", "메소니에 원화 · 19세기")),
    "mamluk": ("File:Myrbach-Charge of the Mamluks.jpg", "근위 맘루크 기병의 돌격 · 펠리시앙 미르바흐", ("근위 맘루크 기병의 돌격", "펠리시앙 미르바흐 · 19세기 말")),
    "soult": ("File:Jean-de-Dieu Soult - Wächter.jpg", "술트 원수 · 19세기 초상", ("술트 원수", "초상화 · 19세기")),
    "davout": ("File:Louis nicolas davout.jpg", "다부 원수 · 19세기 초상", ("다부 원수", "초상화 · 19세기")),
    "ulm": ("File:Charles Thévenin - Reddition de la ville d'Ulm (2).jpg", "울름의 항복 · 샤를 테브냉 · 19세기 초", ("울름의 항복", "샤를 테브냉 · 19세기 초")),
    "retreat": ("File:Napoleons retreat from Moscow by Adolph Northen.jpg", "모스크바에서 물러나는 나폴레옹 · 아돌프 노르텐 · 1851년", ("모스크바에서 물러나는 나폴레옹", "아돌프 노르텐 · 1851년")),
}

# ===== 좌표 (경도, 위도) — 마을은 오늘날 위치, 개울·옛 연못·언덕 윤곽·양군은 개략 =====
P = {
    "paris": [2.352, 48.857, "파리"], "boul": [1.61, 50.73, "불로뉴"], "strasb": [7.75, 48.58, "라인강"], "ulm": [9.99, 48.40, "울름"], "wien": [16.37, 48.21, "빈"], "brno": [16.608, 49.195, "브르노"],
    "olm": [17.25, 49.594, "올뮈츠"], "iglau": [15.59, 49.396, "이글라우"], "field": [16.77, 49.14, "싸움터"], "berlin": [13.40, 52.52, "베를린"], "pressb": [17.107, 48.144, "프레스부르크"],
    "slavkov": [16.8765, 49.1533, "아우스터리츠"], "prace": [16.7660, 49.1410, "프라첸 마을"], "tel": [16.7170, 49.1020, "텔니츠"], "sok": [16.7215, 49.1150, "소콜니츠"], "kob": [16.7340, 49.1310, "코벨니츠"],
    "pun": [16.7420, 49.1500, "푼토비츠"], "santon": [16.7585, 49.1925, "산톤"], "zuran": [16.7380, 49.1800, "나폴레옹"], "aug": [16.7570, 49.1050, "아우예즈트"],
    "peakS": [16.7630, 49.1285, "남쪽 봉우리"], "peakN": [16.7840, 49.1510, "북쪽 봉우리"],
}
FR_C, AL_C, OR_C = "#1f5fbf", "#c9242c", "#3f7d4f"
GOLD = [[16.7580, 49.1760], [16.7530, 49.1680], [16.7455, 49.1580], [16.7420, 49.1500], [16.7390, 49.1400], [16.7330, 49.1300], [16.7255, 49.1190], [16.7205, 49.1100], [16.7165, 49.1010], [16.7110, 49.0950]]  # 골트바흐 개울 (모식)
PONDS = [[[16.7230, 49.0965], [16.7330, 49.0985], [16.7470, 49.0975], [16.7560, 49.0930], [16.7500, 49.0870], [16.7370, 49.0850], [16.7270, 49.0880]],
         [[16.6930, 49.0930], [16.7030, 49.0955], [16.7130, 49.0935], [16.7120, 49.0870], [16.7000, 49.0845], [16.6920, 49.0880]]]  # 옛 자찬·메니츠 연못 (모식 · 오늘날 사라짐)


def ell(cx, cy, a, b, rot, n=28):
    out = []
    for i in range(n):
        th = 2 * math.pi * i / n
        x, y = a * math.cos(th), b * math.sin(th)
        r = math.radians(rot)
        out.append([round(cx + (x * math.cos(r) - y * math.sin(r)) / math.cos(math.radians(49.1)), 5), round(cy + x * math.sin(r) + y * math.cos(r), 5)])
    return out


HILLZ = ell(16.7745, 49.1395, 0.0200, 0.0080, 57)
BASE = lambda: [dict(zone(HILLZ, None, 0, None, "#a9783c"), op=0.42)] + [dict(zone(p, None, 0, None, "#4f86b8"), op=0.75) for p in PONDS]
HLAB = lambda at=0, on=None: badge([16.8110, 49.1460], "프라첸 고지", "#7a4d17", at, on=on, dy=1)
VIL = lambda at=0, on=None: [LOCK("tel", at, on=on), LOCK("sok", at, on=on)]
# 프랑스군 (정면 동쪽 = 북→남 path, face -1) · 연합군 (정면 서쪽 = face 1)
SOULT = lambda at=0, on=None, **kw: PHX([[16.7520, 49.1570], [16.7440, 49.1400]], FR_C, -1, (4, 5, 5, 4), on, at, px=7, **kw)
LANN = lambda at=0, on=None, **kw: PHX([[16.7690, 49.1900], [16.7650, 49.1760]], FR_C, -1, (4, 5, 4), on, at, px=7, **kw)
RESV = lambda at=0, on=None: PHX([[16.7440, 49.1780], [16.7400, 49.1670]], FR_C, -1, (4, 4, 4), on, at, px=6)
THIN = lambda at=0, on=None: [PHX([[16.7185, 49.1190], [16.7170, 49.1125]], FR_C, -1, (2, 2, 2), on, at, px=6), PHX([[16.7135, 49.1050], [16.7120, 49.0990]], FR_C, -1, (2, 2, 2), on, at, px=6)]
DAV = lambda at=0, on=None, **kw: PHX([[16.7130, 49.1200], [16.7070, 49.1010]], FR_C, -1, (5, 5, 5), on, at, px=7, **kw)
ONHILL = lambda at=0, on=None, **kw: PHX([[16.7600, 49.1270], [16.7760, 49.1530]], AL_C, -1, (5, 6, 6, 5), on, at, px=8, **kw)
ALN = lambda at=0, on=None: PHX([[16.8050, 49.1760], [16.8080, 49.1900]], AL_C, -1, (4, 5, 4), on, at, px=7)
GRD = lambda at=0, on=None: PHX([[16.8120, 49.1560], [16.8180, 49.1660]], AL_C, -1, (4, 4, 4), on, at, px=7)
AL4 = lambda at=0, on=None: PHX([[16.7760, 49.1420], [16.7810, 49.1500]], AL_C, -1, (5, 5, 5), on, at, px=7)
ALS = lambda at=0, on=None, **kw: [PHX([[16.7225, 49.1005], [16.7260, 49.1085]], AL_C, -1, (6, 7, 6), on, at, px=8, **kw), PHX([[16.7275, 49.1110], [16.7320, 49.1200]], AL_C, -1, (6, 7, 6), on, at, px=8, **kw)]
DOWN1 = [[16.7650, 49.1290], [16.7520, 49.1180], [16.7370, 49.1090], [16.7230, 49.1035]]
DOWN2 = [[16.7720, 49.1380], [16.7570, 49.1290], [16.7400, 49.1210], [16.7270, 49.1155]]
UPS = [[16.7450, 49.1390], [16.7540, 49.1340], [16.7625, 49.1295]]
UPN = [[16.7500, 49.1540], [16.7650, 49.1540], [16.7820, 49.1515]]
DAVR = [[16.40, 48.25], [16.45, 48.50], [16.52, 48.80], [16.63, 49.02], [16.705, 49.105]]

V = {
    "euro": {"center": [10.5, 48.4], "span": 26.0}, "east": {"center": [16.5, 48.92], "span": 7.0}, "area": {"center": [16.75, 49.05], "span": 2.6},
    "field": {"center": [16.7650, 49.1425], "span": 0.41}, "hill": {"center": [16.7660, 49.1420], "span": 0.20}, "south": {"center": [16.7340, 49.1060], "span": 0.22},
}
LAND = {"home": ["250", "276", "040", "203", "703", "348", "616", "756", "380", "056", "528", "442", "705", "191", "826", "208", "438", "724"], "foreign": []}
LEG_W = [{"icon": "ally", "text": "프랑스군", "color": FR_C}, {"icon": "enemy", "text": "러시아·오스트리아군", "color": AL_C}]
LEG_T = LEG_W + [{"icon": "line", "text": "개울·연못·양군은 개략", "color": "#5f8fc4"}]


def mv(view, base, leg, scale, dem=False, tilt=0):
    def f(n, items, flight=None, vil=True, **kw):
        vis = {k: kw.pop(k) for k in ("counters", "counterTop", "tone", "stamp", "hud", "flightDur", "snow", "temp") if k in kw}
        if flight:
            vis["flight"] = flight
        sc(n, m(flight[0] if flight else view, view, (base() if vil else []) + items, tilt=tilt, **vis), legend=leg, scale=scale, **kw)
    return f


EURO = mv("euro", lambda: [], LEG_W, "200 km")
EAST = mv("east", lambda: [], LEG_W, "50 km")
AREA = mv("area", lambda: [], LEG_W, "20 km")
FIELD = mv("field", BASE, LEG_T, "2 km", False, 6)
HILL = mv("hill", BASE, LEG_T, "1 km", False, 6)
SOUTH = mv("south", BASE, LEG_T, "1 km", False, 6)
A = lambda n, img, title, sub=None, vis=None, **kw: sc(n, ai(img, lower={"title": title, **({"sub": sub} if sub else {})}, **(vis or {})), label="재연 일러스트", **kw)
PHO = lambda n, key, text=None, on=None, pos="50% 40%", vis=None, my=0.12, **kw: sc(n, ph(key, pos=pos, marks=[mk(text, 0.8 if my > 0.7 else 0.5, 0.52 if my > 0.7 else my, on)] if text else None, **(vis or {})), label=plabel(key), **kw)
QUESTION = "왜 가장 중요한 언덕을\n적에게 내줬을까"
NI = {"tone": "night"}
MID = []

# ===== 제1막 · 콜드 오프닝 (숨은 군대 → 버린 언덕 → 질문, 2~4초마다 화면 교체) =====
A(1, "fog_hide", "안개 속에 숨은 군대", "언덕 아래 골짜기", hook={"hud": [HUD("1만 6천 명", "안개 속에 숨은 병사", "1805년 12월 2일 아침", on="만 육천", color=FR_C)]}, src=[1])
HILL(1, [HLAB(on="언덕"), SOULT(0), badge([16.7300, 49.1500], "숨은 1만 6천 명", FR_C, 0, dy=1)], src=[1])
A(1, "hill_up", "아무것도 모르는 적", "언덕 위의 러시아군", src=[1, 7])
HILL(2, [HLAB(0), ONHILL(0), badge([16.8000, 49.1320], "며칠 전까지 프랑스군의 언덕", FR_C, on="며칠", dy=1)], src=[1, 5])
A(1, "abandon", "황제가 내준 언덕", "며칠 전", src=[1])
FIELD(2, [HLAB(0), ONHILL(0), SOULT(0), blue_a(UPS, on="올라가야", w=1.0), blue_a(UPN, on="올라가야", w=1.0)], src=[2])
A(2, "nap_watch", "십오 분만 더", "황제의 명령", src=[1, 3])
sc(2, black("적이 어리석어서 걸려들었다?", "적의 노장은 언덕을 떠나기 싫어했다"), hook={"neg": {"text": "어리석은 적", "on": "어리석어서", "xOn": "아니"}}, src=[5])
HILL(1, [HLAB(0), ONHILL(0), SOULT(0)], hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "언덕을 버린 황제", "sub": "아우스터리츠 전투 · 1805년", "at": 0, "q": pin("gerard")}, flash=True)
next_act()

# ===== 제2막 · 겁먹은 황제 =====
A(2, "envoy_arrive", "적진을 찾아온 사절", "러시아의 돌고루코프 공작", chapter={"num": "제2막", "title": "겁먹은 황제"}, date="1805. 11월 말", clock="", sfx=SW(0), src=[1, 4])
A(2, "digging", "허둥지둥 땅을 파는 병사들", "프랑스군 진영", src=[4])
A(1, "nap_nervous", "초조해 보이는 황제", "프랑스군 진영", src=[1])
EURO(1, [LOCK("field", 0), badge([11.6, 46.0], "이탈리아", OR_C, on="이탈리아를", dy=1)], src=[4])
sc(2, doc("돌고루코프의 보고", ["프랑스군은", "싸울 형편이 아니다"], "11월 말", "러시아 사절이 돌아가 전한 말의 요지"), src=[5])
PHO(1, "nap", "나폴레옹", "나폴레옹이었습니다", pos="50% 4%", my=0.72, src=[1])
A(1, "nap_smile", "꾸며 낸 모습", "사절이 떠난 뒤", src=[1, 2])
sc(1, punch("황제가 주연을 맡은 연극"), src=[1, 2])
PHO(2, "naphorse", "급한 쪽은 나폴레옹", "급한", pos="50% 18%", my=0.72)
sc(2, globe([2, 50], [12, 48.5], [[1.61, 50.73], [4.5, 49.6], [7.75, 48.58], [9.99, 48.4]], [{"ll": [1.61, 50.73], "text": "영국 앞바다", "side": "left"}, {"ll": [9.99, 48.4], "text": "울름"}], on="동쪽으로", dur=4, counter={"to": 200000, "unit": "명", "label": "라인강을 건넌 병력 (약)"}), date="1805. 9월", src=[1, 2])
PHO(1, "ulm", "울름의 항복", "울름에서", pos="40% 65%", my=0.12, date="1805. 10. 20", src=[2])
EURO(1, [LOCK("ulm", 0), LOCK("wien", on="빈까지"), blue_a([[7.75, 48.58], [9.99, 48.40], [13.0, 48.35], [16.2, 48.21]], 0, 1.4)], date="1805. 11. 13", src=[2])
EAST(2, [LOCK("wien", 0), LOCK("olm", 0), badge([18.05, 49.18], "항복하지 않은 적", AL_C, on="항복하지", dy=1)])
EAST(1, [LOCK("wien", 0), red_a([[15.7, 48.42], [16.1, 48.75], [16.6, 49.18], [17.15, 49.53]], on="뒤로", w=1.4), LOCK("olm", 0)], date="1805. 11월 하순", src=[1, 4])
PHO(2, "kutuzov", "미하일 쿠투조프", "미하일", pos="50% 24%", my=0.75, src=[1])
A(2, "russian_retreat", "더 깊이 끌고 들어간다", "물러나는 러시아군", src=[1])
EURO(2, [LOCK("paris", 0), LOCK("brno", 0, "프랑스군"), dash_b([[2.6, 48.87], [7.75, 48.6], [12.0, 48.45], [16.4, 49.1]], 0)], counters=[cnt(1000, "km", "고향에서 떨어진 거리 · 이상", on="천 킬로미터", fmt="comma")], counterTop=640, src=[8])
EAST(2, [LOCK("brno", 0, "나폴레옹"), mark([15.59, 49.396], FR_C, on="베르나도트의"), badge([14.75, 49.20], "베르나도트", FR_C, on="베르나도트의", dy=1), mark("wien", FR_C, text="다부", on="다부의"), LOCK("olm", 0, "연합군")], src=[1])
EURO(1, [LOCK("field", 0), badge([13.2, 51.8], "프로이센", "#444", on="프로이센까지", dy=1), arr([[13.6, 51.3], [14.4, 50.6], [15.8, 49.8]], "#666", on="적으로", w=1.1)], src=[1])
A(1, "tired_french", "비어 가는 주머니", "지친 프랑스군")
sc(2, black("기다리면 진다"))
EAST(2, [LOCK("brno", 0, "나폴레옹"), LOCK("olm", 0, "쿠투조프"), red_a([[17.3, 49.62], [17.9, 49.55], [18.5, 49.3]], on="물러날", w=1.1)])
sc(2, punch("약해 보이는 것", "단 하나의 방법"))
EAST(1, [LOCK("brno", 0, "나폴레옹"), LOCK("olm", 0, "연합군"), ring("olm", 26, None, AL_C, on="안달이")], date="1805. 11월 말")
PHO(2, "alex", "알렉산드르 1세", "알렉산드르였습니다", pos="50% 26%", my=0.75, src=[1])
A(3, "tsar_young", "물러날 수 없는 젊은 차르", "올뮈츠의 러시아 진영", src=[1, 2])
PHO(1, "francis", "오스트리아 황제", "오스트리아", pos="50% 16%", my=0.75, src=[1])
sc(1, cmp("나폴레옹이 모을 수 있는 병력", "약 7만 명", "두 황제의 연합군", "약 8만 5천 명", "blue", "red"), src=[1, 6])
EAST(2, [LOCK("brno", 0, "나폴레옹"), LOCK("olm", 0, "차르"), blue_a([[16.70, 49.25], [16.95, 49.40], [17.17, 49.53]], on="사람을", w=0.9), badge([16.15, 49.62], "휴전합시다", FR_C, on="휴전을", dy=1)], src=[1, 5])
A(1, "envoy_arrive", "차르 대신 나온 사람", "돌고루코프 공작", src=[1, 4])
sc(1, black("연극은 통했다"))
FIELD(2, [HLAB(on="언덕이었습니다"), ring([16.7745, 49.1395], 2.0, None, "#ffd400", on="비싼")])
next_act()

# ===== 제3막 · 버려진 언덕 =====
AREA(1, [LOCK("brno", 0), LOCK("slavkov", on="동쪽으로")], flight=["east", "area"], chapter={"num": "제3막", "title": "버려진 언덕"}, pauseBefore=0.5, date="1805. 11월", clock="", sfx=SW(0))
FIELD(2, [HLAB(on="프라첸"), LOCK("slavkov", 0)], src=[1])
A(2, "field_now", "완만하고 넓은 언덕", "프라첸 고지의 풍경", src=[8])
A(1, "nap_ride", "싸움터를 고르는 황제", "프라첸 고지", date="1805. 11. 21 무렵", src=[2, 8])
FIELD(3, [HLAB(0)], clip=CLIP("나폴레옹이 부하들에게", "이 땅을 잘 살펴 두시오\n머지않아 [[여기가 싸움터]]가 될 거요.", on="이 땅을"), src=[2, 8])
HILL(3, [HLAB(0), PHX([[16.7840, 49.1520], [16.7680, 49.1290]], FR_C, -1, (5, 6, 6, 5), 0 and None, 0, px=8), badge([16.8010, 49.1300], "먼저 차지한 쪽이 유리", "#111", on="먼저", dy=1)], src=[2])
PHO(1, "soult", "술트 원수", "술트", pos="50% 6%", my=0.75, date="1805. 11월 말", src=[1])
sc(1, punch("언덕에서 내려오라"), date="1805. 11월 말", src=[1])
HILL(1, [HLAB(0), blue_a([[16.7800, 49.1480], [16.7640, 49.1500], [16.7480, 49.1520]], on="쫓기는", w=1.3), blue_a([[16.7660, 49.1300], [16.7540, 49.1340], [16.7420, 49.1380]], on="쫓기는", w=1.3)], src=[1])
A(2, "confused_soldiers", "멀쩡한 언덕을 왜 버린단 말인가", "내려가는 프랑스군")
FIELD(3, [HLAB(0), blue_a([[16.7300, 49.1160], [16.7200, 49.1130], [16.7080, 49.1110]], on="오른쪽을", w=1.2)], clip=CLIP("나폴레옹의 설명", "언덕을 지키면 평범한 싸움뿐이다\n차라리 [[땅을 내주고]]\n내 오른쪽을 뒤로 물리겠다", on="언덕을"), src=[9])
FIELD(3, [HLAB(0), LANN(on="프랑스군은"), RESV(on="프랑스군은"), SOULT(on="프랑스군은"), *THIN(on="프랑스군은"), badge([16.7000, 49.1400], "골트바흐 개울", "#2f5d8a", on="골트바흐라는", dy=1)], src=[1])
FIELD(2, [HLAB(0), LANN(0), RESV(0), SOULT(0), LOCK("santon", on="산톤이라는")], counters=[cnt(18, "문", "산톤 언덕에 올린 대포", on="대포")], src=[1])
SOUTH(3, [*THIN(0), LOCK("tel", on="텔니츠와"), LOCK("sok", on="소콜니츠라는"), ring([16.7150, 49.1080], 1.3, None, "#ffd400", on="구멍이었죠")], src=[1])
AREA(2, [LOCK("brno", 0), LOCK("field", 0), dash_b([[16.72, 49.10], [16.63, 48.98], [16.52, 48.78], [16.45, 48.62]], on="빈으로"), badge([16.36, 48.88], "빈으로 가는 길", FR_C, on="빈으로", dy=1), red_a([[16.80, 49.13], [16.74, 49.06], [16.67, 48.99]], on="끊으면", w=1.2)], src=[2, 11])
A(1, "allied_staff", "독 안에 든 쥐", "연합군 참모들")
sc(1, black("가장 맛있는 미끼", "텅 빈 오른쪽"))
FIELD(3, [HLAB(0), ONHILL(0), *THIN(0), red_a(DOWN1, on="언덕에서", w=1.3), red_a(DOWN2, on="언덕에서", w=1.3)], src=[9])
SOUTH(3, [*THIN(0), LOCK("tel", 0), LOCK("sok", 0), red_a([[16.7560, 49.1150], [16.7330, 49.1080], [16.7000, 49.1060], [16.6950, 49.1220]], on="무너지면", w=1.6)])
PHO(2, "davout", "다부 원수", "다부에게", pos="50% 4%", my=0.75, date="1805. 11. 29", src=[1, 6])
EAST(2, [LOCK("wien", 0), LOCK("field", 0), blue_a(DAVR, on="이틀", w=1.4)], counters=[cnt(110, "km", "이틀 동안 걸은 거리", on="백십")], src=[1, 6])
A(1, "forced_march", "총과 짐을 메고 이틀", "다부의 병사들", vis=NI, src=[1])
A(1, "fallen_road", "길가에 남은 병사들", "강행군의 대가", vis=NI)
AREA(2, [LOCK("field", 0), blue_a([[16.52, 48.80], [16.58, 48.92], [16.65, 49.03]], 0, 1.3), badge([16.40, 48.98], "다부가 온다", FR_C, 0, dy=1), badge([17.10, 49.08], "모르는 적", AL_C, on="알지", dy=1)])
FIELD(2, [HLAB(0), red_a([[16.8600, 49.1370], [16.8300, 49.1360], [16.7900, 49.1370]], on="올라옵니다", w=1.5), ONHILL(on="올라옵니다")], date="1805. 12. 1", src=[2])
A(1, "allies_climb", "거저 주운 언덕", "프라첸 고지에 오른 연합군")
HILL(1, [HLAB(0), ONHILL(0), SOULT(0), badge([16.8020, 49.1360], "언덕 위", AL_C, on="위와", dy=1), badge([16.7300, 49.1360], "언덕 아래", FR_C, on="아래에서는", dy=1)], tone="night", clock="밤")
next_act()

# ===== 제4막 · 잠든 사령관 =====
MID.append(nid())
A(3, "council_map", "한밤의 작전 회의", "오스트리아 참모 바이로터", vis=NI, chapter={"num": "제4막", "title": "잠든 사령관"}, pauseBefore=0.5, date="1805. 12. 2", clock="새벽 1시 무렵", sfx=SW(0), src=[4, 9])
A(3, "kutuzov_sleep", "눈을 감은 총사령관", "랑주롱 장군의 회상", vis=NI, src=[9])
PHO(2, "kutuzov", "이름만 총사령관", "이름만", pos="50% 24%", my=0.75, src=[1])
PHO(1, "alex", "작전을 정한 사람", "차르와", pos="50% 26%", my=0.75, src=[1])
FIELD(2, [HLAB(0), ONHILL(0), *THIN(0), red_a(DOWN1, on="내려가", w=1.6), red_a(DOWN2, on="내려가", w=1.6)], tone="night", clock="", src=[1, 2])
FIELD(2, [HLAB(0), red_a(DOWN1, 0, 1.2), red_a(DOWN2, 0, 1.2), SOULT(0), RESV(0), red_a([[16.7200, 49.1040], [16.7050, 49.1150], [16.7060, 49.1400], [16.7180, 49.1640]], on="북쪽으로", w=1.6)], tone="night", src=[1, 2])
HILL(2, [HLAB(0), SOULT(0), badge([16.7300, 49.1360], "가만히 있을 것이다?", "#111", on="가만히", dy=1)], tone="night", src=[7])
FIELD(3, [HLAB(0), red_a(DOWN1, 0, 0.9), blue_a(UPS, on="언덕을", w=1.3), blue_a(UPN, on="언덕을", w=1.3), badge([16.8050, 49.1290], "만약 먼저 친다면?", FR_C, on="공격하면", dy=1)], tone="night", src=[9])
A(2, "copying_orders", "밤새 베껴 쓴 명령서", "러시아 말로 옮긴 작전", vis=NI, src=[17])
HILL(1, [HLAB(0), ONHILL(0), SOULT(0), badge([16.7300, 49.1360], "프랑스군 진영", FR_C, on="프랑스군", dy=1)], tone="night", date="1805. 12. 1", clock="밤")
A(2, "nap_walk", "병사들 사이를 걷는 황제", "프랑스군 진영", vis=NI, src=[4, 6])
A(2, "torch_one", "짚단에 붙인 불", "황제를 알아본 병사", vis=NI, src=[4, 6])
A(2, "torch_many", "들판을 뒤덮은 횃불", "전투 전날 밤", vis=NI, src=[4, 6])
PHO(1, "bacler", "황제 만세", "만세", pos="50% 60%", my=0.12, src=[6])
PHO(2, "david", "꼭 1년 전의 대관식", "황제의", pos="55% 45%", my=0.12, src=[13, 15])
sc(2, doc("그날 밤의 한마디", ["내 생애", "가장 아름다운 저녁이다"], "12월 1일", "나폴레옹이 곁의 부하에게 했다고 전해지는 말"), src=[13])
A(3, "allies_see_fire", "도망치려는 거야", "언덕 위에서 본 불빛", vis=NI, src=[6])
FIELD(2, [HLAB(0), ONHILL(0), SOULT(0), *[clash([x, y], at=0, size=0.7) for x, y in ([16.7480, 49.1700], [16.7360, 49.1540], [16.7300, 49.1430])]], tone="night")
PHO(1, "naphorse", "모든 것을 내다본 천재?", "내다본", pos="50% 18%", my=0.72)
sc(2, punch("사실은 달랐습니다", "계획은 계속 바뀌었다", "red"), src=[3])
FIELD(1, [HLAB(0), LANN(0), blue_a([[16.7650, 49.1830], [16.7950, 49.1800], [16.8250, 49.1690]], on="북쪽에서", w=1.7), badge([16.8330, 49.1890], "처음 계획", FR_C, 0, dy=1)], date="1805. 11월 말", clock="", src=[3])
AREA(1, [LOCK("wien", 0), LOCK("field", 0), blue_a([[16.45, 48.62], [16.70, 48.85], [16.92, 49.06]], on="뒷문을", w=1.4)], src=[3])
SOUTH(2, [LOCK("tel", 0), LOCK("sok", 0), red_a([[16.7750, 49.1130], [16.7600, 49.1030], [16.7400, 49.1010]], on="남쪽으로", w=1.5)], date="1805. 12. 1", src=[3])
SOUTH(2, [LOCK("tel", 0), LOCK("sok", 0), clash([16.7190, 49.1030], on="총소리가", size=1.1), badge([16.7520, 49.1190], "더 남쪽을 노린다", AL_C, on="남쪽을", dy=1)], tone="night", date="1805. 12. 2", clock="한밤중", src=[3, 4])
A(1, "nap_night_map", "다시 고친 명령", "나폴레옹의 막사", vis=NI, src=[3])
sc(2, black("완성된 덫이 아니었다", "밤새 다시 짜 맞춘 덫"), src=[3])
A(2, "dawn_fog", "짙은 안개가 내린 새벽", "골트바흐 골짜기", clock="새벽")
next_act()

# ===== 제5막 · 십오 분 =====
MID.append(nid())
SOUTH(2, [LOCK("tel", on="텔니츠"), *THIN(0), red_a([[16.7560, 49.1120], [16.7400, 49.1060], [16.7230, 49.1030]], on="밀려든", w=1.6), clash([16.7175, 49.1030], on="총소리가", size=1.2)], chapter={"num": "제5막", "title": "15분"}, pauseBefore=0.5, date="1805. 12. 2", clock="아침 7시 무렵", sfx=SW(0), src=[2])
SOUTH(2, [LOCK("tel", 0), *THIN(0), *ALS(on="수만"), badge([16.6850, 49.1060], "프랑스군 1개 연대", FR_C, on="한 개", dy=1)], src=[1])
SOUTH(1, [LOCK("sok", 0), *THIN(0), *ALS(0), clash([16.7215, 49.1155], on="소콜니츠까지", size=1.2)], clock="아침 8시 무렵", src=[1, 2])
A(3, "village_fight", "집 한 채를 둔 싸움", "소콜니츠", src=[1])
FIELD(1, [HLAB(0), *THIN(0), *ALS(0), ring([16.7150, 49.1080], 1.4, None, "#ffd400", on="찢어질")])
A(2, "davout_fog", "안개 속의 낯선 대열", "이틀을 걸어온 병사들", src=[1, 6])
SOUTH(2, [LOCK("tel", 0), LOCK("sok", 0), *ALS(0), blue_a([[16.6880, 49.1090], [16.7000, 49.1070], [16.7110, 49.1050]], on="마을로", w=1.4), DAV(on="뛰어들었죠")], src=[1, 3])
A(1, "street_after", "다부가 남긴 기록", "텔니츠의 거리", src=[4])
SOUTH(2, [LOCK("sok", 0), LOCK("tel", 0), DAV(0), *ALS(0), clash([16.7190, 49.1140], at=0.2, size=1.1)], sfx=FAR(0.1), src=[1, 2])
SOUTH(2, [LOCK("sok", 0), DAV(0), *ALS(0), red_a([[16.7560, 49.1200], [16.7420, 49.1130], [16.7300, 49.1080]], on="조금만", w=1.4)])
FIELD(2, [HLAB(0), AL4(0), *THIN(0), red_a(DOWN1, 0, 1.6), red_a(DOWN2, 0, 1.6), *ALS(0)], counters=[cnt(40000, "명", "남쪽으로 쏠린 연합군 (약)", on="사만", fmt="comma")], clock="9시 직전", src=[2])
A(3, "kutuzov_stand", "움직이지 않는 노장", "언덕 위의 마지막 부대", src=[5])
A(3, "tsar_ride", "왜 출발하지 않소?", "젊은 차르와 늙은 사령관", src=[5])
PHO(2, "kutuzov", "열병식장이 아니기 때문에", "열병식장이", pos="50% 24%", my=0.75, src=[5])
A(3, "tsar_ride", "하지만 명령하신다면", "뜻을 굽히지 않은 차르", src=[5])
HILL(1, [HLAB(0), AL4(0), red_a([[16.7770, 49.1450], [16.7640, 49.1400], [16.7520, 49.1330]], on="마지막", w=1.6)], src=[2, 5])
PHO(1, "nap", "지켜보는 황제", "지켜보고", pos="50% 4%", my=0.75, src=[1])
A(2, "fog_sea", "하얀 바다 같은 골짜기", "프라첸 고지 아래", src=[13])
HILL(1, [HLAB(0), SOULT(0), badge([16.7290, 49.1480], "숨은 1만 6천 명", FR_C, on="만 육천", dy=1)], src=[1])
A(4, "nap_watch", "15분만 더", "나폴레옹과 술트 원수", clock="8시 45분 무렵", vis={"counters": [cnt(15, "분", "황제가 더 기다린 시간", on="십오")]}, src=[1, 3])
HILL(2, [HLAB(0), SOULT(0), AL4(0), red_a([[16.7740, 49.1380], [16.7620, 49.1310], [16.7500, 49.1240]], on="언덕이", w=1.2), badge([16.8010, 49.1370], "아직 덜 비었다", AL_C, on="덜", dy=1)], src=[1])
sc(1, doc("그때 했다고 전해지는 말", ["적이 실수를 할 때는", "방해하지 말라"], "기다림", "나폴레옹이 참모들에게 했다고 전해지는 말"), src=[4])
FIELD(3, [HLAB(0), SOULT(0), DAV(0), *ALS(0), red_a([[16.7450, 49.1220], [16.7560, 49.1300], [16.7680, 49.1360]], on="다시", w=1.3), badge([16.6560, 49.1130], "다부가 버티는 시간", FR_C, on="다부가", dy=1)])
A(2, "sun_fog", "아우스터리츠의 태양", "안개를 뚫은 아침 해", clock="9시 무렵", src=[1, 4])
sc(1, punch("날카로운 한 방"), src=[1])
HILL(1, [HLAB(0), SOULT(0, run=70, runOn="비탈을"), blue_a(UPS, on="비탈을", w=1.7), blue_a(UPN, on="비탈을", w=1.7)], sfx=FAR(0.2), src=[1])
A(2, "officer_look", "저 군대는 어디서 나온 거지?", "언덕 위의 연합군", src=[5])
next_act()

# ===== 제6막 · 언덕 위의 두 시간 =====
MID.append(nid())
A(1, "climb", "안개에서 솟아오른 총검", "프라첸 고지의 비탈", chapter={"num": "제6막", "title": "언덕 위의 2시간"}, pauseBefore=0.5, clock="9시 무렵", sfx=SW(0), src=[1, 7])
HILL(2, [HLAB(0), AL4(0), blue_a(UPS, 0, 1.4), blue_a(UPN, 0, 1.4), badge([16.8020, 49.1370], "공격받는 쪽은 쿠투조프", AL_C, on="공격받는", dy=1)], src=[7])
HILL(3, [HLAB(0), AL4(0), red_a([[16.7540, 49.1330], [16.7620, 49.1360], [16.7720, 49.1410]], on="멈춰라", w=1.3), blue_a(UPS, 0, 1.0), blue_a(UPN, 0, 1.0)], src=[3, 7])
HILL(2, [LOCK("peakS", on="남쪽"), LOCK("peakN", on="북쪽"), blue_a(UPS, on="생틸레르의", w=1.6), blue_a(UPN, on="방담의", w=1.6)], src=[3])
FIELD(2, [PHX([[16.7760, 49.1500], [16.7630, 49.1310]], FR_C, -1, (5, 6, 6, 5), None, 0, px=8), badge([16.7990, 49.1350], "되찾은 언덕", FR_C, on="되찾는", dy=1)], src=[1, 3])
HILL(2, [PHX([[16.7690, 49.1350], [16.7620, 49.1260]], FR_C, -1, (5, 6, 5), None, 0, px=8), red_a([[16.8000, 49.1340], [16.7880, 49.1320], [16.7760, 49.1300]], on="세 방향에서", w=1.4), red_a([[16.7450, 49.1215], [16.7510, 49.1235], [16.7580, 49.1255]], on="세 방향에서", w=1.4), red_a([[16.7900, 49.1500], [16.7820, 49.1440], [16.7740, 49.1390]], on="세 방향에서", w=1.4)], sfx=FAR(0.2), src=[15])
A(2, "bayonet_charge", "물러나는 대신 앞으로", "생틸레르의 병사들", src=[15])
A(1, "cannon_up", "언덕으로 올라온 대포", "술트가 보낸 포병", src=[2, 15])
HILL(1, [PHX([[16.7760, 49.1500], [16.7630, 49.1310]], FR_C, -1, (5, 6, 6, 5), None, 0, px=8), clash([16.7820, 49.1410], at=0.1, size=1.3), clash([16.7740, 49.1310], at=0.1, size=1.1)], counters=[cnt(2, "시간", "언덕 위의 싸움", on="두 시간쯤")], src=[7])
A(2, "wounded_general", "다친 쿠투조프", "프라첸 고지", src=[1])
FIELD(1, [PHX([[16.7790, 49.1520], [16.7650, 49.1290]], FR_C, -1, (6, 7, 7, 6), None, 0, px=8), HLAB(0)], clock="오전 11시 무렵", src=[4])
FIELD(1, [PHX([[16.7790, 49.1520], [16.7650, 49.1290]], FR_C, -1, (6, 7, 7, 6), None, 0, px=8), ALN(0), *ALS(0), badge([16.8250, 49.1420], "끊어진 가운데", "#111", on="끊어진", dy=1)], src=[3])
FIELD(2, [PHX([[16.7790, 49.1520], [16.7650, 49.1290]], FR_C, -1, (6, 7, 7, 6), None, 0, px=8), LANN(0), ALN(0), clash([16.7880, 49.1830], at=0.2, size=1.1), badge([16.8330, 49.1900], "바그라티온", AL_C, on="바그라티온을", dy=1), badge([16.7300, 49.1900], "란 · 뮈라", FR_C, on="란", dy=1)], src=[2])
FIELD(2, [PHX([[16.7790, 49.1520], [16.7650, 49.1290]], FR_C, -1, (6, 7, 7, 6), None, 0, px=8), GRD(on="근위대였죠"), badge([16.8330, 49.1540], "러시아 근위대", AL_C, on="근위대였죠", dy=1)], src=[2])
A(2, "guard_charge", "러시아 근위 기병의 돌격", "프라첸 고지", clock="오후 1시 무렵", src=[2])
PHO(3, "eagle", "빼앗긴 독수리", "독수리", pos="50% 30%", my=0.12, src=[2, 5])
A(1, "fleeing_salute", "황제 만세를 외치며 달아난 병사들", "전해지는 이야기")
PHO(2, "gerard2", "나폴레옹과 랍 장군", "랍", pos="55% 40%", my=0.12, src=[4, 5])
PHO(1, "cuir", "근위대와 근위대", "근위대가", pos="60% 60%", my=0.16, src=[4])
PHO(3, "mamluk", "랍 장군의 돌격", "달려가자", pos="50% 40%", my=0.12, src=[4])
sc(1, cmp("포로가 된 지휘관", "레프닌 공작", "붙잡힌 러시아 근위 기병", "200명쯤", "red", "red"), src=[2, 4])
sc(2, doc("나폴레옹의 한마디", ["내일 페테르부르크에서는", "많은 귀부인이 울게 되겠군"], "전해지는 말", "근위대의 싸움을 본 뒤 했다고 전해지는 말"), src=[2])
FIELD(2, [PHX([[16.7790, 49.1520], [16.7650, 49.1290]], FR_C, -1, (6, 7, 7, 6), None, 0, px=8), *ALS(0), DAV(0), blue_a([[16.7650, 49.1330], [16.7520, 49.1240], [16.7400, 49.1150]], on="남쪽으로", w=1.7)], clock="오후 2시 무렵", src=[2, 6])
SOUTH(2, [LOCK("tel", 0), LOCK("sok", 0), *ALS(0), badge([16.7540, 49.1010], "아직 남은 대군", AL_C, on="대군이", dy=1)], src=[2])
SOUTH(2, [*ALS(0), DAV(0), blue_a([[16.7640, 49.1240], [16.7500, 49.1190], [16.7370, 49.1150]], on="술트가", w=1.6), blue_a([[16.7650, 49.1160], [16.7540, 49.1100], [16.7420, 49.1060]], on="술트가", w=1.6), ring([16.7270, 49.1090], 1.4, None, "#ffd400", on="갇힌")], sfx=PING(0.6), src=[2, 6])
SOUTH(1, [LOCK("sok", 0), DAV(0), mark([16.7290, 49.1150], AL_C, text="사령관까지 포로", on="붙잡혔습니다")], src=[7])
SOUTH(2, [DAV(0), red_a([[16.7290, 49.1080], [16.7350, 49.1020], [16.7380, 49.0950]], on="달아났죠", w=1.4), badge([16.7420, 49.0905], "얼어붙은 연못", "#2f5d8a", on="연못이", dy=1)], clock="오후 3시 무렵", src=[1, 7])
A(1, "dam_crowd", "좁은 둑길로 몰린 군대", "연못 사이의 길", src=[7])
A(1, "ice_step", "얼음 위로 내디딘 발", "얼어붙은 연못", src=[1, 7])
A(2, "cannon_ice", "얼음을 향한 대포", "언덕 위의 프랑스 포병", sfx=FAR(0), src=[1, 2])
sc(2, doc("유럽에서 가장 유명한 전설", ["러시아군 2만 명이", "얼음 속으로 사라졌다"], "사실일까?", "나폴레옹의 전투 보고서에 담긴 이야기의 요지"), src=[3, 11])
SOUTH(1, [badge([16.7420, 49.0905], "사라진 2만 명?", "#111", 0, dy=1), ring([16.7400, 49.0920], 1.6, None, "#ffd400", 0.1)])
next_act()

# ===== 제7막 · 이만 명의 진실 =====
A(2, "bulletin_crowd", "온 유럽이 읽은 발표문", "승리를 알린 전투 보고서", chapter={"num": "제7막", "title": "2만 명의 진실"}, pauseBefore=0.5, date="1805. 12월", clock="", sfx=SW(0), src=[3, 11])
A(2, "drained_pond", "물을 뺀 연못", "연못 바닥의 대포", src=[3, 4])
sc(2, cmp("보고서의 숫자", "2만 명", "연못에서 나온 시신", "2~3명", "red", "blue"), src=[3, 4])
SOUTH(2, [badge([16.7420, 49.0905], "주장이 엇갈리는 숫자", "#111", on="엇갈립니다", dy=1)], src=[2, 5])
sc(1, punch("연극은 끝나지 않았다"))
PHO(1, "gerard", "진짜 결과", "진짜", pos="50% 40%", my=0.12, date="1805. 12. 2")
FIELD(2, [HLAB(0)], counters=[cnt(27000, "명", "연합군이 잃은 병력 (안팎)", on="이만 칠천", fmt="comma")], src=[2, 3, 6])
PHO(2, "lejeune", "돌아오지 못한 1,300명", "천삼백", pos="50% 60%", my=0.12, vis={"counters": [cnt(9000, "명", "프랑스군의 피해 (안팎)", on="구천", fmt="comma")]}, src=[1, 2])
FIELD(1, [HLAB(0)], clock="오후 4시 반 무렵", src=[2])
PHO(2, "gros", "두 황제의 만남", "프란츠가", pos="50% 45%", my=0.12, date="1805. 12. 4", clock="", src=[1, 10])
EURO(1, [LOCK("wien", 0, "오스트리아"), dict(zone([[7.2, 47.4], [10.4, 47.7], [12.9, 47.3], [13.6, 45.6], [12.2, 44.9], [10.8, 45.6], [10.0, 46.6]], None, 0, "땅을", AL_C), op=0.5), badge([7.4, 46.2], "내준 땅", AL_C, on="땅을", dy=1)], date="1805. 12. 26", src=[1, 5])
sc(1, black("신성 로마 제국", "1806년 문을 닫다"), date="1806", src=[1])
HILL(2, [HLAB(0), ONHILL(0), SOULT(0)], hook={"question": {"text": QUESTION, "at": 1}}, date="1805. 12. 2")
EAST(2, [LOCK("brno", 0, "나폴레옹"), LOCK("olm", 0, "연합군"), red_a([[17.20, 49.54], [17.02, 49.38], [16.82, 49.20]], on="불러내야", w=1.5), badge([16.10, 48.88], "첫째 · 불러내기", FR_C, on="첫째는", dy=1)])
FIELD(3, [HLAB(0), ONHILL(0), red_a(DOWN1, on="내려가는", w=1.5), red_a(DOWN2, on="내려가는", w=1.5), blue_a(UPS, on="옆구리가", w=1.4), badge([16.8180, 49.1290], "둘째 · 움직이게 하기", FR_C, on="둘째는", dy=1)])
sc(2, punch("땅이 아니라 사람을 읽었다"))
PHO(1, "alex", "이기고 싶은 마음", "젊은", pos="50% 26%", my=0.75)
sc(2, doc("차르가 보고 싶어 한 장면", ["겁먹은 황제", "비어 있는 언덕", "약한 오른쪽"], "연극", "나폴레옹이 보여 준 세 가지"))
A(1, "nap_smile", "보고 싶은 것을 보여 주다", "나폴레옹")
A(2, "kutuzov_stand", "덫을 의심한 사람", "쿠투조프", src=[1, 5])
sc(2, globe([10, 49], [32, 54], [[2.35, 48.86], [13.4, 52.5], [21.0, 52.2], [30.2, 55.2], [37.62, 55.75]], [{"ll": [2.35, 48.86], "text": "파리", "side": "left"}, {"ll": [37.62, 55.75], "text": "모스크바"}], on="러시아로", dur=4), date="1812", clock="", src=[16])
PHO(2, "kutuzov", "다시 만난 쿠투조프", "쿠투조프였습니다", pos="50% 24%", my=0.75, src=[16])
sc(2, black("이번에 내준 것은", "모스크바"), src=[16])
A(1, "empty_moscow", "텅 빈 도시로 들어간 황제", "모스크바", src=[16])
PHO(2, "retreat", "굶주림과 겨울", "굶주림과", pos="50% 45%", my=0.12, src=[16])
sc(1, cmp("1805년 · 내주고", "이긴 황제", "1812년 · 받고", "무너진 황제", "blue", "red"), src=[16])
A(2, "veteran_home", "여기 용감한 사람이 있다", "고향으로 돌아간 병사", date="1805. 12. 3", src=[12])
sc(2, doc("병사들에게 한 약속", ["아우스터리츠에 있었다고 말하면", "사람들이 대답할 것이다", "여기 용감한 사람이 있다"], "12월 3일", "나폴레옹의 포고문 요지"), src=[12])
FIELD(1, [HLAB(0)], tone="night")
PHO(2, "mohyla", "평화의 무덤", "평화의", pos="50% 60%", my=0.12, date="오늘날", src=[14])
sc(2, cmp("나폴레옹의", "연극", "젊은 차르의", "조급함", "blue", "red"), date="")
A(2, "field_now", "프라첸 고지의 들판", "오늘날의 풍경")
sc(2, {"type": "endcard", "title": "이름 없이 그 들판에 남은 사람들을 기억하며", "q": pin("lejeune")}, tail=1.0)
assert CUR["i"] == len(ACTS[CUR["act"]]) and CUR["act"] == len(ACTS) - 1, CUR

# 무기 화면은 이번 편에 쓰지 않음

# ===== 그림 프롬프트 (긍정 묘사만 · 막대 문구 금지 — EP17·EP22·EP23 교훈) =====
ERA = "Cinematic photorealistic historical reenactment, year 1805, Napoleonic Wars, early winter, natural film color, 35mm documentary still, "
FRE = "French infantry soldiers in dark blue coats with white lapels, white trousers and black two-cornered hats, carrying long flintlock muskets"
RUS = "Russian infantry soldiers in dark green coats with red collars, white trousers and tall black hats, carrying long flintlock muskets"
NAP = "a short stocky thirty-six year old commander with short dark hair, in a plain grey overcoat over a dark green uniform and a simple black two-cornered hat worn sideways"
TSA = "a tall slim twenty-seven year old emperor with fair hair, in a dark green military coat with gold epaulettes and a black hat with white feathers"
KUT = "a heavy sixty year old general with white hair and a round tired face, in a dark green coat with gold epaulettes"
END = ", authentic early 19th century clothing, calm restrained scene, clean simple background, clean image without any writing or symbols."
AI = {
    "fog_hide": ERA + "hundreds of " + FRE + " crouching silently in dense white morning fog at the bottom of a shallow valley, only the nearest men visible, bayonets fading into the mist" + END,
    "hill_up": ERA + "view from a foggy valley up to a broad gentle bare hill in pale morning light, long lines of tiny soldiers standing on top of the hill against the sky" + END,
    "abandon": ERA + "seen from the front, a crowd of " + FRE + " hurrying down a wide grassy hillside toward the camera in loose disorder, the empty hilltop high behind them, grey sky" + END,
    "nap_watch": ERA + NAP + " standing on a low rise above a sea of fog, holding a small gold pocket watch, one hand raised to hold back an officer in a blue coat beside him, dawn light" + END,
    "envoy_arrive": ERA + "a proud young Russian officer in a white and green uniform and white gloves riding a black horse into a French military camp, French soldiers watching, late afternoon" + END,
    "digging": ERA + FRE.replace(", carrying long flintlock muskets", "") + " hurriedly digging a long trench with shovels in a muddy field, wagons being loaded behind them" + END,
    "nap_nervous": ERA + NAP + " standing outdoors with a worried face, biting his lip, hands behind his back, facing a proud young officer seen from behind" + END,
    "nap_smile": ERA + "close portrait of " + NAP + " with a faint knowing smile, looking to the side, campfire smoke behind, evening light" + END,
    "russian_retreat": ERA + "a long column of " + RUS + " marching away along a muddy road through bare fields, a wooden bridge burning behind them, grey sky" + END,
    "tired_french": ERA + "tired " + FRE + " sitting around a small campfire with an empty iron pot, worn shoes, cold dusk" + END,
    "tsar_young": ERA + TSA + " standing confidently in a bright palace room while excited young officers point at a large blank map on a table" + END,
    "field_now": "Cinematic photo, a wide gentle rolling green hill in Moravia at dawn with thin mist in the valley, a single tree, no people, clean image without any writing or symbols.",
    "nap_ride": ERA + NAP + " on a white horse riding slowly across a broad bare hilltop with several officers behind him, studying the land, cold clear light" + END,
    "confused_soldiers": ERA + "close view of two young French soldiers in dark blue coats with white lapels and black two-cornered hats standing on a hillside, one shrugging with open empty hands, the other looking back up at the hilltop with a puzzled face" + END,
    "allied_staff": ERA + "confident Austrian officers in white coats and Russian officers in dark green coats leaning over a large blank map on a table, one pressing his finger on it and smiling, daylight" + END,
    "forced_march": ERA + "night, a long column of exhausted " + FRE + " with heavy packs marching fast along a frozen country road, breath in the cold air, a few lanterns" + END,
    "fallen_road": ERA + "moonlit winter night, two exhausted French soldiers in dark blue coats sitting on the snow under a bare tree beside a narrow dirt country track, a column of marching soldiers passing as dark shapes behind them" + END,
    "allies_climb": ERA + "a huge mass of " + RUS + " walking up onto a broad bare hilltop in late afternoon golden light, officers on horses smiling" + END,
    "council_map": ERA + "night, candlelit room of a country manor, an Austrian officer in a white coat and white powdered hair standing and reading aloud from a long paper beside a large blank map on a table, bareheaded old generals in dark green coats with high collars and gold epaulettes sitting around with bored faces" + END,
    "kutuzov_sleep": ERA + "night, candlelit room, " + KUT + " asleep in a wooden armchair with his chin on his chest and hands folded, other generals sitting behind him" + END,
    "copying_orders": ERA + "night, several tired clerks and officers copying papers with feather quills at a long table by candlelight, piles of paper" + END,
    "nap_walk": ERA + "night, " + NAP + " walking quietly between small campfires where " + FRE + " are resting, seen from behind" + END,
    "torch_one": ERA + "night, a smiling French soldier in a dark blue coat holding a burning bundle of straw high above his head as a torch, his face lit by warm fire" + END,
    "torch_many": ERA + "night, thousands of small burning straw torches held by soldiers across a dark wide field, seen from a hillside, glowing smoke" + END,
    "allies_see_fire": ERA + "night, three Russian officers in dark green coats standing on a dark hilltop looking down at countless distant orange fires in the valley, one pointing" + END,
    "nap_night_map": ERA + "night, " + NAP + " without his hat leaning over a blank map in a small wooden hut, one candle, writing with a feather quill" + END,
    "dawn_fog": ERA + "a shallow valley with a small stream and bare trees completely filled with thick white fog before sunrise, no people" + END,
    "village_fight": ERA + FRE + " firing muskets from behind a stone garden wall and the windows of a small Moravian farmhouse, thick white smoke and fog" + END,
    "davout_fog": ERA + "a determined column of tired muddy " + FRE + " emerging from thick white fog on a country road, walking toward the camera" + END,
    "street_after": ERA + "a quiet empty foggy village lane between small white farmhouses with thatched roofs, a broken wooden fence and drifting smoke, early morning, no people" + END,
    "kutuzov_stand": ERA + "wide shot with space above his head, a heavy clean shaven sixty year old general with short white hair in a dark green coat with gold epaulettes sitting still on a brown horse on a foggy hilltop, frowning, a long waiting column of " + RUS + " behind him" + END,
    "tsar_ride": ERA + TSA + " on a chestnut horse speaking impatiently to a heavy clean shaven sixty year old general with short white hair in a dark green coat with gold epaulettes who sits on a brown horse, soldiers waiting behind them, foggy hilltop morning, wide shot with space above their heads" + END,
    "fog_sea": ERA + "a wide valley filled with white fog like a sea, a broad hilltop rising above it like an island in the morning light, no people" + END,
    "sun_fog": ERA + "a brilliant golden sun rising through dissolving fog above a broad hill, silhouettes of a few officers on horses in the foreground" + END,
    "officer_look": ERA + "a shocked Russian officer in a dark green coat on a hilltop looking down to his left at a mass of soldiers coming out of the fog below" + END,
    "climb": ERA + "a dense line of " + FRE + " with fixed bayonets climbing a grassy slope out of thick white fog into bright sunlight, seen from above" + END,
    "bayonet_charge": ERA + "a line of " + FRE + " advancing with lowered bayonets across a smoky hilltop, determined faces, white smoke hiding the other side" + END,
    "cannon_up": ERA + "horses and French gunners in dark blue coats straining to pull a bronze cannon with large wooden wheels up a grassy slope" + END,
    "wounded_general": ERA + KUT + " standing on a smoky hillside pressing a clean white handkerchief to his cheek, a worried young officer holding his arm" + END,
    "guard_charge": ERA + "a massive charge of Russian heavy cavalry in white coats and tall black leather helmets with swords raised, galloping over a hilltop, dust and smoke" + END,
    "fleeing_salute": ERA + "French soldiers in dark blue coats running past " + NAP + " on a white horse, raising their hats to him as they run, smoke behind" + END,
    "dam_crowd": ERA + "a long crowd of Russian soldiers in dark green coats with horses and small wooden two-wheeled carts squeezed together on a narrow earth dike between two frozen white ponds, bare willow trees, winter afternoon, seen from a low hill" + END,
    "ice_step": ERA + "close low view of soldiers boots stepping carefully onto the pale ice of a frozen pond with thin cracks" + END,
    "cannon_ice": ERA + "view from behind two French gunners in dark blue coats and black two-cornered hats standing beside a short bronze cannon with wooden wheels on a snowy hilltop, a wide frozen pond far below, white cannon smoke" + END,
    "bulletin_crowd": ERA + "an old Paris square, men in tall hats and long tailcoats and women in long empire dresses, bonnets and shawls gathered around a town crier who holds up a large blank sheet of paper, horse carriage behind" + END,
    "drained_pond": ERA + "a drained muddy pond bottom with several old bronze cannons half buried in the mud, workers with ropes and wooden planks, grey winter light" + END,
    "empty_moscow": ERA + NAP + " on a white horse riding with a few officers through an empty wide street of old wooden houses and distant golden church domes, silent, autumn light" + END,
    "veteran_home": ERA + "a tired French soldier in a worn dark blue coat with a bag on his shoulder walking into his small home village, an old couple and children coming out to greet him, soft light" + END,
    # 썸네일 배경: 밝고 선명 · 무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical illustration, year 1805, bright clear daylight, blue sky with white clouds, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a commander in a grey overcoat and a black two-cornered hat on a white horse in the lower center seen from the side, pointing toward a big round green hill covered with a huge army in the background. Clean image, no writing.",
    "thumb_bg2": "Epic historical illustration, year 1805, bright morning sunlight, blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a huge line of French soldiers in bright blue coats with white trousers and black hats with shining bayonets climbing out of low white mist up a bright green hillside in the lower half of the picture. Clean image, no writing.",
    "thumb_bg3": "Epic historical illustration, year 1805, bright winter daylight, blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a bright pale blue frozen lake with large cracks across the ice in the lower half, a crowd of soldiers in green coats with horses and cannons hurrying along the shore. Clean image, no writing.",
}

# 얼굴이 위쪽에 있는 그림은 위를 살려 자른다 (미리보기에서 머리 잘림 확인)
for _s in S:
    if _s["visual"].get("img") in ("nap_watch", "nap_nervous", "nap_smile", "kutuzov_sleep", "nap_walk", "torch_one", "nap_night_map", "kutuzov_stand", "tsar_ride", "wounded_general", "tsar_young", "envoy_arrive", "council_map", "nap_ride", "confused_soldiers", "veteran_home", "allied_staff", "fleeing_salute", "empty_moscow"):
        _s["visual"].setdefault("pos", "50% 0%")
    if _s["visual"].get("img") in ("hill_up", "fallen_road", "officer_look"):  # 인물이 아래쪽에 있는 그림
        _s["visual"]["pos"] = "50% 100%"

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
board = {"title": "언덕을 버린 황제: 아우스터리츠 전투", "subtitle": "안개 속의 1만 6천 명과 15분 · 1805년",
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
