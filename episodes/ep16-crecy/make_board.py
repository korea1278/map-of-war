# EP16 (한국어 《격전의 세계사》) 크레시 전투 (1346) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식(look archive · sub_style dark · map_tone day · date/clock/legend/scale · clip · 지도 60%↑ · 글자 카드 25%↓)
#       + DocuKit(research.md · src · globe · weapon · punch · counters · ring) + 승현 eleven_v3 · tempo 1.0 · max_pause 0.65 + 롱폼·후킹·말투 표준
#       + 2026-12-10 자막 표준(한 번에 12~16자) → 보드 "sub_max": 16 · "sub_ideal": 13
# 막 번호: Act 1 = 콜드 오프닝(0~60초), Act 2~7 = 본편 → 장면 "act" 1~7 = act1.mp3~act7.mp3
# 전장: 크레시앙퐁티외 북동쪽 크레시~와디쿠르 언덕(남동향) — 세 부대·궁수·구덩이·수레 진지·프랑스 대열·메강 줄기는 모식(개략).
#       ⚠️ 미리보기 시트에서 crecy_zoom·somme 래스터와 메강·솜강 선이 어긋나면 public/geo/<이름>.webp 픽셀을 읽어 고칠 것
#       (래스터 픽셀↔경위도는 public/geo/rasters.json의 실제 west/east/north/south와 메르카토르 y로 계산 — EP14 교훈)
# 색: 잉글랜드군 파랑 · 프랑스군 빨강
# 재연 그림은 실사풍 시네마틱 재연 — 얼굴이 알아보이지 않게, 글자 없음, 피 표현 없음, 오늘날 국기·십자 깃발 없음

# 자막 표기(숫자) ← 낭독 문장(단어) — 긴 것부터 (사용자 지시: 자막 숫자는 숫자로)
SUBS_EP = [
    ("천삼백사십육년 팔월 이십육일", "1346년 8월 26일"), ("천삼백사십육년 칠월 십이일", "1346년 7월 12일"),
    ("천삼백이십팔년", "1328년"), ("천삼백삼십칠년", "1337년"), ("천삼백사십년", "1340년"), ("천삼백삼십삼년", "1333년"), ("천삼백사십육년", "1346년"),
    ("칠월 이십육일", "7월 26일"), ("팔월 십이일", "8월 12일"), ("팔월 이십사일", "8월 24일"), ("팔월 이십오일", "8월 25일"), ("팔월 이십육일", "8월 26일"),
    ("구월 사일", "9월 4일"), ("팔월 중순", "8월 중순"),
    ("왕 한 명과 공작 한 명 그리고 백작 열 명", "왕 1명과 공작 1명 그리고 백작 10명"),
    ("칠만 이천 명", "7만 2천 명"), ("십이만 명", "12만 명"), ("이천에서 육천 명", "2천~6천 명"), ("칠천에서 만 오천", "7천~1만 5천"),
    ("천오백사십이 명", "1,542명"), ("천오백사십이", "1,542"), ("대 사십 명", "대 40명"), ("만 명이 넘었다고", "1만 명이 넘었다고"),
    ("삼천오백 명", "3,500명"), ("이천이백 벌", "2,200벌"), ("팔천 명", "8천 명"), ("육천 명", "6천 명"), ("오천 명", "5천 명"),
    ("궁수 이천 명", "궁수 2천 명"), ("보병 천 명", "보병 1천 명"), ("팔백 명", "800명"), ("마흔 명", "40명"), ("삼백 명", "300명"),
    ("일 미터 반에서 이 미터", "1.5~2m"), ("삼십 킬로미터", "30km"), ("십육 킬로미터", "16km"), ("팔십 미터", "80m"),
    ("칠백 척", "700척"), ("이백 년", "200년"), ("삼십일 년", "31년"), ("육십구 년", "69년"), ("십 년 가까이", "10년 가까이"), ("열한 달", "11달"),
    ("샤를 사세", "샤를 4세"), ("에드워드 삼세", "에드워드 3세"), ("필리프 육세", "필리프 6세"),
    ("열다섯 살", "15살"), ("열여섯 살", "16살"), ("쉰 살", "50살"), ("아홉 살", "9살"),
    ("열다섯 번 혹은 열여섯 번", "15번 혹은 16번"), ("열다섯 번", "15번"), ("열 번", "10번"), ("두 번이나", "2번이나"),
    ("적어도 두 배", "적어도 2배"), ("세 배", "3배"), ("서너 발", "3~4발"), ("세 발 넘게", "3발 넘게"), ("한 발 쏠 때", "1발 쏠 때"), ("한 발을 다시", "1발을 다시"),
    ("세 가지", "3가지"), ("세 개의", "3개의"),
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



# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-14)
PH = {
    "froissart": ("File:Battle of crecy froissart.jpg", "크레시 전투 · 프루아사르 『연대기』 사본 삽화 · 15세기", ("프루아사르 연대기 삽화", "15세기")),
    "counting": ("File:Edward III counting the dead on the battlefield of Crécy.jpg", "크레시 싸움터에서 주검을 세는 에드워드 3세 · 프루아사르 『연대기』 · 1410년 무렵", ("프루아사르 연대기 삽화", "1410년 무렵")),
    "somme_west": ("File:Benjamin West - Edward III Crossing the Somme - WGA25552.jpg", "솜강을 건너는 에드워드 3세 · 벤저민 웨스트 · 1788년", ("벤저민 웨스트 그림", "1788년 · 후대 그림")),
    "caen": ("File:Prise caen 1346.jpg", "1346년 캉 습격 · 프루아사르 『연대기』 삽화", ("프루아사르 연대기 삽화", "15세기")),
    "edward3": ("File:King Edward III from NPG.jpg", "잉글랜드 왕 에드워드 3세 · 후대 초상 · 영국 국립 초상화 미술관", ("에드워드 3세", "후대 초상")),
    "blackprince": ("File:Edward, the Black Prince, Canterbury (2896092290) (cropped).jpg", "캔터베리 대성당의 웨일스 공 에드워드 무덤 조각", ("흑태자 무덤 조각", "캔터베리 대성당")),
    "bohemia": ("File:Crécy-en-Ponthieu 24-09-2008 10-41-02.JPG", "보헤미아 왕 요한을 기리는 기념물 · 크레시 근처 에스트레레크레시", ("보헤미아 왕 기념물", "오늘날")),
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
    # --- 유럽 · 영불해협 ---
    "london": [-0.128, 51.507, "런던"], "paris": [2.352, 48.857, "파리"], "bordeaux": [-0.579, 44.838, "보르도"], "gascony": [-0.4, 44.2, "가스코뉴"],
    "sluys": [3.40, 51.31, "슬로이스"], "flanders": [3.2, 50.95, "플랑드르"], "wales": [-3.6, 52.3, "웨일스"], "bannock": [-3.93, 56.09, "배넉번 · 1314"],
    "halidon": [-2.04, 55.79, "핼리던 힐 · 1333"], "prague": [14.42, 50.08, "프라하 · 보헤미아"], "genoa": [8.946, 44.405, "제노바"], "calais": [1.858, 50.951, "칼레"],
    "courtrai": [3.265, 50.828, "쿠르트레"], "morgarten": [8.64, 47.11, "모르가르텐"], "agincourt": [2.141, 50.463, "아쟁쿠르"],
    "england_c": [-1.5, 52.4, "잉글랜드"], "france_c": [2.4, 47.2, "프랑스"], "scot_c": [-4.0, 56.6, "스코틀랜드"],
    # --- 노르망디 · 센강 · 솜강 ---
    "stvaast": [-1.268, 49.588, "생바스트라우그"], "caen": [-0.370, 49.183, "캉"], "rouen": [1.099, 49.443, "루앙"], "poissy": [2.046, 48.929, "푸아시"],
    "amiens": [2.296, 49.894, "아미앵"], "abbeville": [1.833, 50.105, "아브빌"], "blanche": [1.715, 50.137, "블랑슈타크 여울"], "crecy": [1.8839, 50.2531, "크레시앙퐁티외"],
    "somme_c": [2.05, 49.98, "솜강"], "seine_c": [1.48, 49.09, "센강"], "normandy_c": [-0.6, 49.0, "노르망디"],
    # --- 블랑슈타크 근접 (모식) ---
    "bl_s": [1.716, 50.128, "남쪽 기슭"], "bl_n": [1.716, 50.147, "북쪽 둑"],
    # --- 크레시 싸움터 (모식 · 개략) ---
    "wadicourt": [1.900, 50.267, "와디쿠르"], "mill": [1.8925, 50.2612, "풍차"], "valley": [1.9000, 50.2530, "골짜기"],
    "en_r": [1.8913, 50.2578, "웨일스 공"], "en_l": [1.8980, 50.2621, "애런들 백작"], "en_k": [1.8942, 50.2630, "왕의 예비대"],
    "laager": [1.8955, 50.2652, "짐수레 진지"], "fr_g": [1.8993, 50.2550, "제노바 석궁병"], "fr_k": [1.9022, 50.2526, "알랑송 백작"],
    "croix": [1.9108, 50.2438, "보헤미아 왕이 쓰러진 곳"], "philip": [1.9060, 50.2490, "필리프 6세"], "maye": [1.872, 50.2488, "메강"],
}
V = {
    "europe": {"center": [3.5, 50.0], "span": 24.0}, "britain": {"center": [-2.4, 53.6], "span": 12.0},
    "channel": {"center": [0.8, 50.0], "span": 10.0}, "france": {"center": [1.0, 47.9], "span": 20.0},
    "norm": {"center": [0.55, 49.55], "span": 7.5}, "somme": {"center": [1.95, 50.05], "span": 1.6},
    "area": {"center": [1.81, 50.19], "span": 0.6}, "blan": {"center": [1.718, 50.138], "span": 0.12},
    "field": {"center": [1.8975, 50.2565], "span": 0.08}, "wide_f": {"center": [1.900, 50.2525], "span": 0.12},
}
LAND = {"home": ["250", "826"], "foreign": ["056", "528", "276", "442", "756", "724", "380", "203", "040", "372"]}

ENG_C = "#1f5fbf"
FRA_C = "#c9242c"
RIV_C = "#5aa0d8"

SOMME = [[2.296, 49.894], [2.14, 49.94], [2.02, 49.995], [1.91, 50.05], [1.833, 50.105], [1.76, 50.125], [1.715, 50.137], [1.64, 50.18], [1.58, 50.21]]
SEINE = [[2.352, 48.857], [2.20, 48.90], [2.046, 48.929], [1.70, 49.00], [1.48, 49.09], [1.20, 49.28], [1.099, 49.443], [0.80, 49.43], [0.35, 49.47], [0.11, 49.49]]
ROUTE_W = [[-1.268, 49.588], [-1.47, 49.51], [-1.25, 49.30], [-1.09, 49.12], [-0.37, 49.183]]
ROUTE_S = [[-0.37, 49.183], [0.23, 49.15], [0.95, 49.25], [1.45, 49.05], [2.046, 48.929]]
ROUTE_N = [[2.046, 48.929], [2.08, 49.43], [1.95, 49.80], [1.78, 49.98], [1.715, 50.137]]
ROUTE_C = [[1.715, 50.137], [1.70, 50.185], [1.80, 50.23], [1.8839, 50.2531]]
PH_N = [[2.352, 48.857], [2.42, 49.40], [2.296, 49.894]]
PH_AB = [[2.296, 49.894], [2.10, 49.98], [1.833, 50.105]]
PH_BL = [[1.833, 50.105], [1.76, 50.122], [1.725, 50.130]]
PH_APP = [[1.833, 50.105], [1.87, 50.17], [1.905, 50.232], [1.912, 50.243], [1.903, 50.251]]
PH_FLEE = [[1.906, 50.249], [1.93, 50.22], [1.96, 50.17]]
TO_CALAIS = [[1.8839, 50.2531], [1.80, 50.50], [1.858, 50.951]]
# --- 블랑슈타크 (모식) ---
BL_RIV = [[1.80, 50.108], [1.765, 50.124], [1.735, 50.133], [1.715, 50.138], [1.69, 50.150], [1.66, 50.168]]
BL_EN = [[1.704, 50.129], [1.728, 50.127]]
BL_FR = [[1.704, 50.1475], [1.728, 50.1455]]
BL_WADE = [[1.716, 50.130], [1.717, 50.144]]
# --- 크레시 싸움터 (모식) ---
RIDGE = [[1.8860, 50.2560], [1.8935, 50.2610], [1.9035, 50.2668]]
MAYE = [[1.935, 50.2385], [1.915, 50.2425], [1.898, 50.2475], [1.885, 50.2505], [1.870, 50.2490], [1.850, 50.2450]]
EN_R = [[1.8888, 50.2562], [1.8938, 50.2594]]
EN_L = [[1.8955, 50.2604], [1.9005, 50.2638]]
EN_K = [[1.8925, 50.2620], [1.8960, 50.2642]]
AR1 = [[1.8874, 50.2552], [1.8886, 50.2560]]
AR2 = [[1.8940, 50.2596], [1.8953, 50.2603]]
AR3 = [[1.9007, 50.2640], [1.9020, 50.2648]]
FR_G = [[1.8960, 50.2530], [1.9030, 50.2574]]
FR_K = [[1.8990, 50.2506], [1.9062, 50.2553]]
FR_K2 = [[1.9020, 50.2486], [1.9092, 50.2532]]
CH1 = [[1.9000, 50.2522], [1.8930, 50.2572]]
CH2 = [[1.9035, 50.2540], [1.8985, 50.2596]]
CH3 = [[1.9065, 50.2556], [1.9015, 50.2626]]
VOLLEY1 = [[1.8915, 50.2588], [1.8975, 50.2540]]
VOLLEY2 = [[1.8975, 50.2612], [1.9025, 50.2560]]
GEN_SHOT = [[1.8990, 50.2552], [1.8950, 50.2578]]
GEN_BACK = [[1.8995, 50.2552], [1.9035, 50.2515]]
PITS = [[1.8885, 50.2549], [1.8948, 50.2585], [1.9018, 50.2628], [1.9028, 50.2618], [1.8955, 50.2574], [1.8893, 50.2539]]
LATE_FR = [[1.925, 50.235], [1.910, 50.246]]
EN_HORSE = [[1.9000, 50.2600], [1.9080, 50.2500]]

EN = lambda path, on=None, at=0, face=-1, d=(3, 3, 3, 3, 3), **kw: dict({"k": "phalanx", "path": path, "depth": list(d), "face": face, "px": 4, "color": "blue"},
                                                                       **({"on": on} if on else {"at": at}), **kw)
FR = lambda path, on=None, at=0, run=0, face=1, d=(2, 3, 3, 3, 3, 3, 2), **kw: dict({"k": "phalanx", "path": path, "depth": list(d), "face": face, "px": 4, "color": "red"},
                                                                                  **({"on": on} if on else {"at": at}), **({"run": run, "runAt": at + 0.3} if run else {}), **kw)
AR = lambda on=None, at=0: [EN(p, on, at, d=(1, 1, 1)) for p in (AR1, AR2, AR3)]
RIV = lambda path, at=0, on=None: dict(line(path, at, RIV_C, on), glow=False)
RD = lambda path, at=0, on=None, color="#e0a040": dict(line(path, at, color, on), glow=False)
RIDGE_L = lambda at=0, on=None: dict(line(RIDGE, at, "#ffd400", on), glow=True)
PITS_Z = lambda at=0, on=None, t=None, op=0.4: dict(zone(PITS, t, at, on, color="#7f6a4a"), op=op)
FBASE = lambda: [RIV(MAYE), RIDGE_L(), LOCK("crecy", 0, "크레시"), LOCK("wadicourt", 0, "와디쿠르")]
ENG_ALL = lambda at=0: [EN(EN_R, at=at), EN(EN_L, at=at), EN(EN_K, at=at, d=(2, 2, 2))] + AR(at=at)
FIELD = lambda items, tilt=10, **kw: m("field", "field", FBASE() + items, tilt=tilt, demSea=True, **kw)
WIDEF = lambda items, tilt=8, **kw: m("wide_f", "wide_f", FBASE() + items, tilt=tilt, demSea=True, **kw)
AREA = lambda items, tilt=6, **kw: m("area", "area", [RIV(SOMME), RIV(MAYE)] + items, tilt=tilt, **kw)
SOMME_M = lambda items, tilt=0, **kw: m("somme", "somme", [RIV(SOMME)] + items, tilt=tilt, **kw)
BLAN = lambda items, tilt=8, **kw: m("blan", "blan", [RIV(BL_RIV)] + items, tilt=tilt, demSea=True, **kw)
NORM = lambda items, tilt=0, **kw: m("norm", "norm", [RIV(SEINE), RIV(SOMME)] + items, tilt=tilt, **kw)
CHAN = lambda items, tilt=0, **kw: m("channel", "channel", items, tilt=tilt, **kw)
FRAN = lambda items, tilt=0, **kw: m("france", "france", items, tilt=tilt, **kw)
BRIT = lambda items, tilt=0, **kw: m("britain", "britain", items, tilt=tilt, **kw)
EUR = lambda items, tilt=0, **kw: m("europe", "europe", items, tilt=tilt, **kw)
LEG = [{"icon": "ally", "text": "잉글랜드군", "color": ENG_C}, {"icon": "enemy", "text": "프랑스군", "color": FRA_C}]
LEG_F = LEG + [{"icon": "line", "text": "언덕 마루 · 모식", "color": "#ffd400"}, {"icon": "line", "text": "강 · 개략", "color": RIV_C}]
FS = "500 m"
WS = "1 km"
QUESTION = "기사의 시대에\n프랑스 최정예 기사들은 왜\n평민 궁수들 앞에서 무너졌을까"

# ===== 제1막 · 콜드 오프닝 (사건 직격 → 모순 3단 → X 반전 → 중앙 질문 카드 → 타이틀) =====
sc(1, m("europe", "field", FBASE() + ENG_ALL(1.6) + [FR(FR_K, at=2.0), LOCK("valley", 2.6, "크레시 언덕 · 1346")],
        flight=["europe", "channel", "somme", "field"], flightDur=5.0, hud=True, tilt=12, demSea=True),
   date="1346. 8. 26", clock="해 질 무렵", legend=LEG_F, scale=FS,
   hook={"hud": [HUD("1346년 8월 26일", "해 질 무렵 · 크레시", "북프랑스", on="크레시의")]}, sfx=SW(0) + PING(2.6), src=[1])
sc(1, ai("sun_after_rain", lower={"date": "1346년 8월 26일", "title": "비가 그친 크레시 언덕"}), label=DRAMA, src=[6])
sc(1, FIELD(ENG_ALL() + [FR(FR_K), red_a(CH1, on="또다시", w=1.1), red_a(CH2, on="비탈을", w=1.1)]), legend=LEG_F, scale=FS, src=[1])
sc(1, ai("arrow_storm"), label=DRAMA, sfx=FAR(0.3))
sc(1, punch("그런데 이상한 점"))
sc(2, ranks([4, 5, 5, 5, 4], vs=[9, 10, 11, 11, 11, 10, 9], title="작은 군대 대 유럽 최강 기사",
            labels=[{"text": "잉글랜드군", "x": 0.25, "y": 0.42}, {"text": "프랑스 기사", "x": 0.75, "y": 0.42}]),
   hook={"hud": [HUD("프랑스", "유럽에서 가장 크고 부유한 왕국", "유럽 최고의 기사", color="#FF3B30", on="부유한")]}, src=[1])
sc(1, ai("longbow_line", lower={"title": "언덕 위의 평민 궁수들", "sub": "군대의 절반쯤"}), label=DRAMA, src=[1])
sc(1, FIELD(ENG_ALL() + [FR(FR_K), FR(FR_K2)], counters=[cnt(2, "배", "프랑스군 · 적어도", on="두 배")]), legend=LEG_F, scale=FS,
   hook={"hud": [HUD("적어도 2배", "프랑스군 대 잉글랜드군", "많게는 3배", color="#FF3B30", on="두 배")]}, src=[1])
sc(2, black("겁먹고 달아난 기사들?", "한 번도 물러서지 않았다"), hook={"neg": {"text": "겁먹고 달아난 기사들", "on": "겁먹은", "xOn": "않았습니다"}}, src=[1])
sc(1, ph("froissart", pos="50% 40%", marks=[mk("밤이 깊도록 15번 돌격", 0.5, 0.12, "열다섯")]), label=plabel("froissart"), src=[9])
sc(1, FIELD(ENG_ALL() + [FR(FR_K), LOCK("valley", 0, "크레시 언덕")]), legend=LEG_F, scale=FS, hook={"question": {"text": QUESTION, "at": 0.02}}, src=[1])
sc(1, {"type": "titlecard", "title": "멈추지 못한 기사들", "sub": "크레시 전투 · 1346년", "at": 0, "q": pin("froissart")}, flash=True)
next_act()

# ===== 제2막 · 왕관 하나에 두 왕 =====
sc(1, globe([8.64, 47.11], [1.88, 50.25], [[8.64, 47.11], [1.88, 50.25]],
            [{"ll": [8.64, 47.11], "text": "모르가르텐 · 1315"}, {"ll": [1.88, 50.25], "text": "크레시 · 1346", "on": "모르가르텐을"}], on="모르가르텐을", dur=3.6, zoom={"to": 2.4, "at": 0.1, "dur": 1.6}),
   pauseBefore=0.5, chapter={"num": "제2막", "title": "왕관 하나에 두 왕"}, date="1328", sfx=SW(0))
sc(1, EUR([LOCK("crecy", on="프랑스", text="북프랑스 들판")]), legend=LEG, scale="200 km")
sc(1, FRAN([LOCK("paris", on="샤를", text="파리 · 샤를 4세"), badge("paris", "아들 없이 세상을 떠남", "#111", on="아들", dy=60)]), date="1328", legend=LEG, scale="200 km", src=[1])
sc(2, CHAN([LOCK("paris", 0, "파리"), dash_b([[2.352, 48.857], [-0.128, 51.507]], on="바다"), LOCK("london", on="에드워드", text="런던 · 에드워드 3세")]), legend=LEG, scale="100 km")
sc(1, doc("프랑스 왕관의 핏줄", ["샤를 4세 · 아들 없이 세상을 떠남", "누이 이사벨의 아들 → 에드워드 3세 · 잉글랜드 왕", "사촌 → 발루아 가문의 필리프"], "왕위 다툼", "research.md 요지 · 재구성"))
sc(2, FRAN([LOCK("paris", 0, "파리"), LOCK("london", 0, "런던"), badge("paris", "잉글랜드 왕에게 왕관은 안 된다", FRA_C, on="왕관을", dy=60)]), legend=LEG, scale="200 km")
sc(2, FRAN([LOCK("paris", on="발루아", text="필리프 6세 · 발루아 가문")]), legend=LEG, scale="200 km")
sc(1, ph("edward3", pos="50% 30%", marks=[mk("그때 15살", 0.5, 0.12, "열다섯")]), label=plabel("edward3"))
sc(2, FRAN([LOCK("paris", 0, "파리"), zone([[-1.6, 45.6], [0.6, 45.4], [1.0, 44.2], [0.2, 43.4], [-1.5, 43.5]], "가스코뉴", on="가스코뉴였죠", color=ENG_C), LOCK("bordeaux", on="가스코뉴였죠")]),
   legend=LEG, scale="200 km", src=[3])
sc(1, FRAN([zone([[-1.6, 45.6], [0.6, 45.4], [1.0, 44.2], [0.2, 43.4], [-1.5, 43.5]], "가스코뉴", 0, color=ENG_C), badge("bordeaux", "이 땅에선 프랑스 왕의 신하", "#111", on="신하였습니다", dy=60)]), legend=LEG, scale="200 km")
sc(1, punch("바다 건너에선 왕 · 여기선 신하"))
sc(2, FRAN([zone([[-1.6, 45.6], [0.6, 45.4], [1.0, 44.2], [0.2, 43.4], [-1.5, 43.5]], "가스코뉴", 0, color=ENG_C), red_a([[2.352, 48.857], [-0.5, 44.9]], on="거둬들이겠다고", w=1.0),
            badge("london", "내가 프랑스의 진짜 왕", ENG_C, on="진짜", dy=60)]), date="1337", legend=LEG, scale="200 km", src=[3])
sc(1, text("백년전쟁의 시작", "yellow", "1337년부터 100년 넘게"), src=[3])
sc(1, CHAN([LOCK("sluys", on="슬로이스에서", text="슬로이스 · 1340"), badge("sluys", "프랑스 함대 격파", ENG_C, on="무너뜨립니다", dy=60)]), date="1340", legend=LEG, scale="100 km", src=[3])
sc(1, ai("sluys_battle", lower={"date": "1340년", "title": "슬로이스 해전", "sub": "바다를 쥔 잉글랜드"}), label=DRAMA)
sc(3, CHAN([LOCK("france_c", 0, "프랑스"), badge("paris", "말 탄 기사 · 압도적", FRA_C, on="기사", dy=60), LOCK("london", 0, "잉글랜드")]), legend=LEG, scale="100 km")
sc(3, ai("longbow_close", lower={"title": "장궁", "sub": "주목 나무 · 사람 키만 한 활"}, counters=[cnt(2, "m", "장궁 길이 · 최대", on="이 미터")]), label=DRAMA, src=[11])
sc(2, BRIT([LOCK("wales", on="웨일스", text="웨일스"), badge("england_c", "평민 궁수", ENG_C, on="평민", dy=60)]), legend=LEG, scale="100 km")
sc(2, BRIT([LOCK("wales", 0, "웨일스"), badge("england_c", "어릴 때부터 몇 년을 연습", ENG_C, on="연습해야", dy=60)]), legend=LEG, scale="100 km")
sc(1, cmp("석궁병", "1발", "장궁병", "3발 넘게", "red", "blue"), src=[1])
sc(2, BRIT([LOCK("scot_c", on="스코틀랜드였습니다", text="스코틀랜드")]), legend=LEG, scale="100 km")
sc(1, BRIT([LOCK("bannock", on="배넉번에서"), badge("bannock", "잉글랜드 기사들의 패배", FRA_C, on="졌죠", dy=60)]), date="1314", legend=LEG, scale="100 km")
sc(2, ranks([3, 4, 4, 4, 3], title="말에서 내린 기사 · 양옆의 궁수",
            labels=[{"text": "궁수", "x": 0.2, "y": 0.42}, {"text": "걸어서 버티는 기사", "x": 0.5, "y": 0.36}, {"text": "궁수", "x": 0.8, "y": 0.42}]))
sc(1, BRIT([LOCK("halidon", on="핼리던"), badge("halidon", "새 싸움법이 통하다", ENG_C, on="통했습니다", dy=60)]), date="1333", legend=LEG, scale="100 km")
sc(2, ai("dismounted_knights", lower={"title": "말에서 내린 기사들", "sub": "기사의 시대의 낯선 싸움법"}), label=DRAMA)
next_act()

# ===== 제3막 · 불타는 노르망디 =====
MID = []
sc(1, NORM([LOCK("stvaast", 0.2), LOCK("normandy_c", 0.4, "노르망디")]), pauseBefore=0.5, chapter={"num": "제3막", "title": "불타는 노르망디"},
   date="1346. 7. 12", legend=LEG, scale="50 km", sfx=SW(0), src=[1])
sc(1, ai("landing", lower={"date": "1346년 7월 12일", "title": "생바스트라우그 상륙"}, counters=[cnt(700, "척", "잉글랜드 배 · 넘게", on="칠백")]), label=DRAMA, src=[1])
sc(2, NORM([unit("stvaast", "잉글랜드군", "blue", 0.1, pulse=True)], counters=[cnt(7000, "명", "학자 추정 · 적게", on="칠천"), cnt(15000, "명", "학자 추정 · 많게", on="만 오천")]),
   legend=LEG, scale="50 km", src=[1, 4])
sc(3, ph("blackprince", pos="50% 35%", marks=[mk("웨일스 공 에드워드 · 16살에 기사로", 0.5, 0.12, "웨일스")]), label=plabel("blackprince"), src=[5, 11])
sc(2, NORM([unit("stvaast", "잉글랜드군", "blue", 0), blue_a(ROUTE_W, on="불태우고", w=1.1), badge("normandy_c", "슈보시 · 불태우고 빼앗기", ENG_C, on="슈보시라고", dy=60)]), legend=LEG, scale="50 km", src=[3])
sc(2, ai("chevauchee", lower={"title": "슈보시", "sub": "불타는 마을들"}), label=DRAMA)
sc(2, NORM([blue_a(ROUTE_W, 0, 1.1), badge("paris", "나와서 싸우든지", ENG_C, on="골라라", dy=60)]), legend=LEG, scale="50 km")
sc(1, NORM([blue_a(ROUTE_W, 0, 1.1), LOCK("caen", on="캉을")]), date="1346. 7. 26", legend=LEG, scale="50 km", src=[1])
sc(2, ph("caen", pos="50% 45%", marks=[mk("병사와 시민 5천 명 넘게", 0.5, 0.12, "오천")]), label=plabel("caen"), src=[1])
sc(1, NORM([blue_a(ROUTE_W, 0, 1.1), LOCK("caen", 0), badge("caen", "원수 외 백작 · 포로", FRA_C, on="사로잡히죠", dy=60)]), legend=LEG, scale="50 km", src=[1])
sc(2, doc("프랑스군 원수", ["왕을 대신해 군대의 질서를 잡는 자리", "1346년 7월 캉에서 외 백작이 포로로", "한 달 뒤 크레시의 빈자리"], "빈자리", "research.md [1] 요지"), src=[1])
sc(2, NORM([blue_a(ROUTE_W, 0, 1.0), blue_a(ROUTE_S[:3], on="센강으로", w=1.1), RIV(SEINE, on="센강으로"), mark("rouen", "red", text="다리 끊김", on="끊어")]), legend=LEG, scale="50 km", src=[1])
sc(2, NORM([blue_a(ROUTE_W, 0, 1.0), blue_a(ROUTE_S, on="파리", w=1.1), LOCK("paris", 0.2), LOCK("poissy", on="푸아시에")], counters=[cnt(30, "km", "파리까지 · 남짓", on="삼십")]),
   date="1346. 8. 12", legend=LEG, scale="50 km", src=[1])
sc(1, NORM([blue_a(ROUTE_S, 0, 1.0), LOCK("poissy", 0), badge("poissy", "다리를 고쳐 건넘", ENG_C, on="건넙니다", dy=60)]), legend=LEG, scale="50 km", src=[1])
sc(2, NORM([blue_a(ROUTE_S, 0, 1.0), blue_a(ROUTE_N, on="북쪽으로", w=1.1), LOCK("flanders", on="플랑드르에서")]), legend=LEG, scale="50 km", src=[1])
sc(2, NORM([blue_a(ROUTE_N, 0, 1.0), unit("paris", "필리프의 대군", "red", 0.1, pulse=True)],
           counters=[cnt(8000, "명", "말 탄 기사", on="팔천"), cnt(6000, "명", "석궁병", on="육천")]), legend=LEG, scale="50 km", src=[1])
sc(1, punch("쫓는 쪽과 쫓기는 쪽"))
sc(2, SOMME_M([red_a(PH_N[1:], on="솜강에", w=1.1), LOCK("amiens", on="아미앵에"), mark([1.91, 50.05], "red", text="막힘", on="여울에"), mark([2.14, 49.94], "red", text="막힘", on="여울에"),
               mark([1.833, 50.105], "red", text="막힘", on="여울에")]), legend=LEG, scale="10 km", src=[1])
sc(2, SOMME_M([unit([1.80, 49.98], "잉글랜드군", "blue", 0.1, pulse=True), red_a([[2.296, 49.894], [1.95, 49.93]], on="다가옵니다", w=1.2), LOCK("abbeville", 0.2)]), legend=LEG, scale="10 km", src=[2])
sc(2, SOMME_M([unit([1.80, 49.98], "잉글랜드군", "blue", 0), red_a([[2.296, 49.894], [1.95, 49.93]], 0, 1.2), badge("amiens", "강과 바다 사이에 몰아넣었다", FRA_C, on="몰아넣었다", dy=60)]), legend=LEG, scale="10 km")
sc(1, SOMME_M([unit([1.80, 49.98], "잉글랜드군", "blue", 0), ring([1.80, 49.98], 9, "독 안에 든 쥐", "#ffd400", on="독")]), legend=LEG, scale="10 km")
next_act()

# ===== 제4막 · 썰물의 여울 =====
MID.append(nid())
sc(1, SOMME_M([unit([1.80, 49.98], "잉글랜드군", "blue", 0), dash_b([[1.80, 49.98], [1.91, 50.04]], 0.2), dash_b([[1.80, 49.98], [1.84, 50.09]], 0.4), dash_b([[1.80, 49.98], [2.10, 49.96]], 0.6)]),
   pauseBefore=0.5, chapter={"num": "제4막", "title": "썰물의 여울"}, legend=LEG, scale="10 km", sfx=SW(0), src=[1])
sc(2, SOMME_M([LOCK("blanche", on="여울이"), badge("blanche", "썰물 때만", "#111", on="썰물", dy=60)], counters=[cnt(16, "km", "바다에서", on="십육")]), legend=LEG, scale="10 km", src=[2])
sc(1, ph("somme_west", pos="50% 45%"), label=plabel("somme_west"))
sc(1, BLAN([EN(BL_EN, at=0.2, face=1), LOCK("bl_s", 0.3, "잉글랜드군")]), date="1346. 8. 24", clock="새벽", legend=LEG, scale=FS, src=[1, 2])
sc(2, BLAN([EN(BL_EN, face=1), FR(BL_FR, on="둑에는", face=-1, d=(2, 2, 2, 2, 2))], counters=[cnt(3500, "명", "건너편 프랑스군", on="삼천오백")]), legend=LEG, scale=FS, src=[1, 2])
sc(1, ai("blanchetaque", lower={"date": "1346년 8월 24일", "title": "블랑슈타크 여울", "sub": "물에 잠긴 채"}), label=DRAMA)
sc(1, BLAN([EN(BL_EN, face=1), FR(BL_FR, face=-1, d=(2, 2, 2, 2, 2)), swarm(BL_WADE, "blue", 90, 1.6, on="물속에서")]), legend=LEG, scale=FS, src=[2])
sc(2, BLAN([EN(BL_EN, face=1), FR(BL_FR, face=-1, d=(2, 2, 2, 2, 2), run=60, at=0.4), swarm(BL_WADE, "blue", 80, 1.6, at=0.1), blue_a(BL_WADE, on="둑을", w=1.2)]), legend=LEG, scale=FS, src=[2])
sc(2, SOMME_M([unit("blanche", "잉글랜드군 · 건넘", "blue", 0), red_a(PH_BL, on="강가에", w=1.1), badge("blanche", "밀물 · 여울이 잠김", RIV_C, on="밀물이", dy=-60)]), legend=LEG, scale="10 km", src=[1])
sc(2, SOMME_M([unit("blanche", "잉글랜드군", "blue", 0), red_a([[1.725, 50.130], [1.833, 50.105]], on="아브빌로", w=1.0), LOCK("abbeville", on="아브빌로"), badge("blanche", "번 하루", "#111", on="하루가", dy=60)]),
   legend=LEG, scale="10 km", src=[1])
sc(3, CHAN([LOCK("flanders", 0.1), mark("flanders", "red", text="돌아감", on="돌아가"), unit("crecy", "에드워드 홀로", "blue", 0.5, pulse=True)]), legend=LEG, scale="100 km", src=[1])
sc(2, AREA([unit("blanche", "잉글랜드군", "blue", 0), red_a(PH_BL, 0.2, 1.0), badge("blanche", "언젠가는 붙잡힌다", "#111", on="붙잡힌다", dy=60)]), legend=LEG, scale="5 km")
sc(2, ai("edward_ride", lower={"title": "싸울 땅은 내가 고른다", "sub": "에드워드 3세"}), label=DRAMA)
sc(1, AREA([blue_a(ROUTE_C, on="크레시앙퐁티외라는", w=1.1), LOCK("crecy", on="크레시앙퐁티외라는"), LOCK("blanche", 0)]), date="1346. 8. 25", legend=LEG, scale="5 km", src=[1])
sc(1, FIELD([LOCK("mill", on="언덕이", text="크레시~와디쿠르 언덕")]), legend=LEG_F, scale=FS, src=[1, 8])
sc(1, ai("crecy_ridge", lower={"title": "크레시 언덕", "sub": "남동쪽으로 완만한 비탈"}), label=DRAMA, src=[1])
sc(2, FIELD([badge("crecy", "오른쪽 끝 · 마을과 강", ENG_C, on="오른쪽", dy=60), badge("wadicourt", "왼쪽 끝 · 마을", ENG_C, on="왼쪽", dy=-60),
             dash_r([[1.9060, 50.2520], [1.8990, 50.2585]], on="앞쪽")]), legend=LEG_F, scale=FS, src=[1])
sc(1, FIELD(ENG_ALL(0.2)), legend=LEG_F, scale=FS, src=[1])
sc(3, FIELD(ENG_ALL() + [LOCK("en_r", on="웨일스")], counters=[cnt(800, "명", "기사", on="팔백"), cnt(2000, "명", "궁수", on="이천"), cnt(1000, "명", "보병", on="보병")]),
   legend=LEG_F, scale=FS, src=[1])
sc(1, FIELD(ENG_ALL() + [LOCK("mill", on="풍차에서", text="풍차 · 에드워드 3세"), LOCK("en_k", 0.2)]), legend=LEG_F, scale=FS, src=[6])
sc(2, FIELD(ENG_ALL() + [badge("mill", "기사들은 모두 말에서 내린다", ENG_C, on="내린다", dy=-60)]), legend=LEG_F, scale=FS, src=[1])
sc(1, FIELD(ENG_ALL() + [ring("laager", 0.15, "짐수레 진지 · 말", "#ffd400", on="짐수레를")]), legend=LEG_F, scale=FS, src=[1])
sc(1, ranks([2, 4, 4, 4, 2], title="걸어서 버티는 기사 · 비스듬한 궁수",
            labels=[{"text": "궁수", "x": 0.18, "y": 0.42}, {"text": "말에서 내린 기사", "x": 0.5, "y": 0.36}, {"text": "궁수", "x": 0.82, "y": 0.42}]), src=[1])
sc(2, FIELD(ENG_ALL() + [PITS_Z(on="구덩이를", t="구덩이"), badge("en_l", "작은 화약 무기", "#111", on="화약", dy=-60)]), legend=LEG_F, scale=FS, src=[1])
sc(1, ai("archers_wheat", lower={"title": "숲과 밀밭에 숨은 궁수들"}), label=DRAMA, src=[1])
sc(2, FIELD(ENG_ALL() + [PITS_Z(), ring("laager", 0.15, None, "#ffd400", 0)]), date="1346. 8. 26", clock="아침", legend=LEG_F, scale=FS, src=[1])
next_act()

# ===== 제5막 · 비가 그친 저녁 =====
MID.append(nid())
sc(1, AREA([red_a(PH_APP, on="아브빌을", w=1.2), LOCK("abbeville", 0.1), LOCK("crecy", 0.2)]), pauseBefore=0.5, chapter={"num": "제5막", "title": "비가 그친 저녁"},
   date="1346. 8. 26", clock="아침", legend=LEG, scale="5 km", sfx=SW(0), src=[1])
sc(1, AREA([red_a(PH_APP, 0, 1.2), unit("abbeville", "필리프의 대군", "red", 0.1, pulse=True)],
           counters=[cnt(72000, "명", "연대기 속 숫자", on="칠만"), cnt(120000, "명", "또 다른 연대기", on="십이만")]), legend=LEG, scale="5 km", src=[1])
sc(1, cmp("연대기", "7만 2천~12만", "요즘 학자들", "기사 8천 + 석궁병 2천~6천 + 보병", "red", "blue"), src=[1])
sc(1, ranks([4, 5, 5, 5, 4], vs=[8, 9, 10, 11, 11, 11, 10, 9, 8], title="적어도 2배 · 많게는 3배",
            labels=[{"text": "잉글랜드군", "x": 0.22, "y": 0.42}, {"text": "프랑스군", "x": 0.75, "y": 0.42}]), src=[1])
sc(2, ai("march_column", lower={"title": "길게 늘어진 행군", "sub": "앞뒤가 뒤엉킨 대군"}), label=DRAMA, src=[1])
sc(1, WIDEF(ENG_ALL() + [red_a(PH_APP[2:], on="골짜기에", w=1.1), FR(FR_K2, on="골짜기에")]), clock="오후 늦게", legend=LEG_F, scale=WS, src=[1])
sc(3, WIDEF(ENG_ALL() + [FR(FR_K2), FR(FR_K, on="밀려드는"), badge("valley", "오늘은 멈추자?", "#111", on="멈추고", dy=60)]), legend=LEG_F, scale=WS)
sc(2, WIDEF(ENG_ALL() + [FR(FR_K2), FR(FR_K), badge("fr_k", "영광은 맨 앞에 선 자의 것", FRA_C, on="영광은", dy=60)]), legend=LEG_F, scale=WS)
sc(2, WIDEF(ENG_ALL() + [FR(FR_K2), FR(FR_K), badge("fr_k", "원수 없음 · 캉에서 포로", FRA_C, on="원수는", dy=-60)]), legend=LEG_F, scale=WS, src=[1])
sc(2, FIELD(ENG_ALL() + [FR(FR_G, on="제노바", d=(1, 2, 2, 2, 2, 2, 1)), LOCK("fr_g", on="제노바")]), legend=LEG_F, scale=FS, src=[1])
sc(1, ai("genoese_march", lower={"title": "제노바 석궁병", "sub": "하루 종일 걸어온 참"}), label=DRAMA, src=[6])
sc(2, FIELD(ENG_ALL() + [FR(FR_G, d=(1, 2, 2, 2, 2, 2, 1))]), legend=LEG_F, scale=FS,
   clip=CLIP("프루아사르 『연대기』 · 요지 · 재구성", "우리는 지금\n[[싸울 몸이 아니다]]", on="싸울"), src=[6])
sc(1, FIELD(ENG_ALL() + [FR(FR_G, d=(1, 2, 2, 2, 2, 2, 1)), badge("fr_g", "더 큰 문제", FRA_C, on="문제도", dy=60)]), legend=LEG_F, scale=FS)
sc(2, ai("pavise_wagon", lower={"title": "짐수레에 실린 큰 방패", "sub": "석궁병의 방패"}), label=DRAMA, src=[1])
sc(1, ai("storm", lower={"title": "천둥과 소나기"}), label=DRAMA, src=[6])
sc(2, FIELD(ENG_ALL() + [FR(FR_G, d=(1, 2, 2, 2, 2, 2, 1)), badge("mill", "해를 등진 잉글랜드군", ENG_C, on="등지고", dy=-60), badge("fr_g", "눈부신 해", "#d08a00", on="해가", dy=60)]),
   clock="저녁", legend=LEG_F, scale=FS, src=[6])
sc(2, FIELD(ENG_ALL() + [FR(FR_G, d=(1, 2, 2, 2, 2, 2, 1)), swarm(GEN_SHOT, "red", 60, 1.4, on="쏩니다")]), legend=LEG_F, scale=FS, src=[1])
sc(2, FIELD(ENG_ALL() + [FR(FR_G, d=(1, 2, 2, 2, 2, 2, 1)), swarm(VOLLEY1, "blue", 110, 1.8, on="시위를"), swarm(VOLLEY2, "blue", 110, 1.8, on="시위를")]), legend=LEG_F, scale=FS, src=[1])
sc(2, weapon([], shots=[{"from": [0.82, 0.62], "to": [0.22, 0.6], "n": 1, "dur": 1.8, "kind": "arrow", "at": 0.05},
                        {"from": [0.18, 0.55], "to": [0.8, 0.62], "n": 4, "gap": 0.35, "dur": 1.5, "kind": "arrow", "on": "서너"}],
              title="석궁 1발 동안 장궁 3~4발", count={"text": "서너 발", "on": "서너"}), src=[1])
sc(1, FIELD(ENG_ALL() + [FR(FR_G, d=(1, 2, 2, 2, 2, 2, 1), run=70, at=0.2), red_a(GEN_BACK, on="물러서기", w=0.9)]), legend=LEG_F, scale=FS, src=[1])
sc(3, FIELD(ENG_ALL() + [FR(FR_K), FR(FR_G, d=(1, 1, 1, 1, 1))]), legend=LEG_F, scale=FS,
   clip=CLIP("프루아사르 『연대기』 · 요지 · 재구성", "저 [[무뢰배들을]]\n베어 버려라", on="무뢰배들을"), src=[6])
sc(2, ai("knights_trample", lower={"title": "제 편을 덮친 기사들"}), label=DRAMA, src=[1, 6])
sc(1, FIELD(ENG_ALL() + [FR(FR_K), clash("fr_g", 0.1, 0.8), swarm(VOLLEY1, "blue", 120, 1.8, on="화살이"), swarm(VOLLEY2, "blue", 120, 1.8, on="화살이")]), legend=LEG_F, scale=FS, sfx=FAR(0.3))
sc(2, FIELD(ENG_ALL() + [FR(FR_K), red_a(CH1, on="비탈을", w=1.2), LOCK("fr_k", on="알랑송")]), legend=LEG_F, scale=FS, src=[1])
sc(2, FIELD(ENG_ALL() + [PITS_Z(on="구덩이가", t="구덩이"), red_a(CH1, 0, 1.1), swarm(VOLLEY1, "blue", 110, 1.6, on="팔십"), badge("en_r", "약 80m", "#111", on="팔십", dy=-60)]), legend=LEG_F, scale=FS, src=[1])
sc(2, ai("horses_fall", lower={"title": "첫 돌격", "sub": "말이 먼저 쓰러졌다"}), label=DRAMA, src=[1])
sc(2, FIELD(ENG_ALL() + [PITS_Z(), clash("en_r", on="맞붙죠", size=0.9), mark("fr_k", "red", text="첫 돌격 실패", on="무너졌습니다")]), legend=LEG_F, scale=FS, src=[1])
sc(1, punch("그런데 멈추지 않았다"))
sc(2, FIELD(ENG_ALL() + [PITS_Z(), red_a(CH2, on="다음", w=1.1), red_a(CH3, on="그다음", w=1.1), badge("valley", "쓰러진 말이 길을 막다", "#111", on="막았습니다", dy=60)]), legend=LEG_F, scale=FS, src=[1])
sc(1, ai("night_charge", lower={"title": "밤까지 이어진 돌격"}), clock="밤", label=DRAMA, src=[1])
sc(2, FIELD(ENG_ALL() + [PITS_Z(), red_a(CH1, 0, 1.0), red_a(CH2, 0.2, 1.0), red_a(CH3, 0.4, 1.0)], tone="night", counters=[cnt(15, "번", "돌격 · 전해지는 이야기", on="열다섯")]),
   legend=LEG_F, scale=FS, src=[1, 9])
sc(2, FIELD(ENG_ALL() + [clash("en_r", on="밀렸습니다", size=1.0), badge("en_r", "웨일스 공 · 무릎까지", ENG_C, on="무릎을", dy=-60)], tone="night"), legend=LEG_F, scale=FS, src=[1])
sc(2, ai("windmill_king", lower={"title": "풍차 위의 왕", "sub": "에드워드 3세"}), label=DRAMA, src=[6])
sc(2, FIELD(ENG_ALL() + [LOCK("mill", 0, "풍차 · 에드워드 3세"), LOCK("en_r", 0)], tone="night"), legend=LEG_F, scale=FS,
   clip=CLIP("프루아사르 『연대기』 · 요지 · 재구성", "그 아이가 오늘 스스로\n[[박차를 얻게]] 두어라", on="박차를"), src=[6])
sc(2, FIELD(ENG_ALL() + [LOCK("en_r", 0), badge("en_r", "박차 = 기사의 상징", ENG_C, on="박차는", dy=-60)], tone="night"), legend=LEG_F, scale=FS)
sc(2, WIDEF(ENG_ALL() + [FR(FR_K), LOCK("croix", on="요한이었죠", text="보헤미아의 왕 요한")], tone="night"), legend=LEG_F, scale=WS, src=[10])
sc(2, ph("bohemia", pos="50% 45%", marks=[mk("보헤미아 왕 요한 · 50살 · 눈이 멂", 0.5, 0.12, "쉰")]), label=plabel("bohemia"), src=[10, 12])
sc(2, ai("blind_king", lower={"title": "말고삐를 묶고", "sub": "보헤미아의 왕 요한"}), label=DRAMA, src=[6])
sc(1, WIDEF(ENG_ALL() + [mark("croix", "red", text="묶인 채 발견", on="묶인")], tone="night"), legend=LEG_F, scale=WS, src=[6])
sc(2, WIDEF(ENG_ALL() + [unit("philip", "필리프 6세", "red", 0.1, pulse=True), badge("philip", "말 2번 · 턱에 화살", FRA_C, on="턱에", dy=60)], tone="night"), legend=LEG_F, scale=WS, src=[1])
sc(1, WIDEF(ENG_ALL() + [unit("philip", "필리프 6세", "red", 0), mark("philip", "red", text="오리플람 기수 쓰러짐", on="오리플람을")], tone="night"), legend=LEG_F, scale=WS, src=[1])
sc(1, AREA([red_a(PH_FLEE, on="떠납니다", w=1.1), LOCK("crecy", 0)], tone="night"), clock="자정", legend=LEG, scale="5 km", src=[1])
next_act()

# ===== 제6막 · 천오백사십이 대 사십 =====
MID.append(nid())
sc(3, WIDEF(ENG_ALL() + [red_a(LATE_FR, on="다가옵니다", w=1.0), blue_a(EN_HORSE, on="덮치죠", w=1.2)]), pauseBefore=0.5, chapter={"num": "제6막", "title": "천오백사십이 대 사십"},
   date="1346. 8. 27", clock="아침", legend=LEG_F, scale=WS, sfx=SW(0), src=[1])
sc(2, ai("heralds", lower={"date": "1346년 8월 27일", "title": "문장관들", "sub": "방패와 겉옷의 문장으로"}), label=DRAMA, src=[1])
sc(2, FIELD(ENG_ALL() + [PITS_Z()], counters=[cnt(1542, "명", "프랑스 귀족 기사 주검", on="천오백사십이"), cnt(2200, "벌", "문장 겉옷 · 넘게", on="이천이백")]), legend=LEG_F, scale=FS, src=[1])
sc(2, doc("주검 속의 이름들", ["왕 1명 · 보헤미아의 요한", "공작 1명", "백작 10명 · 알랑송 백작 포함"], "기사도의 꽃", "research.md [1] 요지"), src=[1])
sc(2, WIDEF(ENG_ALL() + [ring("valley", 0.6, "이름 없이 쓰러진 보병·석궁병", "#ffd400", on="이름")]), legend=LEG_F, scale=WS, src=[1])
sc(1, FIELD(ENG_ALL() + [badge("mill", "잉글랜드는?", "#111", on="잉글랜드는", dy=-60)]), legend=LEG_F, scale=FS)
sc(3, cmp("프랑스 귀족", "1,542명", "잉글랜드 전사", "40명", "red", "blue"), src=[1])
sc(2, ph("counting", pos="50% 40%", marks=[mk("프랑스 기사도의 꽃이 꺾였다", 0.5, 0.12, "꽃이")]), label=plabel("counting"), src=[7])
sc(2, black("씁쓸한 장면", "몸값 대신 칼"), src=[6])
sc(3, FIELD(ENG_ALL() + [PITS_Z()]), legend=LEG_F, scale=FS,
   clip=CLIP("프루아사르 『연대기』 · 요지 · 재구성", "사로잡고 싶었던 귀족들이\n[[칼에 쓰러져]] 왕이 언짢아했다", on="언짢아했다고"), src=[6])
sc(1, CHAN([blue_a(TO_CALAIS, on="칼레로", w=1.1), LOCK("calais", on="칼레로")]), legend=LEG, scale="100 km", src=[1])
sc(2, CHAN([LOCK("calais", 0), ring("calais", 12, "포위", "#ffd400", 0.1)], counters=[cnt(11, "달", "칼레 포위", on="열한"), cnt(200, "년", "잉글랜드 땅으로", on="이백")]),
   date="1346. 9. 4", legend=LEG, scale="100 km", src=[1, 3])
sc(1, ph("blackprince", pos="50% 30%", kb="out"), label=plabel("blackprince"))
sc(2, ai("feathers", lower={"title": "세 개의 흰 깃털", "sub": "웨일스 공의 상징"}), label=DRAMA, src=[11])
sc(1, text("전설인가 사실인가", "yellow", "깃털 이야기는 학자마다 의견이 갈린다"), src=[11])
next_act()

# ===== 제7막 · 답 =====
sc(2, m("europe", "field", FBASE() + ENG_ALL() + [FR(FR_K)], flight=["europe", "channel", "somme", "field"], flightDur=3.0, tilt=12, demSea=True),
   pauseBefore=0.5, chapter={"num": "제7막", "title": "답"}, date="1346", clock="", legend=LEG_F, scale=FS, sfx=SW(0))
sc(1, text("답은 세 가지", "yellow"))
sc(3, FIELD(ENG_ALL() + [badge("crecy", "막힌 오른쪽", ENG_C, 0.2, 60), badge("wadicourt", "막힌 왼쪽", ENG_C, 0.4, -60), ring("valley", 0.4, "싸울 땅을 골랐다", "#ffd400", on="첫째")]), legend=LEG_F, scale=FS, src=[1])
sc(3, FIELD(ENG_ALL() + [FR(FR_G, d=(1, 2, 2, 2, 2, 2, 1), run=70, at=0.5), swarm(VOLLEY1, "blue", 110, 1.6, on="장궁병을"), badge("fr_g", "방패 없음", FRA_C, on="방패를", dy=60)]), legend=LEG_F, scale=FS, src=[1])
sc(2, WIDEF(ENG_ALL() + [red_a(CH1, on="셋째", w=0.9), red_a(CH2, 0.4, 0.9), red_a(CH3, 0.6, 0.9), badge("fr_k", "멈추라고 말할 사람이 없다", FRA_C, on="멈추라고", dy=60)]), legend=LEG_F, scale=WS, src=[1])
sc(1, FIELD(ENG_ALL() + [PITS_Z()], counters=[cnt(10, "번 넘게", "같은 실수", on="열 번")]), legend=LEG_F, scale=FS, src=[9])
sc(2, punch("겁이 아니라 제각각"))
sc(2, black("장궁이 기사의 시대를 끝냈다?", "언덕을 지킨 건 말에서 내린 기사들"), src=[1])
sc(2, ranks([3, 4, 4, 4, 3], title="궁수 + 말에서 내린 기사 = 한 팀",
            labels=[{"text": "궁수", "x": 0.2, "y": 0.42}, {"text": "걸어서 싸우는 기사", "x": 0.5, "y": 0.36}, {"text": "궁수", "x": 0.8, "y": 0.42}]))
sc(3, ph("froissart", pos="50% 60%", kb="out", marks=[mk("장 프루아사르 · 싸움 때 9살 남짓", 0.5, 0.12, "프루아사르인데요")]), label=plabel("froissart"), src=[7, 13])
sc(1, text("기록마다 다른 장면", "yellow", "돌격 횟수 · 박차 이야기"), src=[1, 7])
sc(2, FIELD(ENG_ALL() + [PITS_Z()], counters=[cnt(1542, "명", "쓰러진 프랑스 귀족", on="천오백사십이"), cnt(40, "명", "잉글랜드 · 점호", on="수십")]), legend=LEG_F, scale=FS, src=[1])
sc(2, weapon([{"kind": "cannon", "x": 0.32, "y": 0.64, "w": 520, "label": "초기 화약 무기", "sub": "크레시에서 쇠 포탄 출토", "at": 0.1}],
              shots=[{"from": 0, "to": [0.82, 0.6], "n": 1, "dur": 1.6, "kind": "shell", "on": "포탄도"}], title="싸움터에서 나온 쇠 포탄", bg="blueprint"), src=[1])
sc(1, punch("지도를 넓혀 보면"))
sc(3, globe([3.3, 50.8], [1.88, 50.25], [[3.27, 50.83], [-3.93, 56.09], [8.64, 47.11], [1.88, 50.25]],
            [{"ll": [3.27, 50.83], "text": "쿠르트레 · 1302", "on": "쿠르트레에서는"}, {"ll": [-3.93, 56.09], "text": "배넉번 · 1314", "on": "배넉번에서는"},
             {"ll": [8.64, 47.11], "text": "모르가르텐 · 1315", "on": "모르가르텐에서는"}, {"ll": [1.88, 50.25], "text": "크레시 · 1346", "on": "크레시에서"}],
            on="쿠르트레에서는", dur=5.0, zoom={"to": 2.0, "at": 0.1, "dur": 1.6}), src=[1])
sc(1, EUR([ring("courtrai", 25, "1302", "#ffd400", 0), ring("bannock", 25, "1314", "#ffd400", 0.1), ring("morgarten", 25, "1315", "#ffd400", 0.2), ring("crecy", 25, "1346", "#ffd400", 0.3), badge("france_c", "걸어서 싸운 사람들의 승리", ENG_C, on="반세기도", dy=60)]), legend=LEG, scale="200 km")
sc(1, ph("bohemia", pos="50% 55%", kb="out", marks=[mk("보헤미아 왕이 쓰러진 자리", 0.5, 0.12, "십자가가")]), label=plabel("bohemia"), date="오늘날", src=[12])
sc(2, globe([1.88, 50.25], [2.14, 50.46], [[1.88, 50.25], [2.14, 50.46]],
            [{"ll": [1.88, 50.25], "text": "크레시 · 1346"}, {"ll": [2.14, 50.46], "text": "아쟁쿠르 · 1415", "on": "아쟁쿠르의"}], on="아쟁쿠르의", dur=3.6, zoom={"to": 3.0, "at": 0.1, "dur": 1.6}), date="1415")
sc(1, {"type": "endcard", "title": "크레시 언덕에 쓰러진 모든 이들을 기억하며", "q": pin("bohemia")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))


# ===== 재연 그림 — 실사풍 시네마틱 재연 (지도사 표준 4-5항 · Cloudflare FLUX 무료 엔진) =====
RE = "Cinematic photorealistic historical reenactment, 1346 AD northern France, rolling green and golden farmland of Picardy and Normandy, late summer, natural film color, 35mm documentary still, "
NOFLAG = ", no flags, no banners, no pennants, no crosses or emblems on any cloth"
ENK = "mid 14th century English men-at-arms in mail and plate armour standing on foot with swords and pole-axes, plain surcoats without symbols"
ENA = "mid 14th century English longbowmen in simple linen and wool clothes with steel caps, tall yew longbows"
FRK = "mid 14th century French mounted knights in mail and plate armour with great helms on heavy warhorses, plain caparisons without symbols"
GEN = "mid 14th century Genoese crossbowmen in padded jackets and kettle hats carrying heavy crossbows"
END = ", people seen from behind or at a distance, faces not identifiable, no blood, no gore, no modern national flags, no text, no letters, no captions, no logos, no readable symbols, no religious figures depicted."
AI = {
    "sun_after_rain": RE + "evening after a thunderstorm, low golden sun breaking through dark clouds over a long gentle grassy ridge, a line of " + ENA + " on the crest in silhouette, wet fields below, seen from a distance" + NOFLAG + END,
    "arrow_storm": RE + "evening, a dense volley of thousands of arrows arcing high through the sky over a shallow green valley toward a mass of " + FRK + " climbing a slope, seen from the side at a great distance" + NOFLAG + END,
    "longbow_line": RE + "a long line of " + ENA + " drawing their bows on a hillside, seen from behind them, with ranks of " + ENK + " in the middle distance" + NOFLAG + END,
    "sluys_battle": RE + "1340, a medieval sea battle, many wooden cog ships locked together with grappling lines in a grey estuary, archers shooting from the castles of the ships, seen from a great distance" + NOFLAG + END,
    "longbow_close": RE + "close view from behind of an archer drawing a very tall yew longbow to his ear, a few arrows stuck point-down in the grass in front of him, blurred field behind" + END,
    "dismounted_knights": RE + ENK + " forming a solid line on foot on a hillside, their horses led away behind them by grooms, archers on both flanks, seen from far behind" + NOFLAG + END,
    "landing": RE + "July 1346, hundreds of wooden cog ships anchored off a wide sandy beach in Normandy, soldiers and horses wading ashore through the shallow water, seen from a high distance" + NOFLAG + END,
    "chevauchee": RE + "summer countryside with columns of smoke rising from several distant villages, groups of mounted soldiers riding across golden wheat fields, seen from a hilltop far away" + NOFLAG + END,
    "blanchetaque": RE + "dawn at low tide, a wide shallow tidal river with a chalky bottom, " + ENA + " wading waist-deep and shooting, mounted men-at-arms pushing through the water toward " + GEN + " on the far bank, seen from a great distance" + NOFLAG + END,
    "edward_ride": RE + "a king in armour and a plain blue mantle on horseback at the head of a long marching army, looking toward a low ridge with a wooden windmill on the horizon, seen from behind" + NOFLAG + END,
    "crecy_ridge": RE + "a long gentle ridge rising above a shallow green valley, wheat fields and small copses, a wooden post windmill on the crest, a small village with a church at one end, seen from a distance" + END,
    "archers_wheat": RE + ENA + " kneeling and hiding in a field of ripe golden wheat and at the edge of a small wood on a hillside, seen from behind" + NOFLAG + END,
    "march_column": RE + "a very long disorderly column of " + FRK + " and foot soldiers crowding along a narrow dusty road between hedges and fields, seen from a high distance" + NOFLAG + END,
    "genoese_march": RE + GEN + " marching tired along a dusty road under the afternoon sun, seen from behind" + NOFLAG + END,
    "pavise_wagon": RE + "large plain wooden pavise shields stacked on ox-drawn supply wagons stuck far behind a marching army on a road, seen from a distance" + NOFLAG + END,
    "storm": RE + "a sudden summer thunderstorm with heavy rain and dark clouds sweeping over a shallow valley where two armies face each other on opposite slopes, seen from a great distance" + NOFLAG + END,
    "knights_trample": RE + "confusion in a valley, " + FRK + " riding through a crowd of retreating " + GEN + ", under a sky full of arrows, seen from far away" + NOFLAG + END,
    "horses_fall": RE + "evening, the first wave of " + FRK + " breaking up on a muddy grassy slope, horses stumbling and falling, arrows in the air, seen from a high distance, no blood" + NOFLAG + END,
    "night_charge": RE + "night, moonlight and a few torches, another wave of " + FRK + " climbing a dark slope littered with fallen horses toward a line of soldiers on the crest, seen from far away, no blood" + NOFLAG + END,
    "windmill_king": RE + "dusk, a king in armour standing beside a wooden post windmill on a hilltop looking down at a distant battle, a kneeling messenger beside him, seen from behind" + NOFLAG + END,
    "blind_king": RE + "dusk, an old king in armour on horseback riding into battle between two knights whose horses are tied to his by the reins, seen from behind at a distance" + NOFLAG + END,
    "heralds": RE + "early morning mist after a battle, a few heralds in plain tabards walking across a quiet trampled field collecting broken shields and cloth surcoats into a cart, seen from a distance, no bodies visible" + NOFLAG + END,
    "feathers": RE + "close up of three white ostrich feathers lying on dark velvet cloth beside an old steel helmet, candlelight" + END,
    # 썸네일 배경: 2026-11-28 사용자 지시 — 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright daylight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Crecy 1346. Seen from a high aerial angle: a long line of English longbowmen on a green ridge shooting a huge volley of arrows that fills the sky, French armoured knights on warhorses charging up the grassy slope below and falling, golden wheat fields, a wooden windmill on the ridge. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags, no flags or banners with crosses.",
    "thumb_bg2": "Epic historical war illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: medieval English longbowmen in the foreground seen from behind drawing tall yew bows, a sky full of arrows, French knights on warhorses charging up a green slope toward them. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags, no flags or banners with crosses.",
    "thumb_bg3": "Epic historical war illustration, bright late afternoon light, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: an old blind king in shining armour on a warhorse charging into battle between two knights whose horses are tied to his with reins, green battlefield, arrows in the sky. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags, no flags or banners with crosses.",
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
# target_sec: 승현 eleven_v3 실측(EP15 7,509자 = 18:45 → 초당 약 6.7자) → 미리보기 실측으로 갱신
board = {"title": "멈추지 못한 기사들: 크레시 전투", "subtitle": "평민 궁수들 앞에서 프랑스 기사들이 밤까지 무너진 날 · 1346년",
         "lang": "ko", "sub_max": 16, "sub_ideal": 13, "sub_noperiod": True, "voice": "0mlAtfsvMzFpppUuNWkV", "tts_model": "eleven_v3", "tempo": 1.0, "max_pause": 0.65,
         "look": "archive", "sub_style": "dark", "map_tone": "day", "card_max": 0.25,
         "tts_mode": "act", "style": 2, "sfx_policy": "doc", "bgm_rel_db": -24, "sync_limit": 0.5,
         "target_sec": round(chars / 6.7), "midrolls": MID, "land": LAND, "places": P, "views": V, "music": music, "ai_images": AI, "scenes": S}
(HERE / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
types = collections.Counter(s["visual"]["type"] for s in S)
CARD = {"text", "black", "document", "compare", "bars", "checklist", "reasons", "punch", "quotes"}
print("scenes", len(S), "chars", chars, "target", board["target_sec"], "mid", MID, "chap", [sid(i) for i in chap],
      "ai", len(AI), "pins", len(PINS), dict(types))
print("map %.0f%% · card %.0f%%" % (100 * types["map"] / len(S), 100 * sum(types[k] for k in CARD) / len(S)))
