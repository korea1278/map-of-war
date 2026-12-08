# EP12 (한국어 《격전의 세계사》) 스털링 다리 전투 (1297) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식(look archive · sub_style dark · map_tone day · date/clock/legend/scale · clip · 지도 60%↑ · 글자 카드 25%↓)
#       + DocuKit(research.md · src · globe · punch · counters · ring) + 승현 eleven_v3 · tempo 1.0 · max_pause 0.65 + 롱폼·후킹·말투 표준
# 막 번호: Act 1 = 콜드 오프닝(0~60초), Act 2~7 = 본편 → 장면 "act" 1~7 = act1.mp3~act7.mp3
# 전장: 스털링 포스강 나무다리(지금의 돌다리 부근) — 강줄기는 public/geo/stirling_zoom.webp의 강둑(점선 둑)을 픽셀로 읽어 좌표로 바꿈(2026-12-08). 둑길·무른 땅·여울·양군 위치는 모식(개략)
# 색: 잉글랜드군 빨강 · 스코틀랜드 반란군 파랑
# 재연 그림은 실사풍 시네마틱 재연 — 얼굴이 알아보이지 않게, 글자 없음, 피 표현 없음, 오늘날 국기 없음

# 자막 표기(숫자) ← 낭독 문장(단어) — 긴 것부터 (사용자 지시: 자막 숫자는 숫자로)
SUBS_EP = [
    ("천이백구십칠년 구월 십일일", "1297년 9월 11일"), ("천이백구십칠년 구월 구일", "1297년 9월 9일"), ("천이백구십칠년 오월", "1297년 5월"),
    ("천이백구십칠년", "1297년"), ("천이백팔십육년", "1286년"), ("천이백구십년", "1290년"), ("천이백구십이년", "1292년"),
    ("천이백구십오년", "1295년"), ("천이백구십육년 삼월", "1296년 3월"), ("천이백구십육년", "1296년"), ("천삼백오년", "1305년"),
    ("구월 십일일", "9월 11일"), ("팔월 이십사일", "8월 24일"), ("구월 초", "9월 초"), ("십일월", "11월"), ("시월", "10월"), ("칠월", "7월"),
    ("삼 킬로미터", "3km"), ("팔백 미터", "800m"), ("육십칠 미터", "67m"), ("천팔백여 명", "1,800여 명"),
    ("구천 명", "9천 명"), ("오천에서 육천", "5천에서 6천"), ("오천 명", "5천 명"), ("이천 명", "2천 명"), ("육십 명", "60명"),
    ("기병 오백", "기병 500"), ("기병 두 기", "기병 2기"), ("세 살배기", "3살배기"), ("열 명", "10명"), ("여섯 명", "6명"),
    ("두 명씩", "2명씩"), ("수도사 두 명", "수도사 2명"), ("백칠십 년", "170년"), ("오백 년", "500년"), ("오 년 뒤", "5년 뒤"), ("일 년 뒤", "1년 뒤"),
    ("두 배", "2배"),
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





# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-08)
PH = {
    "monument": ("File:Wfm wallace monument.jpg", "애비 크레이그 위의 월리스 기념탑 · 1869년 완공 · 2005년 촬영", ("월리스 기념탑", "오늘날")),
    "oldbridge": ("File:Stirling Bridge.jpg", "스털링 옛 돌다리 · 1500년 무렵 · 1297년의 나무다리는 이 부근", ("스털링 옛 다리", "오늘날")),
    "bridge1880": ("File:Stirling Bridge (3610730803).jpg", "스털링 옛 돌다리 · 1865~1885년 무렵 사진 · 코넬대 도서관", ("스털링 다리", "19세기 사진")),
    "castle": ("File:Stirlingcastle.jpg", "스털링 성 · 바위산 위의 성", ("스털링 성", "오늘날")),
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
    # --- 브리튼 · 스코틀랜드 ---
    "stirling": [-3.937, 56.119, "스털링"], "berwick": [-2.004, 55.771, "버윅"], "dunbar": [-2.517, 56.0, "던바"],
    "chester": [-2.891, 53.19, "체스터"], "durham": [-1.575, 54.776, "더럼"], "lanark": [-3.778, 55.673, "래너크"],
    "scone": [-3.404, 56.42, "스콘"], "irvine": [-4.67, 55.612, "어바인"], "dundee": [-2.97, 56.462, "던디"],
    "inverness": [-4.224, 57.478, "인버네스"], "urquhart": [-4.442, 57.324, "어커트 성"], "elgin": [-3.317, 57.649, "엘긴"],
    "aberdeen": [-2.094, 57.149, "애버딘"], "avoch": [-4.176, 57.567, "아보크"], "falkirk": [-3.783, 55.999, "폴커크"],
    "pows": [-3.86, 56.105, "짐 행렬"], "highlands": [-4.6, 57.0, "고지대"], "lowlands": [-3.4, 55.75, "저지대"],
    "scot_c": [-4.0, 56.9, "스코틀랜드"], "eng_c": [-1.6, 53.4, "잉글랜드"], "wales_c": [-3.7, 52.4, "웨일스"],
    "edinburgh": [-3.188, 55.953, "에든버러"], "orkney": [-3.0, 59.0, "오크니"], "forth_m": [-3.3, 56.03, "포스강"],
    # --- 스털링 근접 (모식 · 1297년 나무다리는 지금의 돌다리 부근 · 강줄기 개략) ---
    "bridge": [-3.936, 56.129, "스털링 다리"], "castle": [-3.9463, 56.1243, "스털링 성"], "craig": [-3.915, 56.1387, "애비 크레이그"],
    "camb": [-3.9256, 56.1222, "캠버스케네스 수도원"], "ford": [-3.9695, 56.136, "여울"], "eng_camp": [-3.9558, 56.1272, "잉글랜드 진영"],
    "sco_pos": [-3.9262, 56.1368, "반란군"], "north_end": [-3.9336, 56.1298, "다리 북쪽 끝"], "meadow": [-3.9336, 56.1317, "무른 땅"],
    "causeway": [-3.9313, 56.1329, "둑길"],
}
V = {
    "britain": {"center": [-2.8, 54.5], "span": 16.0}, "scot": {"center": [-3.6, 56.6], "span": 8.5},
    "stir": {"center": [-3.6, 56.2], "span": 1.8}, "field": {"center": [-3.9352, 56.132], "span": 0.06},
    "ford": {"center": [-3.948, 56.1348], "span": 0.085}, "bridge": {"center": [-3.9334, 56.132], "span": 0.032},
}
LAND = {"home": ["826"], "foreign": ["372", "250"]}

ENG_C = "#c9242c"
SCO_C = "#1f5fbf"
RIVER_C = "#5aa0d8"

# --- 포스강 (모식 · 개략 강줄기 — 캠버스케네스는 강 북·동쪽 굽이 안) ---
RIVER = [[-3.9832, 56.1424], [-3.9764, 56.1418], [-3.9742, 56.1396], [-3.9729, 56.1363], [-3.9695, 56.136], [-3.9674, 56.1387], [-3.9652, 56.1413], [-3.9609, 56.1426], [-3.9558, 56.1424], [-3.9515, 56.1401], [-3.9523, 56.1377], [-3.9571, 56.1356], [-3.9588, 56.1339], [-3.9571, 56.1322], [-3.9523, 56.1327], [-3.9455, 56.1327], [-3.9395, 56.132], [-3.9365, 56.1303], [-3.9356, 56.1277], [-3.9334, 56.1267], [-3.9292, 56.1267], [-3.927, 56.1286], [-3.9262, 56.131], [-3.927, 56.1332], [-3.9249, 56.1344], [-3.9206, 56.1345], [-3.9184, 56.1334], [-3.9197, 56.1317], [-3.9236, 56.1301], [-3.9244, 56.1272], [-3.9244, 56.1243], [-3.9283, 56.1238], [-3.9317, 56.1231], [-3.9313, 56.12], [-3.9283, 56.1191], [-3.9223, 56.1198], [-3.9163, 56.1207], [-3.915, 56.1243], [-3.9133, 56.1272], [-3.9094, 56.1289], [-3.9043, 56.1284], [-3.9021, 56.126], [-3.9056, 56.1234], [-3.9051, 56.1214], [-3.9008, 56.1212], [-3.8965, 56.1253], [-3.8914, 56.1303], [-3.8871, 56.1305], [-3.882, 56.1281], [-3.8785, 56.1234], [-3.8751, 56.1205], [-3.8682, 56.12]]
BRIDGE = [[-3.9381, 56.1284], [-3.934, 56.1296]]
CAUSE = [[-3.934, 56.1296], [-3.9317, 56.1327], [-3.9285, 56.1353], [-3.9262, 56.1365]]
# --- 넓은 지도 경로 (개략) ---
SCOTZ = [[-5.2, 55.3], [-2.1, 55.8], [-1.8, 57.6], [-3.0, 58.7], [-5.0, 58.6], [-6.3, 57.6], [-5.8, 56.0], [-5.2, 55.3]]
ENGZ = [[-2.1, 55.8], [-5.2, 55.3], [-3.2, 54.0], [-3.2, 53.4], [-4.6, 52.8], [-5.2, 51.7], [-2.8, 51.0], [0.5, 51.0], [1.7, 52.7], [-0.3, 54.2], [-1.5, 55.0], [-2.1, 55.8]]
INVADE = [[-1.6, 54.9], [-2.004, 55.771], [-2.517, 56.0]]
MORAY = [[-2.891, 53.19], [-3.5, 55.0], [-4.0, 56.6], [-4.176, 57.567]]
MORAY_N = [[-4.442, 57.324], [-4.224, 57.478], [-3.317, 57.649], [-2.094, 57.149]]
WAL = [[-3.778, 55.673], [-3.6, 56.1], [-3.404, 56.42]]
JOIN = [[-2.97, 56.462], [-3.4, 56.3], [-3.85, 56.15]]
JOIN2 = [[-2.094, 57.149], [-2.7, 56.8], [-2.97, 56.462]]
ENG_UP = [[-2.004, 55.771], [-3.0, 55.95], [-3.95, 56.11]]
FLEE = [[-3.95, 56.11], [-3.0, 55.95], [-2.004, 55.771]]
RAID = [[-2.6, 55.6], [-2.0, 55.2], [-1.575, 54.776]]
# --- 근접 전장 (모식) ---
ENG_S = [[-3.954, 56.1284], [-3.9412, 56.1291]]
ENG_N = [[-3.9359, 56.1333], [-3.931, 56.132]]
ENG_N2 = [[-3.9384, 56.134], [-3.9309, 56.1317]]
SCO_P = [[-3.9317, 56.1364], [-3.9206, 56.1368]]
SCO_D = [[-3.9356, 56.1349], [-3.927, 56.1353]]
CROSS = [[-3.948, 56.128], [-3.9381, 56.1284], [-3.934, 56.1296], [-3.9326, 56.1313]]
BLOCK = [[-3.9266, 56.1364], [-3.9296, 56.1339], [-3.9334, 56.1301]]
CH_W = [[-3.9317, 56.136], [-3.9341, 56.1336]]
CH_E = [[-3.9244, 56.136], [-3.9302, 56.1329]]
LUNDIE = [[-3.9558, 56.1272], [-3.9661, 56.131], [-3.9695, 56.1348], [-3.9695, 56.1377], [-3.9699, 56.1434], [-3.9609, 56.1449], [-3.9437, 56.1444], [-3.9317, 56.142], [-3.9274, 56.1377]]
FORD_X = [[-3.9695, 56.1372], [-3.9695, 56.1347]]
THWENG = [[-3.9324, 56.1313], [-3.934, 56.1296], [-3.9381, 56.1284], [-3.9437, 56.1278]]
SWIM = [[[-3.9326, 56.1313], [-3.9298, 56.1272]], [[-3.9373, 56.1327], [-3.9388, 56.1308]]]
RECALL = [[-3.9326, 56.1313], [-3.934, 56.1296], [-3.9381, 56.1284], [-3.9472, 56.1278]]
SOUTH_GO = [[-3.9523, 56.1272], [-3.9523, 56.1224]]
FRIARS = [[-3.9437, 56.1281], [-3.9381, 56.1284], [-3.934, 56.1296], [-3.9285, 56.1353], [-3.9262, 56.1363]]

ENG = lambda path=ENG_S, on=None, at=0, run=0, **kw: dict({"k": "phalanx", "path": path, "depth": [6, 7, 8, 8, 7, 6], "face": -1, "px": 4, "color": "red"},
                                                         **({"on": on} if on else {"at": at}), **({"run": run, "runAt": at + 0.3} if run else {}), **kw)
SCO = lambda path=SCO_P, on=None, at=0, run=0, runOn=None, **kw: dict({"k": "phalanx", "path": path, "depth": [5, 6, 6, 6, 6, 5], "face": 1, "px": 4, "color": "blue"},
                                                                     **({"on": on} if on else {"at": at}), **({"run": run, **({"runOn": runOn} if runOn else {"runAt": at + 0.3})} if run else {}), **kw)
RIV = lambda: dict(line(RIVER, 0, RIVER_C), glow=False)
BRG = lambda at=0, on=None: line(BRIDGE, at, "#e0a040", on)
CSW = lambda at=0, on=None: line(CAUSE, at, "#d8c08a", on)
BASE = lambda: [RIV(), BRG()]
FIELD = lambda items, tilt=16, **kw: m("field", "field", BASE() + items, tilt=tilt, **kw)
FORDV = lambda items, tilt=14, **kw: m("ford", "ford", BASE() + items, tilt=tilt, **kw)
BRV = lambda items, tilt=18, **kw: m("bridge", "bridge", BASE() + items, tilt=tilt, **kw)
STIR = lambda items, tilt=10, **kw: m("stir", "stir", items, tilt=tilt, **kw)
SCOT = lambda items, tilt=8, **kw: m("scot", "scot", items, tilt=tilt, **kw)
BRIT = lambda items, tilt=6, **kw: m("britain", "britain", items, tilt=tilt, **kw)
ZS = lambda at=0, text=None, on=None: dict(zone(SCOTZ, text, at, on, color=SCO_C), op=0.35)
ZE = lambda at=0, text=None, on=None: dict(zone(ENGZ, text, at, on, color=ENG_C), op=0.35)
LEG = [{"icon": "enemy", "text": "잉글랜드군", "color": ENG_C}, {"icon": "ally", "text": "스코틀랜드 반란군", "color": SCO_C}]
LEG_F = LEG + [{"icon": "line", "text": "포스강", "color": RIVER_C}, {"icon": "line", "text": "나무다리", "color": "#e0a040"}]
FS = "1 km"
QUESTION = "강 건너에서 지켜보기만 하던 월리스는\n정확히 언제\n공격 신호를 냈을까"

# ===== 제1막 · 콜드 오프닝 (사건 직격 → 모순 3단 → X 반전 → 중앙 질문 카드 → 타이틀) =====
sc(1, m("britain", "field", BASE() + [ENG(ENG_S), ENG(ENG_N, at=1.5), red_a(CROSS, 1.8), LOCK("bridge", 2.4, "스털링 다리")], flight=["britain", "scot", "stir", "field"], flightDur=5.0, hud=True, tilt=16),
   date="1297. 9. 11", clock="아침", legend=LEG_F, scale=FS,
   hook={"hud": [HUD("1297년 9월 11일", "아침 · 스털링", "스코틀랜드 한가운데", on="스털링입니다")]}, sfx=SW(0) + PING(2.4), src=[1])
sc(1, ai("bridge_column"), label=DRAMA, src=[1])
sc(1, FIELD([ENG(ENG_N), ENG(), SCO(on="언덕"), badge("craig", "내려다보는 반란군", SCO_C, on="내려다보고", dy=-60)]), legend=LEG_F, scale=FS, src=[1])
sc(1, punch("그런데 이상한 점"))
sc(1, cmp("잉글랜드군", "약 9천", "스코틀랜드 반란군", "5천~6천", "red", "blue"), hook={"hud": [HUD("거의 2배", "잉글랜드군이", "반란군보다", color="#FF3B30", on="두 배나")]}, src=[1, 2])
sc(1, ai("dunbar_rout", kb="out"), label=DRAMA, hook={"hud": [HUD("1296년 던바", "지휘관 서리 백작", "스코틀랜드군을 이겨 본 노장", color="#FF3B30", on="노장이었고요")]}, src=[4])
sc(1, FORDV([ENG(), mark("ford", "red", text="여울", on="여울도"), ring("ford", 0.35, "3km 위쪽", "#ffd400", on="여울도")]), legend=LEG_F, scale=FS,
   hook={"hud": [HUD("다른 길", "60명이 나란히 건너는", "여울", color="#FF3B30", on="여울도")]}, src=[1])
sc(2, black("넓은 들판의 정면 대결?", "주인공은 다리 하나였다"), hook={"neg": {"text": "들판의 정면 대결", "on": "정면", "xOn": "다리"}}, src=[1])
sc(1, ai("hill_wait"), label=DRAMA, hook={"hud": [HUD("몇 시간", "반란군은", "기다리기만", color="#FF3B30", on="기다리기만")]})
sc(1, FIELD([ENG(ENG_N2), SCO(), LOCK("north_end", 0, "다리 북쪽 끝")]), legend=LEG_F, scale=FS, hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "반만 건너게 했다", "sub": "스털링 다리 전투 · 1297년", "at": 0, "q": pin("oldbridge")}, flash=True)
next_act()

# ===== 제2막 · 왕이 사라진 나라 =====
sc(2, ai("riderless_horse", lower={"date": "1286년 3월", "title": "알렉산더 3세", "sub": "말에서 떨어진 왕"}), label=DRAMA,
   chapter={"num": "제2막", "title": "왕이 사라진 나라"}, date="1286", sfx=SW(0), src=[4])
sc(1, SCOT([ZS(0.1, "스코틀랜드"), badge("scot_c", "여섯 수호자", SCO_C, on="여섯", dy=60)]), legend=LEG, scale="100 km")
sc(2, globe([5.3, 60.4], [-3.0, 59.0], [[5.32, 60.39], [1.0, 59.8], [-3.0, 59.0]],
            [{"ll": [5.32, 60.39], "text": "노르웨이"}, {"ll": [-3.0, 59.0], "text": "오크니", "on": "잉글랜드"}], on="노르웨이에", dur=3.6), src=[4])
sc(1, SCOT([ZS(), LOCK("orkney", 0.2, "오크니"), dash_b([[3.0, 60.0], [-1.0, 59.4], [-2.9, 59.05]], 0.1)]), date="1290. 9", legend=LEG, scale="100 km", src=[4])
sc(2, SCOT([ZS(), badge("scot_c", "왕관을 노리는 귀족 10명 넘게", "#111", on="열 명", dy=-60), badge("lowlands", "둘로 쪼개질 판", SCO_C, on="쪼개질", dy=60)]), legend=LEG, scale="100 km", src=[4])
sc(2, BRIT([ZS(), ZE(0.1, "잉글랜드"), LOCK("eng_c", on="에드워드")]), legend=LEG, scale="200 km")
sc(2, BRIT([ZS(), ZE(), LOCK("wales_c", on="웨일스를", text="웨일스"), badge("wales_c", "이미 삼킨 땅", ENG_C, on="삼킨", dy=60)]), legend=LEG, scale="200 km")
sc(2, BRIT([ZS(), ZE(), red_a([[-1.6, 53.4], [-2.5, 55.0], [-3.8, 56.3]], on="이웃이었고", w=1.1), badge("scot_c", "사돈 관계", "#111", on="사돈으로", dy=-60)]), legend=LEG, scale="200 km")
sc(1, punch("동네 싸움에 덩치 큰 이웃을 불렀다"))
sc(3, ai("great_cause", lower={"date": "1292년 11월", "title": "버윅의 심판", "sub": "존 베일리얼을 왕으로"}), label=DRAMA, date="1292", src=[4])
sc(1, doc("에드워드의 조건", ["스코틀랜드 왕은 잉글랜드 왕의 신하", "툭하면 런던 법정으로"], "종속", "research.md [4] 요지"), src=[4])
sc(2, globe([-3.5, 56.0], [2.3, 48.9], [[-3.5, 56.0], [-1.0, 52.0], [2.35, 48.86]], [{"ll": [2.35, 48.86], "text": "프랑스 · 1295년 동맹", "on": "프랑스와"}], on="프랑스와", dur=3.4), src=[4])
sc(1, SCOT([ZS(), red_a(INVADE, on="버윅을", w=1.2), LOCK("berwick", on="버윅을"), clash("berwick", on="무참히", size=0.8)]), date="1296. 3", legend=LEG, scale="100 km", src=[4])
sc(1, ai("berwick_burning", lower={"date": "1296년 3월", "title": "버윅", "sub": "스코틀랜드에서 가장 큰 무역 도시"}), label=DRAMA, src=[4])
sc(3, SCOT([ZS(), LOCK("dunbar", on="던바에서"), dash_b([[-2.55, 56.08], [-2.52, 56.02]], on="물러나는"), clash("dunbar", on="무너졌다고", size=0.8)]), date="1296. 4", legend=LEG, scale="100 km", src=[4])
sc(3, SCOT([ZS(), unit("dunbar", "서리 백작 존 드 워렌", "red", 0.1, pulse=True), badge("dunbar", "던바의 승자", ENG_C, on="워렌이었습니다", dy=60)]), legend=LEG, scale="100 km", src=[4, 6])
sc(2, SCOT([ZS(), red_a([[-2.517, 56.0], [-2.0, 55.5], [-1.6, 54.5]], 0.1, 1.0), badge("dunbar", "빈 겉옷 · 끌려간 왕", ENG_C, on="빈 겉옷", dy=-60)]), date="1296. 7", legend=LEG, scale="100 km", src=[4])
sc(1, SCOT([ZS(), LOCK("scone", on="돌까지", text="스콘"), red_a([[-3.404, 56.42], [-2.5, 55.5], [-1.6, 54.4]], on="가져가", w=1.1)]), legend=LEG, scale="100 km")
sc(1, SCOT([ZS(), badge("scot_c", "충성 서약 1,800여 명", ENG_C, on="천팔백여", dy=60)], counters=[cnt(1800, "명", "충성 서약한 귀족", on="천팔백여", fmt="0")]), legend=LEG, scale="100 km", src=[4])
sc(2, black("이제 스코틀랜드는 끝났다", "정복자의 계산"))
sc(2, SCOT([dict(ZS(), color=ENG_C), LOCK("stirling", on="총독으로", text="서리 백작 · 총독"), badge("stirling", "재무관 크레싱엄", ENG_C, on="크레싱엄에게", dy=60)]), legend=LEG, scale="100 km", src=[7])
sc(2, SCOT([dict(ZS(), color=ENG_C), badge("lowlands", "세금", ENG_C, on="세금을", dy=-40), badge("scot_c", "징병", ENG_C, on="병사를", dy=40), badge("stirling", "끓어오르는 불만", "#111", on="끓어오르고", dy=60)]), legend=LEG, scale="100 km")
next_act()

# ===== 제3막 · 두 반란 =====
MID = []
sc(2, SCOT([ZS(), mark("avoch", "blue", text="앤드루 머리", on="머리였죠")]), pauseBefore=0.5, chapter={"num": "제3막", "title": "두 반란"}, date="1297", legend=LEG, scale="100 km", sfx=SW(0), src=[4])
sc(1, BRIT([ZS(), ZE(), LOCK("chester", on="체스터")]), legend=LEG, scale="200 km", src=[4])
sc(2, BRIT([ZS(), ZE(), dash_b(MORAY, on="빠져나와"), LOCK("avoch", on="고향으로", text="아보크")]), legend=LEG, scale="200 km", src=[4])
sc(1, SCOT([ZS(), LOCK("urquhart", on="어커트", text="어커트 성 · 네스 호숫가"), clash("urquhart", on="몰아냈습니다", size=0.7)]), legend=LEG, scale="100 km", src=[1])
sc(1, SCOT([ZS(), blue_a(MORAY_N, on="인버네스와", w=1.1), LOCK("inverness", on="인버네스와"), LOCK("elgin", on="엘긴"), LOCK("aberdeen", on="애버딘까지")]), legend=LEG, scale="100 km", src=[1])
sc(2, SCOT([ZS(), mark("lanark", "blue", text="윌리엄 월리스", on="월리스였습니다")]), legend=LEG, scale="100 km")
sc(1, text("백칠십 년 뒤의 노래", "yellow", "아내의 복수는 떠돌이 시인의 이야기"))
sc(2, SCOT([ZS(), LOCK("lanark", on="래너크에서"), clash("lanark", on="죽였다는", size=0.7)]), date="1297. 5", legend=LEG, scale="100 km", src=[4])
sc(1, SCOT([ZS(), blue_a(WAL, on="스콘까지", w=1.1), LOCK("scone", on="스콘까지")]), legend=LEG, scale="100 km")
sc(1, ai("forest_rebels", lower={"date": "1297년 여름", "title": "숲과 늪의 반란군", "sub": "치고 빠지는 싸움"}), label=DRAMA)
sc(2, SCOT([ZS(), LOCK("irvine", on="어바인에서"), badge("irvine", "싸우지 않고 협상", "#111", on="협상을", dy=60)]), date="1297. 7", legend=LEG, scale="100 km", src=[4])
sc(1, punch("반란은 두 사람의 몫"))
sc(3, globe([-1.0, 52.0], [3.2, 51.2], [[-0.1, 51.5], [1.5, 51.4], [3.22, 51.21]], [{"ll": [3.22, 51.21], "text": "플랑드르", "on": "플랑드르로"}], on="플랑드르로", dur=3.6), date="1297. 8. 24", src=[7])
sc(3, SCOT([ZS(), blue_a(JOIN2, on="던디", w=1.0), LOCK("dundee", on="던디"), blue_a(JOIN, on="스털링으로", w=1.3)]), date="1297. 9", legend=LEG, scale="100 km", src=[1])
sc(1, punch("왜 하필 스털링?"))
sc(3, SCOT([ZS(), LOCK("stirling", on="열쇠라고"), badge("highlands", "고지대", "#111", on="고지대와", dy=0), badge("lowlands", "저지대", "#111", on="저지대를", dy=0)]), legend=LEG, scale="100 km", src=[1])
sc(2, STIR([LOCK("stirling", 0.2, "스털링"), line([[-4.3, 56.15], [-3.95, 56.12], [-3.6, 56.08], [-3.2, 56.03]], on="포스강이", color=RIVER_C), badge("forth_m", "바다 쪽 첫 다리", "#111", on="바다", dy=60)]),
   legend=LEG, scale="20 km", src=[8])
sc(2, ph("castle", pos="50% 45%", marks=[mk("스털링 성", 0.5, 0.12, "스털링 성이")]), label=plabel("castle"))
sc(1, ai("wooden_bridge", lower={"date": "1297년", "title": "스털링 다리", "sub": "기병 2기가 겨우 나란히"}), label=DRAMA, src=[1])
sc(3, FIELD([zone([[-3.9365, 56.1339], [-3.9309, 56.1339], [-3.9304, 56.1296], [-3.9336, 56.1291], [-3.9365, 56.131]], "무른 땅", on="무른", color="#7fa36b"), CSW(on="둑길이"), LOCK("craig", on="애비", text="애비 크레이그")]),
   legend=LEG_F, scale=FS, src=[1])
sc(2, FIELD([CSW(), SCO(on="세웁니다"), line([[-3.934, 56.1296], [-3.9262, 56.1365]], on="팔백", color="#ffd400")], counters=[cnt(800, "m", "다리 → 반란군", on="팔백", fmt="0")]),
   legend=LEG_F, scale=FS, src=[7])
sc(1, FIELD([CSW(), SCO(), ring("craig", 0.25, "다리가 한눈에", "#ffd400", on="하나하나"), red_a(CROSS, 0.4, 0.8)]), legend=LEG_F, scale=FS)
sc(2, SCOT([ZS(), red_a(ENG_UP, on="올라오고", w=1.3)], counters=[cnt(9000, "명", "잉글랜드군 추정", on="구천")]), legend=LEG, scale="100 km", src=[1, 2])
sc(1, cmp("잉글랜드군", "약 9천 · 기사 다수", "반란군", "5천~6천 · 기사 거의 없음", "red", "blue"), src=[1, 2])
sc(2, SCOT([ZS(), red_a(ENG_UP, 0, 1.3), badge("stirling", "한 번 밀어붙이면 끝난다", ENG_C, on="밀어붙이면", dy=60)]), legend=LEG, scale="100 km")
next_act()

# ===== 제4막 · 다리 앞의 사흘 =====
MID.append(nid())
sc(2, FIELD([ENG(on="도착합니다"), SCO(), unit("eng_camp", "잉글랜드 진영", "red", 0.1)]), pauseBefore=0.5,
   chapter={"num": "제4막", "title": "다리 앞의 사흘"}, date="1297. 9. 9", legend=LEG_F, scale=FS, sfx=SW(0), src=[1])
sc(2, FIELD([ENG(), SCO(), badge("castle", "성 아래 강 남쪽", ENG_C, on="남쪽", dy=60), badge("bridge", "이틀 동안 바라보기만", "#111", on="이틀", dy=-50)]), legend=LEG_F, scale=FS, src=[6])
sc(2, FIELD([ENG(), SCO(), unit("eng_camp", "서리 백작", "red", 0), badge("eng_camp", "먼저 말로", ENG_C, on="말로", dy=60)]), legend=LEG_F, scale=FS, src=[1])
sc(2, FIELD([ENG(), SCO(), dash_r(FRIARS, on="사람을"), badge("eng_camp", "제임스 스튜어트 · 레녹스 백작", ENG_C, on="레녹스", dy=60)]), legend=LEG_F, scale=FS, src=[1])
sc(3, doc("두 귀족", ["제임스 스튜어트 · 여름엔 반란 쪽", "어바인에서 물러남", "속내는 아무도 모른다"], "의문", "research.md [1][4] 요지"), src=[1, 4])
sc(2, ai("two_friars", lower={"date": "1297년 9월", "title": "도미니코회 수도사 두 명", "sub": "항복을 권하러"}), label=DRAMA, src=[1, 3])
sc(4, FIELD([SCO(), LOCK("sco_pos", 0, "월리스")]), legend=LEG_F, scale=FS,
   clip=CLIP("기즈버러의 월터 연대기 · 영어 번역 인용에서 재구성", "평화가 아니라\n[[싸워서 왕국을 해방하러]] 왔다", on="평화를"), src=[1])
sc(1, punch("대화는 끝났다"))
sc(3, ai("lundie", lower={"date": "1297년 9월", "title": "리처드 런디", "sub": "이 땅을 아는 스코틀랜드 기사"}), label=DRAMA, src=[1])
sc(2, BRV([ENG(ENG_N, at=0.2), badge("bridge", "한 번에 2명씩", ENG_C, on="두 명씩", dy=-60), badge("north_end", "언덕에서 센다", SCO_C, on="셀", dy=60)]), legend=LEG_F, scale="200 m")
sc(4, FORDV([ENG(), SCO(), LOCK("ford", on="여울이", text="여울"), line(FORD_X, on="육십", color="#ffd400")], counters=[cnt(60, "기", "나란히 건너는 기사", on="육십", fmt="0")]),
   legend=LEG_F, scale=FS, src=[1])
sc(2, FORDV([ENG(), SCO(), red_a(LUNDIE, on="등 뒤를", w=1.2), red_a(CROSS, on="본대가", w=1.0), badge("sco_pos", "앞뒤로 갇힌다", "#111", on="갇히는", dy=-60)],
            counters=[cnt(500, "기", "런디의 우회 기병", on="오백", fmt="0")]), legend=LEG_F, scale=FS, src=[2])
sc(2, FORDV([ENG(), SCO(), red_a(LUNDIE, 0, 1.2), red_a(CROSS, 0, 1.0), ring("sco_pos", 0.4, "강을 등진 반란군", "#ffd400", on="등진")]), legend=LEG_F, scale=FS)
sc(1, ai("cressingham", lower={"date": "1297년", "title": "휴 크레싱엄", "sub": "잉글랜드의 스코틀랜드 재무관"}), label=DRAMA, src=[1, 7])
sc(2, doc("크레싱엄의 말", ["왜 쓸데없이 전쟁을 끄는가", "왕의 재물을 낭비하는가"], "재촉", "기즈버러의 월터 · 영어 번역 요지"), src=[2, 3])
sc(2, text("머릿속엔 늘 장부", "yellow", "하루 더 먹이는 것도 다 돈"))
sc(2, FIELD([ENG(), SCO(), badge("sco_pos", "창 든 농사꾼들?", "#111", on="농사꾼들이다", dy=-60)]), legend=LEG_F, scale=FS)
sc(2, SCOT([ZS(), LOCK("dunbar", on="던바에서"), badge("dunbar", "손쉽게 이겨 본 기억", ENG_C, on="손쉽게", dy=60)]), legend=LEG, scale="100 km", src=[4])
sc(2, FORDV([ENG(), SCO(), dict(mark("ford", "red", text="여울 · 버림", on="버리고"), color="red"), red_a(CROSS, on="다리로", w=1.3)]), legend=LEG_F, scale=FS, src=[1, 3])
sc(1, punch("이 결정이 모든 것을 바꾼다"))
next_act()

# ===== 제5막 · 반만 건너게 =====
MID.append(nid())
sc(1, BRV([ENG(), red_a(CROSS, on="건너기", w=1.1)]), pauseBefore=0.5, chapter={"num": "제5막", "title": "반만 건너게"}, date="1297. 9. 11", clock="새벽",
   legend=LEG_F, scale="200 m", sfx=SW(0), src=[3])
sc(2, BRV([ENG(), dash_r(RECALL, on="돌아오죠"), badge("eng_camp", "총사령관은 아직 잠", ENG_C, on="자고", dy=60)]), legend=LEG_F, scale="200 m", src=[3])
sc(2, ai("sleeping_tent", lower={"date": "9월 11일 새벽", "title": "늦잠", "sub": "예순을 넘긴 총사령관"}), label=DRAMA, src=[3])
sc(3, ai("knighting", lower={"date": "9월 11일 아침", "title": "강가의 기사 서임", "sub": "싸움 전의 의식"}), label=DRAMA, src=[3])
sc(1, FIELD([ENG(), SCO(), badge("eng_camp", "흘러가는 아침", "#111", on="흘러가", dy=60)]), clock="아침", legend=LEG_F, scale=FS)
sc(2, BRV([ENG(), red_a(CROSS, on="건너기", w=1.2), badge("bridge", "선봉 · 크레싱엄 · 트웽", ENG_C, on="트웽이", dy=-60)]), legend=LEG_F, scale="200 m", src=[2])
sc(2, ai("crossing", lower={"date": "9월 11일 오전", "title": "두 줄의 행렬", "sub": "바닷물이 드나드는 깊은 강"}), label=DRAMA, src=[1])
sc(2, BRV([ENG(), ENG(ENG_N, at=0.1), red_a(CROSS, 0, 1.2), badge("bridge", "꽉 막힌 다리", ENG_C, on="꽉", dy=-60)]), legend=LEG_F, scale="200 m", src=[1])
sc(2, FIELD([ENG(), ENG(ENG_N), SCO(on="언덕", at=0), ring("sco_pos", 0.6, "꼼짝 않는 반란군", "#ffd400", on="꼼짝도")]), legend=LEG_F, scale=FS)
sc(2, FIELD([ENG(), ENG(ENG_N), SCO()], counters=[cnt(2, "시간", "기다림", on="두 시간이", fmt="0")]), clock="한낮이 가까워질 무렵", legend=LEG_F, scale=FS)
sc(4, BRV([ENG(ENG_N), red_a(CROSS, 0, 1.0), badge("bridge", "저쪽은 왜 안 내려오지?", ENG_C, on="저쪽은", dy=-60), badge("north_end", "겁을 먹었나?", "#111", on="겁을", dy=60)]), legend=LEG_F, scale="200 m")
sc(1, FIELD([ENG(), ENG(ENG_N), SCO(), badge("sco_pos", "숫자를 세는 중", SCO_C, on="세고", dy=-60)]), legend=LEG_F, scale=FS, src=[1])
sc(1, BRV([ENG(ENG_N, at=0), dash_r(RECALL, on="물러나"), badge("north_end", "너무 일찍 · 몇백 명만", "#111", on="일찍", dy=60)]), legend=LEG_F, scale="200 m")
sc(1, FIELD([ENG(ENG_N2), ENG([[-3.9399, 56.1352], [-3.9304, 56.1328]]), SCO(), badge("meadow", "너무 늦게 · 대군", "#111", on="늦게", dy=60)]), legend=LEG_F, scale=FS)
sc(1, punch("이길 수 있을 만큼만"))
sc(2, FIELD([ENG(ENG_N), SCO(), badge("craig", "아직이다", SCO_C, on="아직이다", dy=-60)]), legend=LEG_F, scale=FS)
sc(1, ai("fisherman_net", lower={"title": "그물을 던지기 전", "sub": "물고기가 충분히 들어올 때까지"}), label="비유 일러스트")
sc(3, FIELD([ENG(ENG_N), SCO()]), legend=LEG_F, scale=FS,
   clip=CLIP("헤밍버러의 월터 연대기 · 영어 번역 인용에서 재구성", "이길 수 있다고 믿는 만큼\n[[적이 건너오자]] 내려왔다", on="이길"), src=[1])
sc(3, FIELD([ENG(ENG_N2), ENG(), SCO(), red_a(CROSS, 0, 1.0)], counters=[cnt(2000, "명", "건너온 잉글랜드군 · 추정", on="이천")]), legend=LEG_F, scale=FS, src=[1, 2, 3])
sc(2, BRV([ENG(ENG_N2), zone([[-3.9365, 56.1339], [-3.9309, 56.1339], [-3.9304, 56.1296], [-3.9336, 56.1291], [-3.9365, 56.131]], "진흙", 0, color="#7fa36b"), badge("meadow", "말발굽이 빠지는 땅", ENG_C, on="진흙에", dy=60)]),
   legend=LEG_F, scale="200 m")
sc(3, FIELD([ENG(ENG_N2), ENG(), SCO(), badge("meadow", "겁먹고 숨어 있을 뿐?", ENG_C, on="저놈들은", dy=60)]), clock="한낮", legend=LEG_F, scale=FS)
sc(1, FIELD([ENG(ENG_N2), ENG(), SCO(), LOCK("craig", 0.3, "뿔나팔")]), legend=LEG_F, scale=FS, sfx=PING(0.3), src=[3])
next_act()

# ===== 제6막 · 다리 끝을 막다 =====
MID.append(nid())
sc(2, ai("spear_charge", lower={"date": "9월 11일", "title": "언덕을 내려오는 창병", "sub": "움직이는 고슴도치"}), label=DRAMA, pauseBefore=0.5,
   chapter={"num": "제6막", "title": "다리 끝을 막다"}, sfx=SW(0) + FAR(0.6), src=[1, 3])
sc(2, FIELD([ENG(ENG_N2), ENG(), SCO(SCO_D, at=0), CSW(), blue_a(BLOCK, on="둑길을", w=1.4), LOCK("north_end", on="다리였습니다", text="목표 · 다리 북쪽 끝")]), legend=LEG_F, scale=FS, src=[1, 3])
sc(2, BRV([ENG(ENG_N2), blue_a(BLOCK, 0, 1.4), ring("north_end", 0.08, "막힌 다리 끝", "#ffd400", on="틀어막는"), badge("meadow", "독 안에 갇히다", ENG_C, on="갇힙니다", dy=60)]),
   legend=LEG_F, scale="200 m", sfx=PING(0.8), src=[1, 3])
sc(1, FIELD([ENG(ENG_N2), SCO(SCO_D), blue_a(CH_W, 0.2, 1.2), blue_a(CH_E, 0.2, 1.2), clash("meadow", on="돌격하려", size=0.9)]), legend=LEG_F, scale=FS, src=[1])
sc(1, black("달릴 수 없는 기사", "무거운 쇳덩이"))
sc(2, BRV([ENG(ENG_N2), red_a(CROSS, 0, 1.0), badge("bridge", "나오지도 돌아가지도", ENG_C, on="되돌아가지도", dy=-60)]), legend=LEG_F, scale="200 m", src=[1, 3])
sc(2, FIELD([ENG(ENG_N2), SCO(SCO_D), unit("north_end", "다리 끝 · 반란군", "blue", 0)]), legend=LEG_F, scale=FS,
   clip=CLIP("기즈버러의 월터 연대기 · 영어 번역 요지에서 재구성", "창병이 다리 끝을 차지하니\n[[건너지도 돌아가지도]] 못했다", on="창병"), src=[3])
sc(1, punch("다리는 길이 아니라 병목"))
sc(2, BRV([ENG(ENG_N2), ENG(), red_a(CROSS, 0, 1.3), ring("bridge", 0.06, "병의 목", "#ffd400", on="병을"), badge("bridge", "뒤에서 밀어도 못 나간다", ENG_C, on="밀어도", dy=-60)]), legend=LEG_F, scale="200 m")
sc(3, FIELD([ENG(), ENG(ENG_N2), SCO(SCO_D), LOCK("eng_camp", on="서리", text="서리 백작"), badge("eng_camp", "절반 넘는 군대 · 도울 길 없음", ENG_C, on="절반이", dy=60)]), legend=LEG_F, scale=FS, src=[1])
sc(2, FIELD([ENG(ENG_N), SCO(SCO_D), dash_r(SWIM[0], on="뛰어듭니다"), dash_r(SWIM[1], on="헤엄쳐")]), legend=LEG_F, scale=FS, src=[1])
sc(1, FIELD([ENG(ENG_N), SCO(SCO_D), badge("meadow", "왕의 깃발 · 서리 백작의 깃발", ENG_C, on="깃발을", dy=60)]), legend=LEG_F, scale=FS, src=[3])
sc(2, FIELD([SCO(SCO_D), mark("meadow", "red", text="크레싱엄 전사", on="크레싱엄도")]), legend=LEG_F, scale=FS, src=[1, 3])
sc(2, doc("크레싱엄의 최후 · 잉글랜드 연대기", ["말에서 떨어져 일어서지 못했다", "가죽을 벗겨 나눠 가졌다는 기록"], "미확인", "기즈버러 · 래너코스트 요지"), src=[1, 3])
sc(2, ai("thweng", lower={"date": "9월 11일", "title": "마머듀크 트웽", "sub": "다리를 거슬러 살아 나온 기사"}), label=DRAMA, src=[1, 3])
sc(1, BRV([SCO(SCO_D), red_a(THWENG, on="휘두르며", w=1.2)]), legend=LEG_F, scale="200 m", src=[1, 3])
sc(2, m("bridge", "bridge", [RIV(), dash_r(BRIDGE, 0), ENG(), clash("bridge", on="끊어라", size=1.0), badge("bridge", "다리를 끊어라", ENG_C, on="끊어라", dy=-60)], tilt=18), legend=LEG_F, scale="200 m", src=[1, 3])
sc(1, ai("bridge_fire", lower={"date": "9월 11일", "title": "끊긴 다리", "sub": "서리 백작의 명령"}), label=DRAMA, src=[1, 3])
sc(2, SCOT([ZS(), LOCK("stirling", on="스털링 성을", text="스털링 성 · 트웽"), red_a(FLEE, on="버윅까지", w=1.3), LOCK("berwick", on="버윅까지")]), legend=LEG, scale="100 km", src=[1, 3])
sc(1, SCOT([ZS(), red_a(FLEE, 0, 1.3), LOCK("berwick", 0, "버윅"), badge("berwick", "말이 먹지도 못한 도망", ENG_C, on="먹지도", dy=60)]), legend=LEG, scale="100 km", src=[3])
sc(3, STIR([LOCK("stirling", 0, "스털링"), mark("pows", "blue", text="스튜어트 · 레녹스", on="스튜어트와"), blue_a([[-3.95, 56.2], [-3.88, 56.12], [-3.86, 56.105]], on="덮칩니다", w=1.2)]),
   legend=LEG, scale="20 km", src=[1])
sc(2, FIELD([SCO(SCO_D)], counters=[cnt(5000, "명", "잉글랜드 사망 · 연대기 주장", on="오천")]), legend=LEG_F, scale=FS, src=[1, 3])
sc(1, STIR([LOCK("stirling", 0, "스털링"), blue_a([[-3.9, 56.11], [-3.7, 56.0], [-3.4, 55.93]], on="한참이나", w=1.2)]), legend=LEG, scale="20 km")
sc(3, ai("moray_wounded", lower={"date": "1297년 9월 11일", "title": "앤드루 머리", "sub": "깊은 상처"}), label=DRAMA, src=[1, 5])
next_act()

# ===== 제7막 · 답 =====
sc(2, SCOT([ZS(), LOCK("dundee", on="던디"), LOCK("stirling", on="스털링 성도", text="스털링 성")]), pauseBefore=0.5,
   chapter={"num": "제7막", "title": "답"}, date="1297 가을", legend=LEG, scale="100 km", sfx=SW(0), src=[3])
sc(1, ph("castle", pos="50% 45%", kb="out", marks=[mk("트웽 · 포로", 0.5, 0.12, "포로가")]), label=plabel("castle"), src=[3])
sc(3, ai("guardian", lower={"date": "1297년 가을", "title": "왕국의 수호자", "sub": "시골 지주의 아들"}), label=DRAMA, src=[1, 5])
sc(1, BRIT([ZS(), ZE(), blue_a(RAID, on="더럼까지", w=1.2), LOCK("durham", on="더럼까지")]), legend=LEG, scale="200 km", src=[1])
sc(3, doc("두 사람의 이름으로 보낸 편지", ["1297년 10월", "스코틀랜드 항구가 다시 열렸다", "마음 놓고 장사하러 오라"], "편지", "research.md [5] 요지"), src=[5])
sc(2, punch("승리를 함께 설계한 사람", "앤드루 머리 · 1297년 11월 무렵"), src=[1, 5])
sc(2, m("britain", "field", BASE() + [ENG(ENG_N2), SCO(), LOCK("north_end", 0.2, "다리 북쪽 끝")], flight=["britain", "stir", "field"], flightDur=3.0, tilt=16), legend=LEG_F, scale=FS)
sc(2, FIELD([ENG(ENG_N2), ENG(), SCO(), ring("north_end", 0.1, "이길 수 있을 만큼", "#ffd400", on="이길")]), legend=LEG_F, scale=FS)
sc(3, checklist("그 순간을 만든 잉글랜드의 결정", [{"text": "여울 우회안을 끊다", "on": "첫째"}, {"text": "늦잠과 의식으로 보낸 아침", "on": "둘째"}, {"text": "둑길 끝을 반란군만 알았다", "on": "셋째"}]))
sc(1, punch("적의 절반만 골라서 이겼다"))
sc(2, BRV([ENG(ENG_N, at=0), ENG(), SCO(SCO_D), badge("north_end", "너무 일찍 · 너무 늦게", "#111", on="처음", dy=60)]), legend=LEG_F, scale="200 m")
sc(2, BRV([ENG(ENG_N2), ENG(), SCO(SCO_D), badge("bridge", "다리는 저울", "#111", on="저울과", dy=-60), badge("north_end", "올라온 무게가 다 보였다", SCO_C, on="보였으니까요", dy=60)]), legend=LEG_F, scale="200 m")
sc(3, black("다리 기둥에 미리 톱질?", "당시 연대기에는 없는 이야기"), src=[2])
sc(3, SCOT([ZS(), LOCK("falkirk", on="폴커크에서"), red_a([[-2.0, 55.77], [-3.0, 55.95], [-3.78, 56.0]], on="에드워드", w=1.2)]), date="1298. 7", legend=LEG, scale="100 km", src=[4])
sc(1, ai("falkirk", lower={"date": "1298년 7월 22일", "title": "폴커크", "sub": "강도 다리도 없는 들판"}), label=DRAMA, src=[4])
sc(1, ph("monument", pos="50% 40%", marks=[mk("1305년 · 런던", 0.5, 0.12, "처형됩니다")]), label=plabel("monument"), date="1305", src=[4])
sc(2, ph("monument", pos="50% 40%", kb="out", marks=[mk("월리스 기념탑 · 높이 67m", 0.5, 0.12, "육십칠")]), label=plabel("monument"), src=[8])
sc(1, ph("bridge1880", pos="50% 50%", marks=[mk("1500년 무렵의 돌다리", 0.5, 0.12, "돌다리가")]), label=plabel("bridge1880"), src=[8])
sc(2, text("땅과 때를 알면", "yellow", "창을 든 보병이 기사를 꺾었다"))
sc(1, globe([-3.9, 56.1], [3.26, 50.83], [[-3.94, 56.12], [0.0, 53.5], [3.26, 50.83]],
            [{"ll": [-3.94, 56.12], "text": "스털링 다리 · 1297"}, {"ll": [3.26, 50.83], "text": "쿠르트레 · 1302", "on": "바다"}], on="바다", dur=3.6))
sc(1, ai("next_courtrai", lower={"date": "다음 이야기", "title": "1302년 플랑드르", "sub": "도랑 앞의 기사단"}), label=DRAMA)
sc(1, {"type": "endcard", "title": "스털링 다리에 쓰러진 모든 이들을 기억하며", "q": pin("oldbridge")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))


# ===== 재연 그림 — 실사풍 시네마틱 재연 (지도사 표준 4-5항 · Cloudflare FLUX 무료 엔진) =====
RE = "Cinematic photorealistic historical reenactment, 1297 AD Scotland, River Forth at Stirling, green marshy meadows, rocky crag and castle rock, overcast northern light, natural film color, 35mm documentary still, "
ENGS = "late 13th century English knights in mail hauberks and surcoats with great helms and kite and heater shields on heavy warhorses, English foot soldiers with spears, plain red pennants"
SCOS = "late 13th century Scottish spearmen in padded jackets and steel caps holding very long spears, plain blue banners"
END = ", people seen from behind or at a distance, faces not identifiable, no blood, no gore, no modern national flags, no text, no letters, no captions, no logos, no readable symbols, no religious figures depicted."
AI = {
    "bridge_column": RE + "morning mist, a long column of " + ENGS + " crossing a very narrow wooden bridge two riders abreast over a wide dark river, seen from a high distance" + END,
    "hill_wait": RE + "late morning, rows of " + SCOS + " standing silent and still at the foot of a rocky wooded crag above a wet meadow, a narrow bridge and river far below, seen from behind" + END,
    "dunbar_rout": RE + "1296, a Scottish army running down a grassy hillside toward a disciplined line of mounted English knights, seen from a high distance" + END,
    "riderless_horse": RE + "stormy night on a coastal cliff path above the sea, a riderless saddled horse standing in the rain, lantern light far away" + END,
    "great_cause": RE + "inside a great medieval stone hall, a tall English king on a throne judging a crowd of Scottish nobles in colorful surcoats, seen from far behind" + END,
    "berwick_burning": RE + "a walled medieval port town by a river mouth with smoke rising from its roofs, an army camped outside, seen from a far hill" + END,
    "forest_rebels": RE + "a band of " + SCOS + " moving through a dark forest and marsh at dawn, seen from behind" + END,
    "wooden_bridge": RE + "an empty very narrow timber bridge on wooden piers over a wide tidal river, on the far side a raised earth causeway runs across wet meadow toward a steep wooded rocky crag, castle rock on the near side, seen from a high distance, no people" + END,
    "two_friars": RE + "two Dominican friars in white habits and black cloaks walking across a narrow wooden bridge toward a crag where spearmen wait, seen from behind at a distance" + END,
    "lundie": RE + "a Scottish knight in mail kneeling and pointing toward a river ford in front of English lords on horseback, seen from behind at a distance" + END,
    "cressingham": RE + "a heavy-set English royal treasurer in rich robes over mail with account rolls and coin chests in a tent, seen from behind" + END,
    "sleeping_tent": RE + "dawn, a closed silk pavilion tent with guards standing outside while knights wait beside their horses in the mist, seen from a distance" + END,
    "knighting": RE + "morning by a river, a young squire kneeling before an old earl in mail who touches his shoulder with a sword, knights and banners around, seen from far behind" + END,
    "crossing": RE + "midday, a narrow timber bridge packed with " + ENGS + " two abreast pushing forward over deep dark water, seen from the side at a distance" + END,
    "fisherman_net": "Cinematic photorealistic still, a medieval fisherman in a small boat on a calm river at dawn holding a large net ready to throw, fish shadows gathering in the water, seen from behind, no text, no letters, no logos.",
    "spear_charge": RE + "a dense mass of " + SCOS + " rushing down a slope with their long spears lowered like a hedgehog toward a wet meadow by a river, seen from behind and above" + END,
    "thweng": RE + "a lone English knight on horseback forcing his way back across a narrow crowded timber bridge with his sword raised, seen from behind at a distance" + END,
    "bridge_fire": RE + "a timber bridge over a wide river burning and collapsing, smoke rising, an army withdrawing on the near bank, seen from a high distance" + END,
    "moray_wounded": RE + "evening after a battle, a wounded Scottish nobleman lying on a cloak among his kneeling men by a campfire, seen from far behind" + END,
    "guardian": RE + "inside a stone hall, a tall Scottish commander kneeling before nobles and clergy as a sword is laid on his shoulder, banners of blue, seen from far behind" + END,
    "falkirk": RE + "1298, an open field with rings of Scottish spearmen in tight circles under a sky full of arrows from massed English longbowmen, seen from a high distance" + END,
    "next_courtrai": "Cinematic photorealistic historical reenactment, 1302 AD Flanders, Flemish townsmen militia with long spiked clubs and pikes standing behind muddy ditches facing charging French knights, overcast, seen from a high distance, no text, no letters, no logos, no modern national flags.",
    # 썸네일 배경: 2026-11-28 사용자 지시 — 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright daylight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Stirling Bridge 1297. Seen from a high aerial angle: a very narrow wooden bridge over a wide blue river packed with English knights with red pennants crossing two abreast, on the near green meadow a huge mass of Scottish spearmen with blue banners charging down from a rocky crag to block the end of the bridge, a castle on a rock in the distance. No text, no letters, no logos, no watermark, no frame, no borders, no modern national flags.",
    "thumb_bg2": "Epic historical war illustration, bright daylight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: Scottish spearmen with long spears and blue banners standing on a green rocky crag looking down at a narrow wooden bridge where a long column of English knights with red pennants is crossing a blue river. No text, no letters, no logos, no watermark, no frame, no borders, no modern national flags.",
    "thumb_bg3": "Epic historical war illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: English knights in mail with red pennants trapped on a jammed narrow wooden bridge and a wet green meadow, a wall of Scottish long spears closing the end of the bridge, knights falling into the blue river. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags.",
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
         {"id": "tension", "from": sid(chap[3]), "to": sid(chap[4] - 1), "volume": 0.17},
         {"id": "tension", "from": sid(chap[4]), "to": sid(chap[5] - 1), "volume": 0.17},
         {"id": "somber", "from": sid(chap[5]), "to": ids[-1], "volume": 0.16}]
(HERE / "photo_pins.json").write_text(json.dumps(PINS, ensure_ascii=False, indent=1), encoding="utf-8")
chars = sum(len(say(l)) for s in S for l in s["lines"])
# target_sec: 승현 eleven_v3 실측(EP05~09) 초당 약 6.5자 → 미리보기 실측으로 갱신
board = {"title": "반만 건너게 했다: 스털링 다리 전투", "subtitle": "강 건너에서 기다리던 반란군이 신호를 낸 순간 · 1297년",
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

