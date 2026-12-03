# EP10 (한국어 《격전의 세계사》) 야르무크 전투 (636) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식(look archive · sub_style dark · map_tone day · date/legend/scale · clip · 지도 60%↑ · 글자 카드 25%↓)
#       + DocuKit(research.md · src · globe · punch · counters · ring) + 승현 eleven_v3 · tempo 1.0 · max_pause 0.65 + 롱폼·후킹·말투 표준
# 막 번호: Act 1 = 콜드 오프닝(0~60초), Act 2~7 = 본편 → 장면 "act" 1~7 = act1.mp3~act7.mp3
# 전장: 야르무크 고원(하우란) — 근접 지도의 전열·진영·기병 위치는 모식(추정). 전열은 실제 12~13km를 약 7km로 줄여 그림(화면 세로 범위 안에 들게)
#       루카드 협곡·야르무크강 선과 아인 다카르 다리 위치는 개략(추정)
# EP09 교훈: 화면 세로 범위 = span×0.5625×cos(위도) — 항목은 뷰 세로 범위 가운데 70% 안에 · 근접 지도 장면마다 scale · 콜드 오프닝 60초 안팎
# 색: 동로마군 빨강 · 이슬람군 파랑 · 페르시아 주황
# 재연 그림은 실사풍 시네마틱 재연(지도사 표준 4-5항) — 얼굴이 알아보이지 않게, 글자 없음, 피 표현 없음, 종교 인물 묘사 없음

# 자막 표기(숫자) ← 낭독 문장(단어) — 긴 것부터 (사용자 지시: 자막 숫자는 숫자로)
SUBS_EP = [
    ("육백삼십육년 팔월 이십일", "636년 8월 20일"), ("육백삼십육년 팔월 십오일", "636년 8월 15일"), ("육백삼십육년 오월", "636년 5월"), ("육백삼십육년", "636년"),
    ("육백이십칠년", "627년"), ("육백삼십사년", "634년"), ("육백삼십년", "630년"), ("육백십사년", "614년"), ("육백십년", "610년"), ("육백이년", "602년"),
    ("칠만에서 십이만", "7만에서 12만"), ("만 오천에서 사만", "1만 5천에서 4만"), ("이십만", "20만"), ("이만 사천", "2만 4천"), ("십사만", "14만"), ("팔만", "8만"),
    ("사천 명", "4천 명"), ("약 육천", "약 6천"), ("약 팔천", "약 8천"), ("약 사백", "약 400"), ("그 사백", "그 400"), ("기병 오백", "기병 500"),
    ("여덟 배", "8배"), ("아홉 년", "9년"), ("사백여 년", "400여 년"), ("사백 년", "400년"), ("이십육 년", "26년"), ("이십 년", "20년"), ("십 년", "10년"),
    ("오 년", "5년"), ("석 달", "3달"), ("이백 미터", "200m"), ("십이 킬로미터", "12km"), ("구월", "9월"),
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



# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-03)
PH = {
    "hayton": ("File:Hayton BNF886 9v.jpg", "야르무크 전투 · 14세기 카탈루냐 필사본 삽화 (프랑스 국립도서관 · 갑옷은 그린 시대의 것)", ("14세기 필사본", "야르무크 전투")),
    "coin": ("File:Heraclius with sons.jpg", "헤라클레이오스 황제와 두 아들 · 솔리두스 금화 (콘스탄티노폴리스 · 639~641)", ("헤라클레이오스", "금화")),
    "yarmouk": ("File:Yarmouk River from Israel 1.jpg", "오늘날의 야르무크강 골짜기", ("야르무크강", "오늘날")),
    "himma": ("File:Z Yarmouk River Himma JO.JPG", "오늘날의 야르무크강 · 요르단 쪽에서 본 모습", ("야르무크강", "오늘날")),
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
    # --- 제국 ---
    "antioch": [36.16, 36.2, "안티오키아 · 황제의 본영"], "homs": [36.72, 34.73, "홈스"], "damascus": [36.29, 33.51, "다마스쿠스"],
    "jerusalem": [35.23, 31.78, "예루살렘"], "ajnadayn": [34.95, 31.72, "아즈나다인 · 634"], "pella": [35.61, 32.45, "펠라 · 635"],
    "bosra": [36.48, 32.52, "보스라"], "jabiya": [35.97, 32.96, "자비야"], "hira": [44.43, 31.89, "히라"], "medina": [39.61, 24.47, "메디나"],
    "ctesiphon": [44.58, 33.09, "크테시폰 · 페르시아 서울"], "nineveh": [43.15, 36.36, "니네베 · 627"], "qadisiyya": [44.25, 31.6, "카디시야 · 636. 11"],
    "alex": [29.92, 31.2, "알렉산드리아"], "desert": [39.6, 32.4, "시리아 사막"], "yarmouk": [35.95, 32.81, "야르무크 고원"],
    "galilee": [35.58, 32.82, "갈릴리 호수"], "syria_c": [37.6, 34.4, "시리아"], "persia_c": [47.0, 34.0, "페르시아"], "byz_c": [32.0, 38.6, "동로마"],
    "arabia_c": [43.0, 26.0, "아라비아"], "egypt_c": [29.5, 27.0, "이집트"], "iraq_c": [44.0, 32.6, "이라크"],
    # --- 전장 (모식) ---
    "bridge": [35.885, 32.858, "아인 다카르 다리 (추정)"], "ravine": [35.835, 32.815, "루카드 협곡"], "yar_r": [35.97, 32.75, "야르무크강"],
    "byz_camp": [35.88, 32.835, "동로마 진영"], "mus_camp": [36.04, 32.81, "이슬람군 진영"],
    "byz_left": [35.94, 32.835, "동로마 왼쪽"], "byz_right": [35.94, 32.78, "동로마 오른쪽"], "byz_center": [35.94, 32.808, "동로마 가운데"],
    "mus_right": [35.99, 32.835, "이슬람군 오른쪽"], "mus_left": [35.99, 32.78, "이슬람군 왼쪽"], "mus_center": [35.99, 32.808, "이슬람군 가운데"],
    "mobile": [36.02, 32.808, "기동 예비대"], "byz_cav": [35.92, 32.826, "동로마 기병"], "north_exit": [35.96, 32.862, "북쪽 길"],
}
V = {
    "empire": {"center": [38.5, 33.5], "span": 28.0}, "arabia": {"center": [40.0, 27.5], "span": 24.0}, "desert": {"center": [40.3, 32.3], "span": 12.0},
    "levant": {"center": [36.3, 34.5], "span": 11.0}, "south": {"center": [35.6, 32.6], "span": 6.0},
    "hauran": {"center": [35.95, 32.85], "span": 1.0}, "field": {"center": [35.93, 32.8], "span": 0.4},
}
LAND = {"home": ["760", "400", "376", "422", "275"], "foreign": ["792", "818", "368", "682", "196", "364", "300", "414", "434", "729", "887"]}

BYZ_C = "#c9242c"
MUS_C = "#1f5fbf"
PER_C = "#d08a2a"

# --- 강·협곡 — 2026-12-04 yarmouk_zoom 지형 래스터에서 실제 골짜기를 읽어 고침 (예전 선은 지형과 어긋남) ---
ALLAN = [[35.9189, 32.7971], [35.9156, 32.7801], [35.9091, 32.7631], [35.8993, 32.7376]]  # 알란 협곡 (지형 래스터에서 읽음)
RUQ = [[35.8944, 32.8622], [35.883, 32.8565], [35.8634, 32.848], [35.8536, 32.8339], [35.8487, 32.8226], [35.8307, 32.8112], [35.8111, 32.7971], [35.7882, 32.7857], [35.7751, 32.7688], [35.7653, 32.7518], [35.7621, 32.7461]]
YAR = [[36.0267, 32.7574], [36.0136, 32.7546], [35.9875, 32.7489], [35.9614, 32.7433], [35.9287, 32.739], [35.9009, 32.7333], [35.8699, 32.737], [35.8438, 32.7399], [35.8078, 32.7503], [35.7719, 32.7475], [35.7392, 32.7291], [35.7, 32.7121]]
JORDAN = [[35.62, 33.2], [35.6, 32.9], [35.57, 32.71], [35.56, 32.4], [35.55, 31.8]]
EUPH = [[38.0, 37.0], [38.5, 36.0], [40.0, 35.3], [41.0, 34.4], [43.0, 33.5], [44.3, 32.3], [46.0, 31.0]]
TIGRIS = [[42.5, 37.0], [43.15, 36.36], [43.6, 35.0], [44.3, 33.5], [44.58, 33.09], [46.0, 32.0]]
GALZ = [[35.52, 32.73], [35.65, 32.72], [35.65, 32.88], [35.57, 32.9], [35.52, 32.82], [35.52, 32.73]]
RIVER = lambda path, at=0, on=None, color="#5aa0d8": dict({"k": "line", "path": path, "color": color, "glow": bool(on)}, **({"on": on} if on else {"at": at}))

# --- 영역 (개략) ---
BYZZ = [[26.5, 40.6], [27.0, 37.0], [30.0, 36.4], [33.5, 36.2], [35.8, 36.6], [35.9, 35.2], [35.6, 33.8], [34.9, 32.3], [34.3, 31.3], [32.3, 31.2], [29.0, 30.9], [25.0, 31.6],
        [25.0, 22.0], [32.5, 22.0], [34.0, 24.5], [33.6, 27.6], [34.9, 29.5], [36.6, 30.6], [38.5, 32.5], [39.2, 34.5], [38.5, 36.0], [40.5, 37.0], [41.5, 39.5],
        [40.5, 40.6], [36.0, 41.3], [30.0, 41.0], [26.5, 40.6]]
LEVZ = [[35.8, 36.6], [38.5, 36.0], [39.2, 34.5], [38.5, 32.5], [36.6, 30.6], [34.9, 29.5], [34.3, 31.3], [34.9, 32.3], [35.6, 33.8], [35.9, 35.2], [35.8, 36.6]]
PERZ = [[40.5, 37.0], [42.5, 37.5], [44.5, 39.5], [48.5, 39.5], [52.0, 37.0], [52.0, 30.0], [50.0, 29.5], [48.0, 30.0], [46.5, 30.5], [44.5, 31.5], [42.0, 33.0],
        [40.5, 34.5], [39.2, 35.0], [40.5, 37.0]]
ARZ = [[35.0, 28.5], [37.5, 30.8], [39.5, 32.0], [42.0, 31.5], [46.5, 30.0], [48.5, 28.5], [50.0, 26.0], [51.0, 24.0], [47.0, 21.0], [40.5, 21.0], [38.0, 24.0], [36.5, 26.0], [35.0, 28.5]]

# --- 진군로 (개략) ---
PER_ADV = [[44.58, 33.09], [42.0, 34.8], [38.5, 35.5], [36.6, 34.5], [36.29, 33.51], [35.6, 32.4], [35.23, 31.78]]
PER_EG = [[35.23, 31.78], [33.0, 31.0], [29.92, 31.2]]
HER = [[40.6, 38.6], [41.8, 38.0], [42.8, 37.2], [43.15, 36.36]]
AR_N = [[39.61, 24.47], [38.6, 28.0], [37.0, 30.8], [36.0, 31.7]]
AR_E = [[39.61, 24.47], [42.6, 28.0], [44.43, 31.89]]
KH = [[44.43, 31.89], [43.6, 32.5], [42.0, 32.45], [40.3, 32.7], [38.6, 33.3], [37.3, 33.4], [36.48, 32.52]]
RETREAT = [[36.72, 34.73], [36.5, 34.1], [36.29, 33.51], [36.1, 33.2], [35.97, 32.96], [35.99, 32.83]]
BYZ_MARCH = [[36.16, 36.2], [36.6, 35.3], [36.72, 34.73], [36.4, 34.0], [36.29, 33.51], [36.05, 33.1], [35.93, 32.85]]
DAMA_RT = [[35.97, 32.96], [36.1, 33.2], [36.29, 33.51]]
AMR_EG = [[34.6, 31.4], [32.5, 31.0], [29.92, 31.2]]

# --- 전장 전열·화살표 (모식 · 남북 전열, 동로마는 서쪽에서 동쪽을, 이슬람군은 동쪽에서 서쪽을 봄 · 이슬람군 오른쪽 = 북쪽) ---
# phalanx face: 경로가 남→북이면 face 1 = 동쪽(화면 오른쪽) · face -1 = 서쪽(화면 왼쪽)
BYZ_P = [[35.94, 32.775], [35.94, 32.842]]
MUS_P = [[35.99, 32.775], [35.99, 32.842]]
MUS_L = [[35.99, 32.775], [35.99, 32.803]]
ATK_R = [[35.946, 32.833], [35.968, 32.835], [35.984, 32.836]]
ATK_C = [[35.946, 32.808], [35.984, 32.808]]
MOB_R = [[36.02, 32.808], [36.014, 32.83], [35.996, 32.85], [35.962, 32.852]]
FWD_C = [[35.99, 32.808], [35.972, 32.808]]
FWD_L = [[35.99, 32.785], [35.972, 32.785]]
IKR = [[35.99, 32.795], [35.955, 32.795]]
ENVOY = [[35.946, 32.812], [35.984, 32.812]]
DIRAR = [[36.025, 32.85], [36.0, 32.866], [35.95, 32.87], [35.91, 32.866], [35.889, 32.86]]
CAV_AROUND = [[36.02, 32.835], [35.996, 32.86], [35.956, 32.864], [35.93, 32.848]]
CAV_FLEE = [[35.92, 32.83], [35.928, 32.852], [35.942, 32.868]]
SOUTH_ESC = [[35.86, 32.80], [35.82, 32.775], [35.785, 32.745]]
BACK_L = [[36.04, 32.79], [35.995, 32.785]]
CONV = [[[36.0, 32.78], [36.018, 32.8]], [[36.0, 32.84], [36.018, 32.815]], [[36.05, 32.775], [36.025, 32.8]], [[36.05, 32.845], [36.025, 32.815]]]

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


def BYZ(path=BYZ_P, run=0, on=None, at=0, **kw):
    d = {"k": "phalanx", "path": path, "depth": [6, 7, 8, 8, 8, 7, 6], "face": 1, "px": 4, "color": "red", "at": at}
    if run:
        d.update(run=run, **({"runOn": on} if on else {"runAt": at + 0.2}))
    d.update(kw)
    return d


def MUS(path=MUS_P, run=0, on=None, at=0, **kw):
    d = {"k": "phalanx", "path": path, "depth": [3, 4, 4, 4, 4, 3], "face": -1, "px": 4, "color": "blue", "at": at}
    if run:
        d.update(run=run, **({"runOn": on} if on else {"runAt": at + 0.2}))
    d.update(kw)
    return d


FBASE = lambda: [RIVER(RUQ), RIVER(YAR), RIVER(ALLAN)]
FIELD = lambda items, tilt=14, **kw: m("field", "field", FBASE() + items, tilt=tilt, **kw)
HAU = lambda items, tilt=10, **kw: m("hauran", "hauran", [RIVER(RUQ), RIVER(YAR), RIVER(JORDAN), zone(GALZ, None, 0, color="#5aa0d8")] + items, tilt=tilt, **kw)
LEVR = lambda: [RIVER(JORDAN), RIVER(EUPH), zone(GALZ, None, 0, color="#5aa0d8")]
LEV = lambda items, tilt=8, **kw: m("levant", "levant", LEVR() + items, tilt=tilt, **kw)
SOU = lambda items, tilt=8, **kw: m("south", "south", LEVR() + items, tilt=tilt, **kw)
EMP = lambda items, tilt=6, **kw: m("empire", "empire", [RIVER(EUPH), RIVER(TIGRIS)] + items, tilt=tilt, **kw)
ARB = lambda items, tilt=6, **kw: m("arabia", "arabia", [RIVER(EUPH), RIVER(TIGRIS)] + items, tilt=tilt, **kw)
DES = lambda items, tilt=6, **kw: m("desert", "desert", [RIVER(EUPH), RIVER(JORDAN)] + items, tilt=tilt, **kw)
ZB = lambda at=0, text=None, on=None: zone(BYZZ, text, at, on, color=BYZ_C)
ZP = lambda at=0, text=None, on=None: zone(PERZ, text, at, on, color=PER_C)
ZA = lambda at=0, text=None, on=None: zone(ARZ, text, at, on, color=MUS_C)
LEG = [{"icon": "enemy", "text": "동로마군", "color": BYZ_C}, {"icon": "ally", "text": "이슬람군", "color": MUS_C}]
LEG_E = LEG + [{"icon": "enemy", "text": "페르시아", "color": PER_C}]
LEG_R = LEG + [{"icon": "line", "text": "강 · 협곡", "color": "#5aa0d8"}]
FSCALE = "2 km"
QUESTION = "엿새 동안 밀어붙인\n제국 군대는 왜\n퇴로 없는 협곡 끝에 섰을까"

# ===== 제1막 · 콜드 오프닝 (0~10초 사건 직격 → 모순 3단 → X 반전 → 중앙 질문 카드 → 타이틀) =====
sc(2, m("empire", "field", FBASE() + [BYZ(at=0.4), LOCK("bridge", on="돌다리에", text="단 하나의 다리"), unit("bridge", "낯선 기병", "blue", 2.6, pulse=True)],
        flight=["empire", "levant", "hauran", "field"], flightDur=5.0, hud=True, tilt=14),
   date="636. 8. 20", legend=LEG_R, scale=FSCALE,
   hook={"hud": [HUD("636년 8월 20일", "새벽 · 야르무크 고원", "오늘날 시리아 남쪽", on="야르무크")]}, sfx=SW(0) + PING(2.6), src=[1, 2])
sc(1, ai("bridge_dawn"), label=DRAMA, src=[1, 2])
sc(1, ranks([3] * 10, [8] * 16, title="이슬람군 대 동로마 대군", labels=[{"text": "동로마 대군", "x": 0.5, "y": 0.45, "color": "red", "on": "가장 강한"}]),
   hook={"hud": [HUD("최강", "그 무렵 세상에서", "가장 강한 군대 가운데 하나", color="#FF3B30", on="가장 강한")]}, src=[5])
sc(1, EMP([ZB(), ZP(), red_a(HER, on="아홉", w=1.2), LOCK("nineveh", on="아홉")]), legend=LEG_E, scale="500 km",
   hook={"hud": [HUD("627", "니네베", "페르시아를 무릎 꿇린 황제", color="#FF3B30", on="아홉")]}, src=[8])
sc(2, cmp("동로마군 · 아랍 기록", "20만", "이슬람군 · 아랍 기록", "2만 4천", "red", "blue"),
   hook={"hud": [HUD("8배 넘게", "기록대로라면", "발라두리의 숫자", color="#FF3B30", on="여덟 배")]}, src=[3])
sc(1, FIELD([BYZ(run=40, on="치고"), MUS()]), legend=LEG_R, scale=FSCALE,
   hook={"hud": [HUD("4일", "앞선 나흘 동안", "먼저 공격한 쪽 · 동로마군", color="#FF3B30", on="나흘")]}, src=[1])
sc(2, black("몇 배의 대군을 꺾은 기적?", "숫자는 비슷했을 수도 있다"), hook={"neg": {"text": "몇 배의 대군", "on": "몇 배의", "xOn": "비슷했다고"}}, src=[1, 2])
sc(1, FIELD([BYZ(), MUS(), LOCK("bridge", 0, "다리")]), legend=LEG_R, scale=FSCALE, hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "퇴로를 끊었다", "sub": "야르무크 전투 · 636년", "at": 0, "q": pin("hayton")}, flash=True)
next_act()

# ===== 제2막 · 지친 승리자 =====
sc(2, EMP([ZB(0.1, "동로마"), ZP(0.1, "페르시아"), clash("syria_c", on="마지막 판", size=1.1)]),
   chapter={"num": "제2막", "title": "지친 승리자"}, date="602", legend=LEG_E, scale="500 km", sfx=SW(0), src=[5])
sc(2, EMP([ZB(), ZP(), per_a(PER_ADV, on="시리아와", w=1.3), per_a(PER_EG, on="이집트까지", w=1.2), LOCK("jerusalem", on="예루살렘")]), src=[5, 6])
sc(2, text("성 십자가를 빼앗기다", "yellow", "614년 · 예루살렘"), date="614", src=[6])
sc(1, ph("coin", pos="50% 40%", marks=[mk("헤라클레이오스", 0.5, 0.1, "헤라클레이오스였습니다")]), label=plabel("coin"), date="610", src=[7])
sc(3, black("교회의 금과 은까지 녹이다", "십자가를 반드시 되찾는다"), src=[6, 8])
sc(1, EMP([ZB(), ZP(), red_a(HER, on="쳐들어갑니다", w=1.4)]), date="627", src=[8])
sc(1, ai("nineveh_battle", lower={"date": "627년 겨울", "title": "니네베 근처", "sub": "무너지는 페르시아군"}), label=DRAMA, src=[8])
sc(1, EMP([ZB(), ZP(), LOCK("ctesiphon", on="쫓겨나고", text="크테시폰 · 왕이 쫓겨나다"), badge("ctesiphon", "평화", "#111", on="평화가", dy=60)]), src=[1, 5])
sc(2, ai("cross_return", lower={"date": "630년 봄", "title": "예루살렘", "sub": "되찾은 십자가를 들고"}), label=DRAMA, date="630", src=[9])
sc(2, SOU([LOCK("jerusalem", 0.1, "예루살렘 · 승리의 해"), zone(LEVZ, "다시 찾은 시리아", on="예전처럼", color=BYZ_C)]), legend=LEG, scale="100 km")
sc(2, EMP([ZB(), ZP(), badge("syria_c", "사람도 돈도 바닥", BYZ_C, on="바닥났거든요", dy=-70), badge("persia_c", "사람도 돈도 바닥", PER_C, on="바닥났거든요", dy=-70)],
          counters=[cnt(26, "년", "두 제국의 전쟁", on="이십육", fmt="0")]), legend=LEG_E, scale="500 km", src=[5])
sc(1, text("결승선에서 함께 주저앉은 두 선수", "yellow", "26년 전쟁의 끝"))
sc(1, ARB([ZB(), ZP(), ZA(on="아라비아", text="아라비아")]), legend=LEG_E, scale="500 km", src=[10])
sc(2, ARB([ZB(), ZP(), ZA(), LOCK("medina", on="아부", text="메디나 · 첫 칼리파 아부 바크르")]))
sc(2, ARB([ZB(), ZP(), ZA(), blue_a(AR_E, on="이라크", w=1.2), blue_a(AR_N, on="시리아였죠", w=1.2)]))
sc(2, ai("khalid_rider", lower={"date": "7세기", "title": "할리드 이븐 알왈리드", "sub": "신의 칼"}), label=DRAMA, src=[10])
sc(2, DES([LOCK("hira", on="명령이", text="히라 · 할리드"), dash_b(KH, on="시리아로")]), date="634", legend=LEG, scale="200 km", src=[10])
sc(1, DES([LOCK("hira", 0, "히라"), ring("desert", 180, "물 없는 사막", "#ffd400", on="사막이")]), src=[10, 11])
sc(2, ai("desert_camels", lower={"date": "634년", "title": "시리아 사막", "sub": "물을 채운 낙타 떼"}), label=DRAMA, src=[11])
sc(1, text("걸어 다니는 물통", "yellow", "낙타 배 속의 물"), src=[11])
sc(1, DES([blue_a(KH, on="가로지른", w=1.3), LOCK("bosra", on="불쑥")]), src=[4, 10])
sc(2, SOU([LOCK("ajnadayn", on="아즈나다인에서"), clash("ajnadayn", on="무너지고요", size=0.8), LOCK("damascus", on="다마스쿠스가", text="다마스쿠스 · 634. 9")]),
   legend=LEG, scale="100 km", src=[1])
sc(3, LEV([zone(LEVZ, None, 0, color=BYZ_C), badge("syria_c", "페르시아가 10년 넘게 차지한 땅", PER_C, on="십 년", dy=-70),
           badge("damascus", "다시 자리 잡은 지 몇 년", BYZ_C, on="몇 년밖에", dy=60)]), legend=LEG_E, scale="200 km", src=[1, 5])
sc(1, SOU([LOCK("pella", on="펠라"), clash("pella", on="지죠", size=0.8)]), date="635", legend=LEG, scale="100 km", src=[4])
sc(1, LEV([dash_b([[36.29, 33.51], [36.5, 34.1], [36.72, 34.73]], on="홈스까지"), LOCK("homs", on="홈스까지")]), date="636", legend=LEG, scale="200 km", src=[1, 4])
sc(1, ph("coin", pos="50% 40%", kb="out", marks=[mk("결심하는 황제", 0.5, 0.1, "결심합니다")]), label=plabel("coin"))
sc(2, LEV([LOCK("antioch", on="부족쯤이야", text="안티오키아"), badge("antioch", "사막의 부족쯤이야", BYZ_C, on="부족쯤이야", dy=60)]), legend=LEG, scale="200 km")
next_act()

# ===== 제3막 · 물러선 쪽이 고른 땅 =====
MID = []
sc(1, LEV([LOCK("antioch", on="안티오키아에", text="안티오키아 · 집결"), unit("antioch", "동로마 대군", "red", 0.4, pulse=True)]), pauseBefore=0.5,
   chapter={"num": "제3막", "title": "물러선 쪽이 고른 땅"}, date="636. 5", legend=LEG, scale="200 km", sfx=SW(0), src=[1])
sc(1, ai("antioch_muster", lower={"date": "636년 5월", "title": "안티오키아", "sub": "말도 풍습도 다른 대군"}), label=DRAMA, src=[1])
sc(2, LEV([unit("antioch", "동로마 대군", "red", 0), unit("jabiya", "가산 왕국 · 자발라", "red", 0.1), badge("jabiya", "기독교도 아랍인", BYZ_C, on="기독교도", dy=-70)]), src=[1])
sc(3, doc("동로마 지휘부", ["야전 지휘 · 아르메니아 출신 장군 바한", "바한 직속 · 아르메니아 병사", "함께 지휘 · 고위 관리 테오도로스"], "지휘", "research.md [1] 요지"), src=[1])
sc(3, EMP([ZB(), ZP(), dash_r(BYZ_MARCH, on="시리아를"), dash_p([[44.58, 33.09], [44.43, 31.89]], on="이라크를"), badge("persia_c", "어제의 원수", PER_C, on="원수와", dy=-70)]),
   legend=LEG_E, scale="500 km", src=[1])
sc(2, EMP([ZB(), ZP(), badge("ctesiphon", "제때 못 움직이다", PER_C, on="제때", dy=-70)]), src=[1, 12])
sc(3, LEV([unit("homs", "이슬람군", "blue", 0), unit("damascus", "이슬람군", "blue", 0), mark("homs", "blue", text="포로의 입", on="포로들에게서"),
           dash_b(RETREAT[2:], on="한곳에")]), legend=LEG, scale="200 km", src=[1])
sc(1, LEV([dash_b(RETREAT, on="물러납니다", ), LOCK("jabiya", on="남쪽으로", text="남쪽으로")]), src=[1])
sc(3, ai("tax_return", lower={"date": "636년", "title": "홈스", "sub": "받은 세금을 돌려주다"}), label=DRAMA, src=[1, 3])
sc(2, LEV([LOCK("homs", 0, "홈스")]), clip=CLIP("발라두리 『여러 나라의 정복』 · 홈스 사람들의 대답", "당신들의 다스림과 정의가\n[[예전의 억압보다 훨씬 낫다]]", on="당신들의"), src=[3])
sc(2, black("이긴 쪽의 기록", "다만 등 뒤를 적으로 만들지 않았다"), src=[3])
sc(1, SOU([dash_b(DAMA_RT[::-1], on="자비야를"), LOCK("jabiya", on="자비야를")]), legend=LEG, scale="100 km", src=[1])
sc(1, HAU([LOCK("yarmouk", on="고원이었습니다"), ring("yarmouk", 9, None, "#ffd400", on="고원이었습니다")]), legend=LEG_R, scale="10 km", src=[1])
sc(2, HAU([RIVER(RUQ, on="협곡으로", color="#7fc4ff"), RIVER(YAR, on="협곡으로", color="#7fc4ff"), LOCK("galilee", 0.1)]), legend=LEG_R, scale="10 km", src=[1])
sc(1, FIELD([RIVER(RUQ, on="루카드", color="#7fc4ff"), LOCK("ravine", on="루카드")], counters=[cnt(200, "m", "루카드 협곡 깊은 곳", on="이백", fmt="0")]), legend=LEG_R, scale=FSCALE, src=[1])
sc(1, HAU([RIVER(YAR, on="야르무크강이", color="#7fc4ff"), LOCK("yar_r", on="야르무크강이")]), legend=LEG_R, scale="10 km")
sc(2, FIELD([LOCK("bridge", on="아인"), ring("bridge", 0.6, "단 하나의 다리", "#ffd400", on="기억해")]), scale=FSCALE, sfx=PING(1.2), src=[1])
sc(1, ph("yarmouk", pos="50% 50%", marks=[mk("물과 풀이 넉넉한 땅", 0.5, 0.12, "넉넉해")]), label=plabel("yarmouk"), src=[1])
sc(2, ai("plateau_cavalry", lower={"date": "636년 여름", "title": "야르무크 고원", "sub": "말을 달리기 좋은 땅"}), label=DRAMA, src=[1, 2])
sc(2, FIELD([BYZ(on="진을", at=0.2), LOCK("byz_camp", on="진을"), badge("ravine", "협곡을 등지다", BYZ_C, on="등지고", dy=-60)]), legend=LEG_R, scale=FSCALE, src=[1])
sc(2, doc("지휘부의 변화", ["새 칼리파 우마르", "할리드 · 총사령관에서 물러남", "새 총사령관 · 아부 우바이다"], "교체", "research.md [1][2] 요지"), src=[1, 2])
sc(2, FIELD([BYZ(), MUS(on="할리드에게", at=0.1), mark("mus_center", "blue", text="전투 지휘 · 할리드", on="할리드에게")]), scale=FSCALE, src=[1])
sc(1, ai("envoys_tent", lower={"date": "636년 여름", "title": "협상", "sub": "한 달 가까이"}), label=DRAMA, src=[1])
sc(2, HAU([dash_b([[36.3, 32.45], [36.1, 32.7], [36.03, 32.8]], on="지원군"), dash_b([[36.4, 32.5], [36.2, 32.66], [36.04, 32.78]], on="조금씩"),
           dash_b([[36.45, 32.62], [36.2, 32.75], [36.05, 32.82]], on="끝없이")], counters=[cnt(6000, "명", "우마르의 지원군", on="육천")]), legend=LEG_R, scale="10 km", src=[1])
sc(2, FIELD([BYZ(), badge("byz_camp", "주도권 다툼", BYZ_C, on="주도권을", dy=-60)]), legend=LEG_R, scale=FSCALE, src=[1])
sc(1, black("교회의 가르침을 둘러싼 오랜 다툼", "찬밥 신세가 된 가산 아랍인"), src=[1])
sc(3, LEV([LOCK("antioch", on="안티오키아에", text="황제 · 안티오키아"), dash_r(BYZ_MARCH, 0.1), badge("antioch", "큰 싸움을 피하라", BYZ_C, on="피하라고", dy=60),
           LOCK("yarmouk", on="전장에", text="전장 · 야르무크")]), legend=LEG, scale="200 km", src=[1])
next_act()

# ===== 제4막 · 휘어도 끊어지지 않는 전열 =====
MID.append(nid())
sc(2, FIELD([BYZ(), MUS()], counters=[cnt(12, "km", "실제 전열 길이 (지도는 줄임)", on="십이", fmt="0")]), pauseBefore=0.5,
   chapter={"num": "제4막", "title": "휘어도 끊어지지 않는 전열"}, date="636. 8. 15", legend=LEG_R, scale=FSCALE, sfx=SW(0), src=[1])
sc(1, ai("duel_champions", lower={"date": "8월 15일", "title": "첫날", "sub": "일대일 겨루기"}), label=DRAMA, src=[1])
sc(2, black("개종한 동로마 장교?", "사실과 전설이 뒤섞인 기록"), src=[1])
sc(1, FIELD([BYZ(run=25, on="보병"), MUS(), clash("byz_center", on="떠봅니다", size=0.7)]), legend=LEG_R, scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(run=40, on="움직입니다"), MUS(), badge("mus_center", "새벽 기도", MUS_C, on="기도를", dy=-60)]), date="8. 16", legend=LEG_R, scale=FSCALE, src=[1])
sc(2, ai("dawn_attack", lower={"date": "8월 16일 새벽", "title": "둘째 날", "sub": "기도 시간을 노린 기습"}), label=DRAMA, sfx=FAR(0.3), src=[1])
sc(1, FIELD([BYZ(), MUS(), red_a(ATK_R, on="오른쪽", w=1.3), clash("mus_right", on="들이칩니다")]), legend=LEG_R, scale=FSCALE, src=[1])
sc(1, FIELD([BYZ(), MUS(), red_a(ATK_R, 0, 1.3), mark("mus_right", "blue", text="암르", on="암르가")]), scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(), MUS([[35.99, 32.803], [35.99, 32.842]]), MUS(MUS_L, run=-70, on="밀린"), clash("mus_left", on="왼쪽이었습니다")]), scale=FSCALE, src=[1])
sc(1, FIELD([BYZ(), MUS([[35.99, 32.803], [35.99, 32.842]]), dash_b([[35.995, 32.785], [36.035, 32.79]], on="물러나는데요"), LOCK("mus_camp", on="진영까지")]), scale=FSCALE, src=[1])
sc(2, ai("tent_poles", lower={"date": "8월 16일", "title": "진영의 여인들", "sub": "천막 기둥을 뽑아 들다"}), label=DRAMA, src=[1, 3])
sc(2, text("힌드", "yellow", "훗날 우마이야 왕조를 연 무아위야의 어머니"), src=[1, 3])
sc(1, FIELD([BYZ(), MUS([[35.99, 32.803], [35.99, 32.842]]), blue_a(BACK_L, on="다시", w=1.2)]), legend=LEG_R, scale=FSCALE)
sc(2, FIELD([BYZ(), MUS(), unit("mobile", "기동 예비대", "blue", 0.2, pulse=True), LOCK("mobile", on="기병 부대", text="날랜 기병")]), scale=FSCALE, src=[1, 2])
sc(2, text("기동 예비대", "yellow", "터질 것 같은 곳마다 달려가는 소방대"), src=[1])
sc(1, FIELD([BYZ(), MUS(), blue_a(MOB_R, on="옆구리를", w=1.4), clash("byz_left", on="옆구리를")]), scale=FSCALE, sfx=FAR(0.5), src=[1])
sc(1, FIELD([BYZ(), MUS(), badge("mus_center", "전열 회복", MUS_C, on="아침", dy=-60)]), scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(), MUS(), red_a(ATK_R, on="오른쪽으로", w=1.5)]), date="8. 17", legend=LEG_R, scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(), MUS(), red_a(ATK_R, 0, 1.5), blue_a(MOB_R, on="할리드의", w=1.4), badge("byz_left", "처음 자리로", BYZ_C, on="처음", dy=-60)]), scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(run=30, on="한꺼번에"), MUS(), red_a(ATK_R, on="오른쪽과", w=1.4), red_a(ATK_C, on="가운데를", w=1.4)]), date="8. 18", legend=LEG_R, scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(), MUS(), blue_a(MOB_R, on="오른쪽으로", w=1.4), blue_a(FWD_C, on="앞으로", w=1.0), blue_a(FWD_L, on="앞으로", w=1.0)]), scale=FSCALE, src=[1])
sc(1, FIELD([BYZ(), MUS(run=20, on="묶어"), badge("byz_center", "먼저 묶어 두기", MUS_C, on="묶어", dy=-60)]), scale=FSCALE, src=[1])
sc(2, ai("arrow_rain", lower={"date": "8월 18일", "title": "넷째 날", "sub": "말 탄 궁수들의 화살 비"}), label=DRAMA, src=[1])
sc(1, punch("눈을 잃은 날", "넷째 날 · 8월 18일"), src=[1])
sc(1, FIELD([BYZ(), MUS(), blue_a(IKR, on="뛰어듭니다", w=1.2), clash("byz_center", on="뛰어듭니다", size=0.8)],
            counters=[cnt(400, "기", "이크리마의 기병", on="사백", fmt="0")]), legend=LEG_R, scale=FSCALE, src=[1])
sc(2, ai("ikrima_charge", lower={"date": "8월 18일", "title": "이크리마의 돌격", "sub": "물러서는 아군을 지키다"}), label=DRAMA, src=[1])
sc(2, FIELD([BYZ(), MUS()], counters=[cnt(4, "일", "먼저 공격한 쪽 · 동로마군", on="나흘 내내", fmt="0")]), legend=LEG_R, scale=FSCALE, src=[1])
sc(3, FIELD([BYZ(), MUS(), badge("mus_center", "휘어도 끊어지지 않는다", MUS_C, on="휘어질지언정", dy=-60)]), scale=FSCALE)
next_act()

# ===== 제5막 · 닷새째 밤 =====
MID.append(nid())
sc(2, FIELD([BYZ(), MUS(), dash_r(ENVOY, on="사람이"), badge("byz_center", "휴전 제안", BYZ_C, on="휴전", dy=-60)]), pauseBefore=0.5,
   chapter={"num": "제5막", "title": "닷새째 밤"}, date="636. 8. 19", legend=LEG_R, scale=FSCALE, sfx=SW(0), src=[1, 2])
sc(1, ai("truce_envoy", lower={"date": "8월 19일", "title": "바한의 사자", "sub": "싸움을 잠시 멈추자"}), label=DRAMA, src=[1])
sc(2, cmp("아부 우바이다", "받아들일 생각도", "할리드", "거절", "blue", "blue"), src=[2])
sc(3, FIELD([BYZ(), MUS(), badge("mus_center", "겨우 버틴 쪽", MUS_C, on="겨우", dy=-60)]), legend=LEG_R, scale=FSCALE)
sc(2, black("지금 쉬게 해 주면", "저들이 다시 일어선다"))
sc(2, FIELD([BYZ(), MUS(), mark("mobile", "blue", text="할리드", on="다른 것이"), badge("byz_center", "하루 만에", "#111", on="하루 만에", dy=-60)]), scale=FSCALE)
sc(2, FIELD([BYZ(), MUS()] + [dash_b(c, on="한데") for c in CONV] + [unit("mobile", "기병 주먹", "blue", 0.2, pulse=True)],
            counters=[cnt(8000, "기", "하나로 모은 기병", on="팔천")]), scale=FSCALE, src=[1])
sc(1, FIELD([BYZ(), MUS(), unit("byz_cav", "동로마 기병", "red", 0.1), ring("byz_cav", 0.8, "떼어 놓기", "#ffd400", on="떼어")]), scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(), MUS(), unit("byz_cav", "동로마 기병 · 뒤에서 대기", "red", 0.1, pulse=True)]), scale=FSCALE, src=[1])
sc(1, text("칼집 속의 칼", "yellow", "엿새 동안 거의 쓰지 않은 동로마 기병"), src=[1])
sc(2, FIELD([BYZ(), MUS(), unit("byz_cav", "동로마 기병", "red", 0), dash_b([[36.0, 32.85], [35.96, 32.85], [35.93, 32.835]], on="떼어 내면"),
             badge("byz_center", "홀로 남는 보병", BYZ_C, on="홀로", dy=-60)]), scale=FSCALE)
sc(1, FIELD([BYZ(), MUS(), badge("north_exit", "길을 닫아라", "#111", on="길을", dy=-50)]), scale=FSCALE)
sc(1, FIELD([BYZ(), MUS(), unit("north_exit", "북쪽 길 · 기병", "blue", 0.2)]), scale=FSCALE, src=[1])
sc(3, FIELD([BYZ(), MUS(), RIVER(RUQ, on="루카드", color="#7fc4ff"), LOCK("bridge", on="다리입니다"), ring("bridge", 0.6, None, "#ffd400", on="다리입니다")]), scale=FSCALE, sfx=PING(1.0))
sc(1, ai("night_ride", lower={"date": "8월 19일 밤", "title": "디라르의 기병 500", "sub": "어둠 속으로"}), label=DRAMA, src=[1])
sc(1, FIELD([BYZ(), MUS(), dash_b(DIRAR, on="크게")], tone="night"), legend=LEG_R, scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(), MUS(), blue_a(DIRAR, 0, 1.1), LOCK("bridge", on="다리만", text="아인 다카르 다리")], tone="night"), scale=FSCALE)
sc(1, ai("bridge_dawn", kb="out", lower={"date": "8월 20일 새벽", "title": "아인 다카르 다리", "sub": "디라르의 손에"}), label=DRAMA, src=[1, 2])
sc(2, FIELD([BYZ(), MUS(), mark("bridge", "blue", text="디라르 · 500", at=0.1), badge("ravine", "뒷문이 잠기다", MUS_C, on="뒷문을", dy=-60)],
            counters=[cnt(500, "기", "디라르의 기병", at=0.1, fmt="0")]), scale=FSCALE, src=[1])
sc(1, FIELD([BYZ(), MUS(), mark("bridge", "blue", at=0), badge("byz_camp", "아직 모른다", BYZ_C, on="모릅니다", dy=-60)], tone="night"), scale=FSCALE)
sc(2, ai("byz_camp_night", lower={"date": "8월 19일 밤", "title": "동로마 진영", "sub": "내일 다시 밀어붙이면 된다"}), label=DRAMA)
sc(1, punch("덫의 마지막 문이 닫혔다"))
next_act()

# ===== 제6막 · 엿새째 =====
MID.append(nid())
sc(2, FIELD([BYZ(), MUS(), mark("bridge", "blue", at=0), unit("mobile", "기병 주먹", "blue", 0, pulse=True), blue_a(CAV_AROUND[:2], on="움직입니다", w=1.6)]), pauseBefore=0.5,
   chapter={"num": "제6막", "title": "엿새째"}, date="636. 8. 20", legend=LEG_R, scale=FSCALE, sfx=SW(0), src=[1, 12])
sc(1, FIELD([BYZ(), MUS(), mark("bridge", "blue", at=0), blue_a(CAV_AROUND, on="돌아", w=1.6)]), scale=FSCALE, src=[1])
sc(1, FIELD([BYZ(), MUS(), mark("bridge", "blue", at=0), blue_a(CAV_AROUND, 0, 1.6), unit("byz_cav", "동로마 기병", "red", 0), dash_r(CAV_FLEE, on="북쪽으로")]), scale=FSCALE, src=[1])
sc(2, ai("cavalry_clash", lower={"date": "8월 20일", "title": "바한의 무거운 기병", "sub": "다시 맞서려 하다"}), label=DRAMA, sfx=FAR(0.3), src=[1])
sc(1, FIELD([BYZ(), MUS(), mark("bridge", "blue", at=0), dash_r(CAV_FLEE, 0), blue_a(CAV_FLEE, on="몰아냅니다", w=1.3)]), scale=FSCALE, src=[1])
sc(2, black("왜 이렇게 쉽게 무너졌을까", "처음 받은 공격이 옆과 뒤에서"), src=[1])
sc(2, FIELD([BYZ(), MUS(), mark("bridge", "blue", at=0), badge("byz_center", "기병 없는 보병", BYZ_C, on="곁에는", dy=-60)]), scale=FSCALE, src=[1])
sc(1, FIELD([BYZ(), MUS(run=25, on="밀고"), mark("bridge", "blue", at=0), blue_a(CAV_AROUND[1:], on="들이칩니다", w=1.4)]), scale=FSCALE, src=[1])
sc(1, FIELD([BYZ(), MUS(run=25, at=0), mark("bridge", "blue", at=0), clash("byz_left", on="무너지는데요"), clash("byz_center", on="무너지는데요", size=0.8)]), scale=FSCALE, src=[1])
sc(1, FIELD([BYZ(run=-70, on="물러나기"), MUS(run=25, at=0), mark("bridge", "blue", at=0)]), scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(run=-70, at=0), MUS(run=25, at=0), RIVER(RUQ, on="루카드", color="#7fc4ff"), mark("bridge", "blue", text="적의 손", on="이미")]), scale=FSCALE, src=[1])
sc(2, ai("dust_storm", lower={"date": "8월 20일", "title": "모래바람", "sub": "얼굴을 천으로 감싸다"}), label=DRAMA, sfx=WINDS(0.2), src=[1, 12])
sc(2, doc("쇠사슬?", ["아랍 기록 · 도망치지 않으려 서로를 쇠사슬로 묶었다", "오늘날 해석 · 방패를 맞댄 단단한 대형"], "논쟁", "research.md [1][3] 요지"), src=[1, 3])
sc(1, FIELD([BYZ(run=-95, on="소용이"), MUS(run=45, at=0), mark("bridge", "blue", at=0)]), scale=FSCALE, src=[1])
sc(2, ai("ravine_edge", lower={"date": "8월 20일", "title": "루카드 협곡", "sub": "퇴로 없는 협곡 끝"}), label=DRAMA, src=[1])
sc(1, FIELD([BYZ(run=-95, at=0), MUS(run=45, at=0), mark("bridge", "blue", at=0), dash_r(SOUTH_ESC, on="빠져나간")]), scale=FSCALE, src=[1])
sc(1, black("테오도로스 전사", "야르무크 전장에서"), src=[1])
sc(2, SOU([dash_r(DAMA_RT, on="다마스쿠스 쪽으로"), mark("damascus", "red", text="바한?", on="달아나다")]), legend=LEG, scale="100 km", src=[1])
sc(1, SOU([blue_a(DAMA_RT, on="다시", w=1.2), LOCK("damascus", on="다시")]), src=[1])
sc(2, FIELD([BYZ(run=-95, at=0), MUS(run=45, at=0)], counters=[cnt(70000, "명", "아랍 기록 · 적게 잡은 수", on="칠만"), cnt(120000, "명", "아랍 기록 · 많게 잡은 수", on="십이만")]),
   legend=LEG_R, scale=FSCALE, src=[1, 3])
sc(1, FIELD([MUS(run=45, at=0)], counters=[cnt(4000, "명", "이슬람군 전사자 (전승)", on="사천")]), scale=FSCALE, src=[1])
sc(1, ai("plateau_memorial", lower={"date": "오늘날", "title": "야르무크 고원", "sub": "돌아가지 못한 병사들"}), label=DRAMA)
sc(2, LEV([LOCK("antioch", on="안티오키아의", text="안티오키아"), badge("antioch", "하늘의 벌", BYZ_C, on="하늘의", dy=60)]), legend=LEG, scale="200 km", src=[1])
sc(1, ai("heraclius_ship", lower={"date": "636년", "title": "떠나는 황제", "sub": "콘스탄티노폴리스로"}), label=DRAMA, src=[1, 3])
sc(2, LEV([zone(LEVZ, None, 0, color=BYZ_C), LOCK("antioch", 0, "안티오키아")]),
          clip=CLIP("발라두리 『여러 나라의 정복』 · 헤라클레이오스의 작별", "시리아여 평안하라\n[[적에게는 참으로 좋은 땅]]이로구나", on="시리아여"), src=[3])
sc(1, EMP([ZB(), zone(LEVZ, "다시 내준 땅", on="되찾은", color=MUS_C)]), legend=LEG_E, scale="500 km", src=[1])
sc(2, globe([36.2, 36.2], [29.0, 41.0], [[36.16, 36.2], [33.0, 36.4], [30.0, 37.5], [28.98, 41.01]],
            [{"ll": [36.16, 36.2], "text": "안티오키아"}, {"ll": [28.98, 41.01], "text": "콘스탄티노폴리스 · 641", "on": "콘스탄티노폴리스에서"}], on="밟지", dur=3.6), src=[7])
next_act()

# ===== 제7막 · 답 =====
sc(2, FIELD([BYZ(run=-95, at=0), MUS(run=45, at=0), mark("bridge", "blue", at=0)]), hook={"question": {"text": QUESTION, "on": "왜", "kicker": "■ 답 ■"}}, pauseBefore=0.5,
   chapter={"num": "제7막", "title": "답"}, legend=LEG_R, scale=FSCALE, sfx=SW(0))
sc(2, EMP([ZB(), ZP(), badge("syria_c", "지친 제국", BYZ_C, on="지쳐", dy=-70)], counters=[cnt(26, "년", "페르시아 전쟁", on="이십육", fmt="0")]), legend=LEG_E, scale="500 km", src=[5])
sc(2, LEV([dash_b(RETREAT, on="물러나면서도"), badge("homs", "세금 반환", MUS_C, on="세금을", dy=-70)]), legend=LEG, scale="200 km", src=[1, 3])
sc(1, HAU([LOCK("yarmouk", on="고원으로"), ring("yarmouk", 9, "기병의 땅", "#ffd400", on="고원으로")]), legend=LEG_R, scale="10 km", src=[1])
sc(2, FIELD([BYZ(at=0.2), MUS(at=0), badge("mus_camp", "고른 쪽", MUS_C, on="고른", dy=-60), badge("byz_camp", "들어온 쪽", BYZ_C, on="들어온", dy=-60)]), legend=LEG_R, scale=FSCALE)
sc(1, FIELD([BYZ(), MUS(), LOCK("bridge", on="다리 하나뿐", text="출구 · 다리 하나"), ring("bridge", 0.6, None, "#ffd400", on="다리 하나뿐")]), scale=FSCALE, src=[1])
sc(3, LEV([LOCK("antioch", on="안티오키아에", text="멀리 있는 황제"), unit("yarmouk", "여러 민족 · 다투는 지휘관", "red", 0.2)]), legend=LEG, scale="200 km", src=[1])
sc(3, FIELD([BYZ(), MUS(), blue_a(MOB_R, on="막아", w=1.4), unit("byz_cav", "기다리기만 한 기병", "red", 0.1, pulse=True)]), legend=LEG_R, scale=FSCALE, src=[1])
sc(2, FIELD([BYZ(), MUS(), dash_b(DIRAR, on="문을"), mark("bridge", "blue", text="밤사이 다리", on="다리를")], tone="night"), scale=FSCALE, src=[1, 2])
sc(2, ai("dust_storm", kb="out", lower={"date": "636년 8월 20일", "title": "땅과 날씨", "sub": "등 뒤의 협곡 · 얼굴로 부는 모래바람"}), label=DRAMA, src=[1, 12])
sc(2, punch("엿새째 하루가 아니었다", "물러날 때부터 시작된 계획"))
sc(3, doc("기록 속 동로마군", ["아랍 기록 · 20만", "동로마 쪽 테오파네스 · 14만"], "기록", "research.md [1][3] 요지"), src=[1, 3])
sc(3, doc("오늘날 학자들의 추정", ["동로마군 1만 5천~4만으로 보는 쪽이 많다", "이슬람군과 크게 다르지 않다", "8만이 넘었다고 보는 학자도"], "추정", "research.md [1] 요지"), src=[1, 2])
sc(1, EMP([ZB(), zone(LEVZ, "시리아를 잃다", on="시리아를", color=MUS_C)]), legend=LEG_E, scale="500 km", src=[1])
sc(2, ai("khalid_rider", kb="out", lower={"date": "636년 이후", "title": "할리드", "sub": "지휘에서 물러나다"}), label=DRAMA, src=[2])
sc(2, black("승리는 신이 준 것", "신의 칼은 조용히 물러났다"), src=[2])
sc(2, EMP([ZB(), ZP(), LOCK("qadisiyya", on="카디시야에서"), clash("qadisiyya", on="무너집니다", size=0.9)]), date="636. 11", legend=LEG_E, scale="500 km", src=[13])
sc(1, SOU([LOCK("jerusalem", on="예루살렘도"), zone(LEVZ, None, 0, color=MUS_C)]), legend=LEG, scale="100 km", src=[1])
sc(1, EMP([ZB(), zone(LEVZ, None, 0, color=MUS_C), blue_a(AMR_EG, on="이집트까지", w=1.3), LOCK("alex", on="이집트까지")]), legend=LEG_E, scale="500 km", src=[1])
sc(2, EMP([ZB(), ZP(), ZA(on="무너지고", text="칼리파국"), zone(LEVZ, None, on="줄어든", color=MUS_C)]), legend=LEG_E, scale="500 km", src=[5, 13])
sc(2, globe([35.95, 32.81], [42.5, 39.1], [[35.95, 32.81], [38.5, 36.5], [42.53, 39.14]],
            [{"ll": [35.95, 32.81], "text": "야르무크 · 636"}, {"ll": [42.53, 39.14], "text": "만지케르트 · 1071", "on": "만지케르트"}], on="동로마로", dur=3.6), src=[1])
sc(1, {"type": "endcard", "title": "야르무크 고원에 쓰러진 모든 이들을 기억하며", "q": pin("himma")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))

# ===== 재연 그림 — 실사풍 시네마틱 재연 (지도사 표준 4-5항 · Cloudflare FLUX 무료 엔진) =====
# ⚠️ EP05 교훈: "calm uncluttered darker area in the upper right" 문구는 검은 상자를 그리게 하므로 넣지 않음
RE = "Cinematic photorealistic historical reenactment, 636 AD, Byzantine Empire and early Arab Muslim armies in southern Syria, dry golden summer plateau, natural film color, 35mm documentary still, "
BYZS = "Byzantine Roman soldiers in iron helmets, mail and lamellar armor with large round shields and dark red banners"
ARABS = "7th century Arab warriors in simple mail and turbans with spears and swords, light cavalry on horses and camels, plain dark blue banners"
END = ", people seen from behind or at a distance, faces not identifiable, no blood, no gore, no text, no letters, no captions, no logos, no readable symbols, no religious figures depicted."
AI = {
    "bridge_dawn": RE + "dawn, a small group of " + ARABS + " on horseback standing on an old narrow Roman stone arch bridge over a deep rocky ravine, mist in the gorge, seen from a distance" + END,
    "nineveh_battle": RE + "winter battle near ancient ruins on a wide Mesopotamian plain, " + BYZS + " charging Persian Sasanian cavalry in heavy armor with orange banners, dust and cold light, seen from a high distance" + END,
    "cross_return": RE + "spring, a long solemn procession of Byzantine soldiers and clergy carrying a plain wooden reliquary toward the stone gate of Jerusalem, crowds along the road, seen from far away" + END,
    "khalid_rider": RE + "a lone Arab general in mail armor and turban riding a dark horse at the head of a cavalry column on a dusty desert plain, seen from behind" + END,
    "desert_camels": RE + "a long column of " + ARABS + " crossing an endless waterless desert of stone and sand under a blazing sun with a herd of camels, heat haze, seen from a high distance" + END,
    "antioch_muster": RE + "a vast multinational army camp outside an ancient walled city in a river valley, " + BYZS + " together with many different peoples, tents and horses to the horizon, seen from a hill far away" + END,
    "tax_return": RE + "inside an ancient Syrian city square, " + ARABS + " handing back bags of coins to townspeople in robes before leaving the city, seen from a distance" + END,
    "plateau_cavalry": RE + ARABS + " galloping across a wide open grassy plateau cut by a deep ravine, golden grass, wide sky, seen from a high distance" + END,
    "envoys_tent": RE + "a large tent between two armies on a plateau, envoys on horseback approaching under a truce, red banners on one side and blue banners on the other, seen from far away" + END,
    "duel_champions": RE + "two single champions on horseback dueling in the open ground between two vast army lines, red banners on one side and blue banners on the other, seen from a distance" + END,
    "dawn_attack": RE + "before dawn, dark blue sky, long lines of " + BYZS + " advancing across a plateau toward a camp, torches, seen from a high distance" + END,
    "tent_poles": RE + "women of an Arab army camp in long dark robes and head coverings holding up wooden tent poles blocking retreating warriors, tents half taken down, dust, seen from behind" + END,
    "arrow_rain": RE + "Byzantine horse archers shooting a dense rain of arrows into lines of Arab infantry with shields raised, sky full of arrows, seen from a distance" + END,
    "ikrima_charge": RE + "about four hundred " + ARABS + " charging on horseback into a wall of " + BYZS + " to cover a retreat, dust clouds, seen from a high distance" + END,
    "truce_envoy": RE + "a Byzantine envoy on a white horse with a small escort riding under a truce banner toward an Arab camp on a plateau, seen from a distance" + END,
    "night_ride": RE + "night, moonlight, a column of about five hundred " + ARABS + " riding silently along the rim of a deep ravine, seen from far away" + END,
    "byz_camp_night": RE + "night, a huge Byzantine army camp with hundreds of small campfires on a plateau above a dark ravine, soldiers resting, seen from a hill far away" + END,
    "cavalry_clash": RE + "heavy Byzantine armored cavalry with lances clashing with fast Arab cavalry on an open plain, dust everywhere, seen from a high distance" + END,
    "dust_storm": RE + "a sand-laden wind blowing across a battlefield plateau, " + BYZS + " with cloth wrapped over their faces leaning into the dust, seen from behind" + END,
    "ravine_edge": RE + "a broken army with red banners pressed against the edge of a deep rocky ravine, abandoned shields and spears on the ground, seen from a high distance" + END,
    "plateau_memorial": RE + "today, a quiet empty grassy plateau at sunset above a deep ravine and river valley, peaceful, no people" + END,
    "heraclius_ship": RE + "an emperor in a dark purple cloak standing at the stern of a wooden ship leaving a Mediterranean harbor, looking back toward the coast, seen from behind" + END,
    # 썸네일 배경: 2026-11-28 사용자 지시 — 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright sunny daytime, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Yarmouk 636 AD. Seen from a high aerial angle: a huge Byzantine army with red banners and round shields is pushed against the edge of a deep rocky canyon on a golden plateau, while Arab light cavalry with blue banners sweeps around behind it. An old stone arch bridge over the canyon is held by a few horsemen. No text, no letters, no logos, no watermark, no frame, no borders.",
    "thumb_bg2": "Epic historical war illustration, bright sunny daytime, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a small group of 7th century Arab horsemen with blue banners standing on an old narrow Roman stone bridge over a deep canyon, a gigantic Byzantine army with red banners spread across the plateau beyond. No text, no letters, no logos, no watermark, no frame, no borders.",
    "thumb_bg3": "Epic historical war illustration, bright sunny daytime, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: fast Arab cavalry with blue banners charging across a golden grassy plateau into the flank of a vast Byzantine infantry line with red banners and round shields, dust clouds, deep canyon in the background. No text, no letters, no logos, no watermark, no frame, no borders.",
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
board = {"title": "퇴로를 끊었다: 야르무크 전투", "subtitle": "엿새 동안 밀어붙인 제국이 협곡 끝에 선 이유 · 636년",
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
