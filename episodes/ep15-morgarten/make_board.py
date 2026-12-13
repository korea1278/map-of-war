# EP15 (한국어 《격전의 세계사》) 모르가르텐 전투 (1315) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식(look archive · sub_style dark · map_tone day · date/clock/legend/scale · clip · 지도 60%↑ · 글자 카드 25%↓)
#       + DocuKit(research.md · src · globe · punch · counters · ring) + 승현 eleven_v3 · tempo 1.0 · max_pause 0.65 + 롱폼·후킹·말투 표준
#       + 2026-12-10 자막 표준(한 번에 12~16자) → 보드 "sub_max": 16 · "sub_ideal": 13 (timeline.py split_phrase 숫자 덩어리 보호)
# 막 번호: Act 1 = 콜드 오프닝(0~60초), Act 2~7 = 본편 → 장면 "act" 1~7 = act1.mp3~act7.mp3
# 전장: 에게리 호수 남쪽 끝 ~ 셔르넨 ~ 자텔 — 세션에서 지도 서버(OSM·DEM)가 막혀 호수 윤곽은 길이 5.4km·너비 2km·중심 47.12/8.616으로 만든 근사치.
#       옛길·늪·매복 비탈·양군은 모식(개략). ⚠️ 미리보기 시트에서 morgarten_zoom 래스터와 호수 윤곽이 어긋나면 public/geo/morgarten_zoom.webp 픽셀을 읽어 고칠 것
#       (래스터 픽셀↔경위도는 public/geo/rasters.json의 실제 west/east/north/south와 메르카토르 y로 계산 — EP14 교훈)
# 색: 합스부르크군 빨강 · 서약 동지(골짜기)군 파랑
# 재연 그림은 실사풍 시네마틱 재연 — 얼굴이 알아보이지 않게, 글자 없음, 피 표현 없음, 오늘날 국기·흰 십자 깃발 없음

# 자막 표기(숫자) ← 낭독 문장(단어) — 긴 것부터 (사용자 지시: 자막 숫자는 숫자로)
SUBS_EP = [
    ("천삼백십오년 십일월 십오일", "1315년 11월 15일"), ("천삼백십사년 일월 육일", "1314년 1월 6일"), ("천삼백십육년 삼월", "1316년 3월"),
    ("천삼백십오년", "1315년"), ("천삼백십사년", "1314년"), ("천삼백십팔년", "1318년"), ("천삼백팔십육년", "1386년"), ("천삼백이년", "1302년"),
    ("천이백구십일년", "1291년"), ("천구백팔년", "1908년"), ("이천십오년", "2015년"), ("십이월 구일", "12월 9일"), ("십일월 십육일", "11월 16일"),
    ("십오일", "15일"), ("레오폴트 일세", "레오폴트 1세"), ("이천에서 삼천 명", "2천~3천 명"), ("삼천에서 사천", "3천~4천"), ("이만 명", "2만 명"),
    ("구천 명", "9천 명"), ("천오백 명", "1,500명"), ("육백 명", "600명"), ("오 킬로미터", "5km"), ("이 킬로미터", "2km"), ("이삼 미터", "2~3m"),
    ("스물다섯 살", "25살"), ("이십사 년 전", "24년 전"), ("십구 세기", "19세기"), ("사십 년", "40년"), ("칠십 년", "70년"), ("백오십 년", "150년"),
    ("백여 년", "100여 년"), ("백 년", "100년"), ("이삼십 년", "20~30년"), ("칠백 주년", "700주년"), ("십사 세기", "14세기"), ("십삼 년", "13년"),
    ("열 달", "10달"), ("열 번", "10번"), ("세 가지", "3가지"), ("두세 줄", "2~3줄"),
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


# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-13)
PH = {
    "tschachtlan": ("File:Bendicht Tschachtlan, Die Schlacht am Morgarten (c. 1470).jpg", "모르가르텐 전투 · 어릿광대 쿠오니 폰 슈토켄과 함께 · 차흐틀란 연대기 · 1470년 무렵", ("차흐틀란 연대기", "1470년 무렵")),
    "stumpf": ("File:Battle of Morgarten.jpg", "모르가르텐 전투 · 요하네스 슈툼프 『스위스 연대기』 목판화 · 1547년", ("슈툼프 연대기 목판화", "1547년")),
    "bataille": ("File:La bataille de Morgarten en 1315.jpg", "1315년 모르가르텐 전투 · 후대에 그린 그림", ("모르가르텐 전투", "후대 그림")),
    "rathaus": ("File:Morgarten Rathaus Schwyz.jpg", "슈비츠 시청 벽화의 모르가르텐 전투 · 페르디난트 바그너 · 1891년", ("슈비츠 시청 벽화", "1891년")),
    "plaque": ("File:Battle of Morgarten, plaque.jpg", "모르가르텐 전투 기념 명판", ("기념 명판", "오늘날")),
    "denkmal": ("File:2004-Morgarten-Denkmal.jpg", "호수 남쪽 끝 기슭의 모르가르텐 기념비 · 1908년", ("모르가르텐 기념비", "1908년 · 추크 쪽")),
    "kapelle": ("File:2004-Morgarten-Kapelle.jpg", "셔르넨의 전투 예배당 · 1501년 첫 기록 · 1603년 무렵 지금 모습", ("셔르넨 전투 예배당", "슈비츠 쪽")),
    "letzi": ("File:2004-Morgarten-Letziturm.jpg", "셔르넨의 렛치 탑 · 1322년 무렵 쌓은 길막이 벽의 탑", ("셔르넨 렛치 탑", "1322년 무렵")),
    "lake": ("File:Aerial image of Ägerisee (view from the east).jpg", "동쪽 하늘에서 본 에게리 호수", ("에게리 호수", "오늘날")),
    "map1315": ("File:Historische Karte CH 1315.png", "1315년 무렵 서약 동지와 합스부르크 · 마르코 차놀리 지도", ("1315년의 스위스", "역사 지도")),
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


# ===== 좌표 (경도, 위도) =====
P = {
    # --- 유럽 ---
    "vienna": [16.373, 48.208, "빈"], "munich": [11.576, 48.137, "뮌헨 · 바이에른"], "milan": [9.19, 45.464, "밀라노"], "konstanz": [9.175, 47.66, "콘스탄츠"],
    "habsburg": [8.190, 47.462, "합스부르크 성"], "gotthard": [8.567, 46.559, "고트하르트 고개"], "zurich": [8.541, 47.377, "취리히"], "basel": [7.588, 47.56, "바젤"],
    "swabia": [9.6, 48.3, "슈바벤"], "austria_c": [14.6, 47.7, "오스트리아"], "italy_c": [10.2, 45.3, "이탈리아"], "germany_c": [10.0, 49.3, "독일 땅"],
    "courtrai": [3.265, 50.828, "쿠르트레"], "bannock": [-3.93, 56.09, "배넉번"],
    # --- 내슈비츠 (중부 스위스) ---
    "zug": [8.516, 47.166, "추크"], "schwyz": [8.654, 47.021, "슈비츠"], "einsiedeln": [8.752, 47.127, "아인지델른 수도원"], "arth": [8.523, 47.063, "아르트"],
    "lucerne": [8.310, 47.050, "루체른"], "brunig": [8.139, 46.757, "브뤼니크 고개"], "altdorf": [8.644, 46.880, "알트도르프 · 우리"], "stans": [8.366, 46.958, "슈탄스 · 운터발덴"],
    "brunnen": [8.607, 46.996, "브루넨"], "sattel": [8.636, 47.082, "자텔"], "winterthur": [8.724, 47.500, "빈터투어"], "hunenberg": [8.425, 47.175, "휘넨베르크"],
    "sempach": [8.193, 47.135, "젬파흐"], "entlebuch": [8.064, 46.993, "엔틀레부흐"], "aegeri_c": [8.616, 47.12, "에게리 호수"],
    "uri_c": [8.62, 46.84, "우리"], "schwyz_c": [8.70, 47.03, "슈비츠"], "unter_c": [8.33, 46.92, "운터발덴"], "lake4": [8.45, 47.0, "피어발트슈테터 호수"],
    # --- 에게리 호수 근접 (모식 · 호수 윤곽·옛길·늪·매복 위치는 개략) ---
    "unteraegeri": [8.584, 47.137, "운터에게리"], "oberaegeri": [8.614, 47.137, "오버에게리"], "denkmal": [8.6420, 47.1055, "기념비 · 추크 설"],
    "schornen": [8.6435, 47.0935, "셔르넨 · 슈비츠 설"], "morg_alp": [8.6581, 47.1083, "모르가르텐 풀밭"], "figlen": [8.6530, 47.1010, "비탈과 숲"],
    "marsh": [8.6340, 47.0925, "늪과 웅덩이"], "block": [8.6412, 47.0978, "길을 막은 벽"], "col_head": [8.6421, 47.1000, "행렬 앞머리"],
    "col_mid": [8.6432, 47.1080, "행렬 한가운데"], "col_tail": [8.6440, 47.1155, "행렬 꼬리"], "ambush": [8.6510, 47.1060, "매복"],
    "flee": [8.6385, 47.1070, "호수로"], "leo": [8.6440, 47.1150, "레오폴트"],
}
V = {
    "europe": {"center": [10.6, 48.6], "span": 16.0}, "alps": {"center": [8.9, 47.0], "span": 6.5},
    "swiss": {"center": [8.45, 47.08], "span": 2.4}, "north": {"center": [8.62, 47.36], "span": 2.4}, "valley": {"center": [8.60, 47.10], "span": 0.30},
    "lake": {"center": [8.618, 47.112], "span": 0.16}, "field": {"center": [8.640, 47.104], "span": 0.085},
    "pass": {"center": [8.6405, 47.1015], "span": 0.05},
}
LAND = {"home": ["756"], "foreign": ["040", "276", "250", "380", "438"]}

HAB_C = "#c9242c"
SWI_C = "#1f5fbf"
LAKE_C = "#5aa0d8"


# --- 에게리 호수 (근사 윤곽: 북서 끝 운터에게리 → 남동 끝 모르가르텐, 길이 약 5.4km) ---
def _lake():
    a, b = (8.587, 47.1365), (8.6405, 47.1005)
    kx, ky = 75.8, 111.2
    dx, dy = (b[0] - a[0]) * kx, (b[1] - a[1]) * ky
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    half = lambda t: 0.25 + 1.0 * math.sin(math.pi * min(1, t * 1.05)) ** 0.8 * (1 - 0.45 * t)  # km — 북쪽이 넓고 남쪽 끝이 좁게
    pts_l, pts_r = [], []
    for k in range(0, 17):
        t = k / 16
        cx, cy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        w = max(0.12, half(t))
        pts_l.append([round(cx + nx * w / kx, 5), round(cy + ny * w / ky, 5)])
        pts_r.append([round(cx - nx * w / kx, 5), round(cy - ny * w / ky, 5)])
    return pts_l + pts_r[::-1] + [pts_l[0]]


LAKEZ = [[8.58959, 47.13777], [8.58908, 47.13678], [8.5938, 47.13415], [8.59517, 47.12954], [8.59663, 47.12943], [8.59715, 47.12721], [8.59534, 47.12662], [8.59457, 47.12505], [8.59251, 47.12434], [8.59225, 47.12283], [8.59792, 47.12125], [8.60393, 47.12113], [8.61302, 47.1181], [8.61792, 47.11558], [8.62341, 47.11477], [8.62401, 47.11307], [8.62495, 47.11301], [8.62487, 47.10781], [8.62659, 47.10595], [8.62925, 47.106], [8.63045, 47.10285], [8.63208, 47.10203], [8.63208, 47.10022], [8.63088, 47.10016], [8.63088, 47.09958], [8.6277, 47.09747], [8.62822, 47.09636], [8.6289, 47.09706], [8.63276, 47.09706], [8.63379, 47.09549], [8.63517, 47.0966], [8.63517, 47.09759], [8.63766, 47.09958], [8.64186, 47.10063], [8.64221, 47.10156], [8.64015, 47.10162], [8.63997, 47.10384], [8.64212, 47.10799], [8.64143, 47.10805], [8.64143, 47.10951], [8.64238, 47.11015], [8.64264, 47.11477], [8.63972, 47.11804], [8.63869, 47.11804], [8.63697, 47.11926], [8.63422, 47.12551], [8.63156, 47.12662], [8.62985, 47.12925], [8.6283, 47.13007], [8.61895, 47.13281], [8.61886, 47.13439], [8.61972, 47.13468], [8.61809, 47.13538], [8.61294, 47.13602], [8.61174, 47.1334], [8.6083, 47.13363], [8.60564, 47.13661], [8.60427, 47.13696], [8.59654, 47.13655], [8.58959, 47.13777]]  # 2026-12-13 morgarten_zoom.webp 평평한 호수면을 픽셀로 따라 그림 (rasters.json 실제 범위 · 메르카토르 y)
ROUTE = [[8.516, 47.166], [8.560, 47.150], [8.584, 47.141], [8.612, 47.1395], [8.623, 47.1355], [8.6315, 47.1305], [8.6350, 47.1260], [8.6380, 47.1200],
         [8.6425, 47.1170], [8.6442, 47.1110], [8.6435, 47.1050], [8.6418, 47.1010], [8.6385, 47.0970], [8.6430, 47.0935], [8.6400, 47.0870], [8.636, 47.082]]
ROUTE_N = ROUTE[:6]
ROUTE_S = ROUTE[5:]
MARSHZ = [[8.6305, 47.0985], [8.6345, 47.0955], [8.6380, 47.0958], [8.6400, 47.0925], [8.6370, 47.0895], [8.6310, 47.0905], [8.6275, 47.0950]]
SLOPEZ = [[8.6460, 47.1185], [8.6540, 47.1190], [8.6610, 47.1080], [8.6570, 47.0960], [8.6480, 47.0935], [8.6448, 47.1000], [8.6455, 47.1100]]
COL = [[8.6446, 47.1160], [8.6428, 47.0995]]          # 약 1.9km 행렬 (북→남, 호수 동쪽 기슭 옛길)
COL_N = [[8.6325, 47.1290], [8.6385, 47.1200]]        # 행진 중
SWISS = [[8.6505, 47.1140], [8.6495, 47.1000]]        # 비탈 위 매복 (서쪽=길을 봄)
ROCK1 = [[8.6490, 47.1080], [8.6445, 47.1075]]
ROCK2 = [[8.6492, 47.1030], [8.6435, 47.1028]]
ROCK3 = [[8.6495, 47.1120], [8.6448, 47.1115]]
CHARGE = [[8.6488, 47.1060], [8.6443, 47.1058]]
DROWN1 = [[8.6440, 47.1100], [8.6385, 47.1095]]
DROWN2 = [[8.6432, 47.1045], [8.6385, 47.1040]]
ESCAPE = [[8.6440, 47.1160], [8.6375, 47.1215], [8.6320, 47.1310], [8.6200, 47.1400]]
# --- 넓은 지도 경로 (개략) ---
GOTT = [[7.588, 47.56], [8.31, 47.05], [8.62, 46.95], [8.644, 46.88], [8.567, 46.559], [9.19, 45.464]]
LEO_MAIN = [[8.516, 47.166], [8.584, 47.141], [8.628, 47.126], [8.636, 47.082], [8.654, 47.021]]
D_ARTH = [[8.516, 47.166], [8.523, 47.063]]
D_LUZ = [[8.310, 47.050], [8.366, 46.958]]
D_BRUN = [[8.139, 46.757], [8.30, 46.88], [8.366, 46.958]]
D_ENT = [[8.064, 46.993], [8.25, 46.97], [8.366, 46.958]]
RAID = [[8.654, 47.021], [8.700, 47.075], [8.752, 47.127]]
LEO_FLEE = [[8.636, 47.11], [8.60, 47.17], [8.66, 47.35], [8.724, 47.50]]
STRASS_BACK = [[8.30, 46.88], [8.139, 46.757], [8.0, 46.70]]
SWABIA_IN = [[9.6, 48.3], [9.0, 47.7], [8.516, 47.166]]
VIENNA_W = [[16.373, 48.208], [12.5, 47.9], [9.6, 48.3]]
ZUG_JOIN = [[8.516, 47.166], [8.60, 47.08], [8.654, 47.021]]

SWX = lambda path, on=None, at=0, run=0, runOn=None, d=(3, 4, 4, 4, 3), face=-1, **kw: dict({"k": "phalanx", "path": path, "depth": list(d), "face": face, "px": 4, "color": "blue"},
                                                                                             **({"on": on} if on else {"at": at}), **({"run": run, **({"runOn": runOn} if runOn else {"runAt": at + 0.3})} if run else {}), **kw)
HAX = lambda path, on=None, at=0, run=0, face=1, d=(2, 2, 2, 2, 2, 2, 2), **kw: dict({"k": "phalanx", "path": path, "depth": list(d), "face": face, "px": 4, "color": "red"},
                                                                                     **({"on": on} if on else {"at": at}), **({"run": run, "runAt": at + 0.3} if run else {}), **kw)
LAKE = lambda: dict(zone(LAKEZ, None, 0, None, color=LAKE_C), op=0.85)
RD = lambda at=0, on=None, glow=False, path=None: dict(line(path or ROUTE, at, "#e0a040", on), glow=glow)
MARSH_Z = lambda at=0, on=None, t=None, op=0.45: dict(zone(MARSHZ, t, at, on, color="#7f6a4a"), op=op)
SLOPE_Z = lambda at=0, on=None, t=None, op=0.35: dict(zone(SLOPEZ, t, at, on, color="#3f7a3a"), op=op)
BASE = lambda: [LAKE(), MARSH_Z(), SLOPE_Z(), RD()]
VALLEY = lambda items, tilt=6, **kw: m("valley", "valley", [LAKE(), RD()] + items, tilt=tilt, **kw)
LAKEV = lambda items, tilt=8, **kw: m("lake", "lake", BASE() + items, tilt=tilt, **kw)
FIELD = lambda items, tilt=10, **kw: m("field", "field", BASE() + items, tilt=tilt, **kw)
PASS = lambda items, tilt=12, **kw: m("pass", "pass", BASE() + items, tilt=tilt, **kw)
SWISS_M = lambda items, tilt=0, **kw: m("swiss", "swiss", items, tilt=tilt, **kw)
NORTH_M = lambda items, tilt=0, **kw: m("north", "north", items, tilt=tilt, **kw)
ALPS = lambda items, tilt=0, **kw: m("alps", "alps", items, tilt=tilt, **kw)
EUR = lambda items, tilt=0, **kw: m("europe", "europe", items, tilt=tilt, **kw)
VALS = lambda at=0, on=None: [ring("schwyz_c", 9, "슈비츠", SWI_C, at, on), ring("uri_c", 11, "우리", SWI_C, at, on), ring("unter_c", 10, "운터발덴", SWI_C, at, on)]
LEG = [{"icon": "enemy", "text": "합스부르크군", "color": HAB_C}, {"icon": "ally", "text": "서약 동지 · 골짜기군", "color": SWI_C}]
LEG_F = LEG + [{"icon": "line", "text": "옛길 · 모식", "color": "#e0a040"}, {"icon": "line", "text": "호수 · 늪 · 개략", "color": LAKE_C}]
VS = "2 km"
LS = "1 km"
FS = "500 m"
PS = "200 m"
QUESTION = "산골 농민 1,500명은\n어떻게 기사단을\n호수와 비탈 사이에 가뒀을까"

# ===== 제1막 · 콜드 오프닝 (사건 직격 → 모순 3단 → X 반전 → 중앙 질문 카드 → 타이틀) =====
sc(1, m("europe", "field", BASE() + [HAX(COL, at=1.6), SWX(SWISS, at=2.0), LOCK("aegeri_c", 2.6, "에게리 호수 · 남쪽 끝")],
        flight=["europe", "swiss", "lake", "field"], flightDur=5.0, hud=True, tilt=12, demSea=True),
   date="1315. 11. 15", clock="아침", legend=LEG_F, scale=FS,
   hook={"hud": [HUD("1315년 11월 15일", "아침 · 에게리 호숫가", "알프스 기슭", on="에게리")]}, sfx=SW(0) + PING(2.6), src=[1, 3])
sc(1, ai("column_lake"), label=DRAMA, src=[1])
sc(2, FIELD([HAX(COL), SWX(SWISS), swarm(ROCK1, "blue", 70, 1.6, on="돌덩이와"), swarm(ROCK2, "blue", 70, 1.6, on="돌덩이와"), clash("col_mid", on="엉켜", size=0.9)]),
   legend=LEG_F, scale=FS, sfx=FAR(0.3), src=[1])
sc(1, punch("그런데 이상한 점"))
sc(1, ranks([9, 10, 11, 11, 10, 9], vs=[4, 5, 5, 5, 5, 4], title="합스부르크 대 산골 농민",
            labels=[{"text": "합스부르크 기사단", "x": 0.25, "y": 0.42}, {"text": "골짜기 농민", "x": 0.75, "y": 0.42}]),
   hook={"hud": [HUD("합스부르크", "유럽의 명문가", "기사단", color="#FF3B30", on="합스부르크의")]}, src=[1])
sc(1, ai("valley_men", lower={"date": "1315년", "title": "골짜기의 농민들", "sub": "말도 갑옷도 변변치 않은"}), label=DRAMA, src=[1])
sc(2, FIELD([HAX(COL), SWX(SWISS)], counters=[cnt(20000, "명", "연대기 속 공작의 군대", on="이만"), cnt(1500, "명", "농민 쪽 · 많이 잡아도", on="천오백")]),
   legend=LEG_F, scale=FS, hook={"hud": [HUD("20,000 대 1,500", "연대기의 숫자", "학자들은 부풀린 숫자로 봄", color="#FF3B30", on="천오백")]}, src=[1, 5])
sc(2, black("용감한 정면 승부?", "한 번도 정면으로 맞서지 않았다"), hook={"neg": {"text": "용감한 정면 승부", "on": "정면", "xOn": "않았습니다"}}, src=[1, 2])
sc(2, ph("tschachtlan", pos="50% 30%", marks=[mk("공작의 어릿광대", 0.5, 0.12, "어릿광대는")]), label=plabel("tschachtlan"), src=[1])
sc(1, FIELD([HAX(COL), SWX(SWISS), LOCK("col_mid", 0, "호수와 비탈 사이")]), legend=LEG_F, scale=FS, hook={"question": {"text": QUESTION, "at": 0.02}}, src=[1])
sc(1, {"type": "titlecard", "title": "호수와 비탈 사이", "sub": "모르가르텐 전투 · 1315년", "at": 0, "q": pin("stumpf")}, flash=True)
next_act()

# ===== 제2막 · 세 골짜기의 맹세 =====
sc(1, globe([-3.93, 56.09], [8.64, 47.11], [[-3.93, 56.09], [2.5, 51.0], [8.64, 47.11]],
            [{"ll": [-3.93, 56.09], "text": "배넉번 · 1314"}, {"ll": [8.64, 47.11], "text": "모르가르텐 · 1315", "on": "배넉번을"}], on="배넉번을", dur=3.6, zoom={"to": 2.4, "at": 0.1, "dur": 1.6}),
   pauseBefore=0.5, chapter={"num": "제2막", "title": "세 골짜기의 맹세"}, date="1315", sfx=SW(0), src=[1])
sc(1, ALPS([LOCK("aegeri_c", on="알프스", text="알프스 한가운데")]), legend=LEG, scale="100 km")
sc(2, SWISS_M(VALS(on="우리와") + [LOCK("lake4", 0.2, "큰 호수")]), legend=LEG, scale="20 km", src=[1])
sc(1, ai("alpine_pasture", lower={"title": "세 골짜기", "sub": "소와 양을 키우던 땅"}), label=DRAMA)
sc(1, SWISS_M(VALS() + [LOCK("gotthard", on="고개", text="고트하르트 고개")]), legend=LEG, scale="20 km", src=[1])
sc(2, ALPS([line(GOTT, on="가장", color="#ffd400"), LOCK("gotthard", 0.2), LOCK("milan", on="이탈리아로", text="이탈리아"), badge("gotthard", "통행료", "#111", on="통행료를", dy=60)]),
   legend=LEG, scale="100 km", src=[1])
sc(2, EUR([line(GOTT, 0, "#ffd400"), LOCK("habsburg", on="합스부르크였습니다", text="합스부르크 성"), red_a([[8.19, 47.46], [12.0, 48.0], [16.373, 48.208]], on="오스트리아까지", w=1.0), LOCK("vienna", on="오스트리아까지", text="빈 · 오스트리아")]),
   legend=LEG, scale="100 km", src=[1])
sc(1, ph("map1315", pos="50% 50%", marks=[mk("서약 동지와 합스부르크 · 1315년 무렵", 0.5, 0.12, "불안했습니다")]), label=plabel("map1315"), src=[1])
sc(2, SWISS_M(VALS() + [badge("schwyz_c", "서로 돕는다", SWI_C, on="맹세를", dy=-60)]), date="1291", legend=LEG, scale="20 km", src=[1])
sc(1, doc("1291년 세 골짜기의 맹세", ["누가 쳐들어오면 함께 막는다", "바깥에서 온 재판관은 받지 않는다", "우리 일은 우리가 정한다"], "맹세", "research.md [1] 요지 · 재구성"), src=[1])
sc(2, SWISS_M(VALS() + [LOCK("einsiedeln", on="아인지델른이라는")]), legend=LEG, scale="20 km", src=[1, 3])
sc(1, ai("forest_clearing", lower={"title": "숲을 베어 낸 목동들", "sub": "새 목초지"}), label=DRAMA, src=[1])
sc(2, SWISS_M(VALS() + [LOCK("einsiedeln", 0), badge("einsiedeln", "여기도 우리 땅", "#111", on="여기도", dy=60), ring("einsiedeln", 6, None, "#ffd400", on="경계를")]), legend=LEG, scale="20 km", src=[3])
sc(1, SWISS_M(VALS() + [LOCK("einsiedeln", 0), LOCK("habsburg", on="보호자인", text="보호자 · 합스부르크")]), legend=LEG, scale="20 km")
sc(2, ALPS([LOCK("konstanz", on="콘스탄츠의", text="콘스탄츠 주교"), red_a([[9.175, 47.66], [8.7, 47.1]], on="파문해", w=0.9), badge("aegeri_c", "파문", HAB_C, on="파문해", dy=60)]), legend=LEG, scale="100 km", src=[1])
sc(2, SWISS_M(VALS() + [blue_a(RAID, on="덮쳤거든요", w=1.1), LOCK("einsiedeln", 0)]), date="1314. 1. 6", clock="밤", legend=LEG, scale="20 km", src=[1])
sc(2, ai("abbey_raid", lower={"date": "1314년 1월 6일 밤", "title": "아인지델른 습격", "sub": "베르너 슈타우파허"}), label=DRAMA, src=[1])
sc(2, black("교회도 왕도 두렵지 않다", "골짜기 사람들의 속마음"))
sc(2, EUR([LOCK("munich", on="바이에른의", text="바이에른의 루트비히"), LOCK("vienna", on="프리드리히가", text="합스부르크의 프리드리히"), badge("germany_c", "왕이 둘", "#111", on="서로", dy=-60)]), date="1314", legend=LEG, scale="200 km", src=[1, 3])
sc(1, EUR([LOCK("munich", 0, "루트비히"), blue_a([[8.6, 47.0], [11.4, 48.0]], on="루트비히", w=1.0), LOCK("vienna", 0, "프리드리히")]), legend=LEG, scale="200 km", src=[1])
sc(2, SWISS_M(VALS() + [badge("schwyz_c", "법 밖의 무리", HAB_C, on="법", dy=-60)]), legend=LEG, scale="20 km", src=[3])
sc(1, EUR([LOCK("vienna", 0, "오스트리아"), red_a(VIENNA_W, on="공작", w=1.0), badge("austria_c", "레오폴트 1세", HAB_C, on="공작", dy=60)]), legend=LEG, scale="200 km", src=[1])
sc(2, ai("young_duke", lower={"title": "오스트리아 공작 레오폴트 1세", "sub": "스물다섯 살"}), label=DRAMA)
sc(2, EUR([LOCK("vienna", 0, "오스트리아"), red_a(VIENNA_W, 0, 1.0), badge("swabia", "산골 촌놈들 버릇을 고쳐 놓겠다", HAB_C, on="버릇을", dy=60)]), legend=LEG, scale="200 km")
next_act()

# ===== 제3막 · 공작의 계획 =====
MID = []
sc(2, ALPS([red_a(SWABIA_IN, 0.2, 1.2), LOCK("swabia", 0.1, "슈바벤"), LOCK("zug", on="추크에", text="추크 · 집결")]), pauseBefore=0.5,
   chapter={"num": "제3막", "title": "공작의 계획"}, date="1315 가을", legend=LEG, scale="100 km", sfx=SW(0), src=[3])
sc(2, SWISS_M([unit("zug", "공작의 군대", "red", 0.1, pulse=True)], counters=[cnt(20000, "명", "빈터투어의 기록", on="이만")]), legend=LEG, scale="20 km", src=[1, 5])
sc(2, cmp("훗날의 연대기", "9천 명", "요즘 학자들", "2천~3천 명", "red", "blue"), src=[1, 5])
sc(1, SWISS_M([unit("zug", "기사 중심 · 2천~3천", "red", 0.1, pulse=True)]), legend=LEG, scale="20 km", src=[1])
sc(3, ai("knights_zug", lower={"date": "1315년 11월", "title": "추크에 모인 기사들", "sub": "큰 군마와 갑옷"}), label=DRAMA)
sc(2, SWISS_M([unit("zug", "공작의 군대", "red", 0)]), legend=LEG, scale="20 km", clip=CLIP("빈터투어 연대기 · 요지 · 재구성", "농민들을 [[짓밟고 굴복시키려는]]\n한 가지 뜻으로 모였다", on="짓밟고"), src=[2])
sc(1, SWISS_M([unit("zug", "공작의 군대", "red", 0), badge("schwyz_c", "벌을 주러 가는 길", HAB_C, on="벌을", dy=-60)]), legend=LEG, scale="20 km")
sc(2, SWISS_M(VALS() + [mark("arth", "blue", text="렛치", on="벽을"), mark("sattel", "blue", text="?", on="길목마다")]), legend=LEG, scale="20 km", src=[4])
sc(1, ph("letzi", pos="50% 45%", marks=[mk("렛치 · 길을 막는 벽", 0.5, 0.12, "렛치라고")]), label=plabel("letzi"), src=[6])
sc(1, ai("letzi_wall", lower={"title": "렛치", "sub": "뾰족한 통나무와 흙벽"}), label=DRAMA, src=[4])
sc(1, SWISS_M(VALS() + [mark("arth", "blue", text="렛치 · 쉬운 길목", on="아르트에"), LOCK("arth", on="아르트에")]), legend=LEG, scale="20 km", src=[4, 5])
sc(2, SWISS_M(VALS() + [LOCK("zug", 0), badge("zug", "여러 방향에서 한꺼번에", HAB_C, on="여러", dy=-60)]), legend=LEG, scale="20 km", src=[1])
sc(1, SWISS_M(VALS() + [dash_r(D_ARTH, on="아르트")]), legend=LEG, scale="20 km", src=[1])
sc(1, SWISS_M(VALS() + [dash_r(D_ARTH, 0), LOCK("lucerne", on="루체른"), dash_r(D_LUZ, on="보냈습니다")]), legend=LEG, scale="20 km", src=[1])
sc(1, SWISS_M(VALS() + [dash_r(D_ARTH, 0), dash_r(D_LUZ, 0), LOCK("brunig", on="브뤼니크"), dash_r(D_BRUN, on="슈트라스베르크"), unit("brunig", "슈트라스베르크 백작", "red", 0.5)]),
   legend=LEG, scale="20 km", src=[1])
sc(2, SWISS_M(VALS() + [dash_r(D_ARTH, 0), dash_r(D_LUZ, 0), dash_r(D_BRUN, 0), red_a(LEO_MAIN, on="본대를", w=1.3), LOCK("aegeri_c", on="에게리"), LOCK("sattel", on="자텔")]),
   legend=LEG, scale="20 km", src=[1, 3])
sc(1, SWISS_M(VALS() + [red_a(LEO_MAIN, 0, 1.3), LOCK("schwyz", on="뒤쪽이었거든요", text="슈비츠 골짜기의 뒤쪽")]), legend=LEG, scale="20 km")
sc(2, SWISS_M(VALS() + [red_a(LEO_MAIN, 0, 1.3), mark("arth", "blue", text="앞문 · 막힘", on="앞문은"), mark("sattel", "red", text="뒷문 · 열림?", on="뒷문은")]), legend=LEG, scale="20 km")
sc(1, punch("정문 대신 쪽문으로"))
sc(1, ai("war_council", lower={"date": "1315년 가을", "title": "공작의 작전 회의", "sub": "곁의 어릿광대"}), label=DRAMA, src=[1])
sc(2, ph("tschachtlan", pos="50% 25%", marks=[mk("어릿광대 쿠오니 폰 슈토켄", 0.5, 0.12, "쿠오니")]), label=plabel("tschachtlan"), src=[1])
sc(2, ph("tschachtlan", pos="50% 60%", kb="out"), label=plabel("tschachtlan"),
   clip=CLIP("15세기 스위스 연대기의 일화 · 재구성", "다들 [[들어갈 길만]] 의논했지\n나올 길은 아무도 의논하지 않았군요", on="들어갈"), src=[1])
sc(2, SWISS_M(VALS() + [red_a(LEO_MAIN, 0, 1.2), badge("zug", "100여 년 뒤 연대기에 처음", "#111", on="백여", dy=60)]), legend=LEG, scale="20 km", src=[1])
sc(2, SWISS_M(VALS() + [red_a(LEO_MAIN, 0, 1.3), LOCK("aegeri_c", on="정확히", text="에게리 호수")]), legend=LEG, scale="20 km")
next_act()

# ===== 제4막 · 화살 한 발의 경고 =====
MID.append(nid())
sc(1, SWISS_M(VALS() + [red_a(LEO_MAIN, 0.2, 1.2), LOCK("sattel", 0.4, "?")]), pauseBefore=0.5, chapter={"num": "제4막", "title": "화살 한 발의 경고"}, legend=LEG, scale="20 km", sfx=SW(0))
sc(2, VALLEY([LOCK("morg_alp", on="모르가르텐은", text="모르가르텐 · 산 풀밭")]), legend=LEG_F, scale=VS, src=[1])
sc(1, SWISS_M(VALS() + [LOCK("hunenberg", on="전설이", text="휘넨베르크 · 유명한 전설")]), legend=LEG, scale="20 km", src=[1])
sc(2, SWISS_M(VALS() + [LOCK("hunenberg", on="휘넨베르크라는"), arr([[8.425, 47.175], [8.50, 47.10], [8.523, 47.07]], "#ffd400", on="화살을", w=0.8), mark("arth", "blue", text="렛치", at=0.1)]),
   legend=LEG, scale="20 km", src=[1, 5])
sc(1, ai("arrow_message", lower={"title": "휘넨베르크의 화살", "sub": "깃에 적은 경고"}), label=DRAMA, src=[1])
sc(2, black("모르가르텐을 조심하라", "성 오트마르 축일 전날"), src=[1, 10])
sc(1, doc("화살 편지의 날짜", ["성 오트마르 축일 · 11월 16일", "그 전날 = 11월 15일", "1430년 무렵 유스팅거 연대기에 처음"], "전설", "research.md [1][10] 요지"), src=[1, 10])
sc(2, SWISS_M(VALS() + [LOCK("hunenberg", 0), badge("hunenberg", "100년 넘게 지난 뒤의 기록 · 전설", "#111", on="백 년", dy=-60)]), legend=LEG, scale="20 km", src=[1, 3])
sc(2, SWISS_M(VALS() + [red_a(LEO_MAIN, 0, 1.2), badge("sattel", "미리 알고 있었다", SWI_C, on="미리", dy=60)]), legend=LEG, scale="20 km")
sc(2, SWISS_M(VALS() + [blue_a([[8.654, 47.021], [8.636, 47.082]], on="모였습니다", w=1.1), blue_a([[8.644, 46.88], [8.62, 47.0], [8.636, 47.08]], on="우리와", w=0.9),
                        blue_a([[8.366, 46.958], [8.55, 47.02], [8.632, 47.078]], on="운터발덴에서도", w=0.9), unit("sattel", "600명 · 우리와 운터발덴", "blue", 0.6)]), legend=LEG, scale="20 km", src=[1])
sc(1, SWISS_M(VALS() + [unit("sattel", "서약 동지군", "blue", 0, pulse=True)], counters=[cnt(1500, "명", "다 합쳐 · 남짓", on="천오백"), cnt(4000, "명", "많이 잡은 추정", on="사천")]),
   legend=LEG, scale="20 km", src=[1])
sc(1, ph("lake", pos="50% 50%", marks=[mk("에게리 호수", 0.5, 0.12, "지도를")]), label=plabel("lake"), src=[11])
sc(1, LAKEV([ring("aegeri_c", 2.7, "길이 5.4km", "#ffd400", on="길쭉한")]), legend=LEG_F, scale=LS, src=[11])
sc(1, VALLEY([RD(on="추크", glow=True), LOCK("zug", on="추크"), LOCK("oberaegeri", 0.4), LOCK("unteraegeri", 0.3)]), legend=LEG_F, scale=VS, src=[1, 3])
sc(1, LAKEV([RD(path=ROUTE_S, on="자텔", glow=True), LOCK("sattel", on="자텔")]), legend=LEG_F, scale=LS)
sc(1, FIELD([badge("flee", "물", "#111", on="물이고", dy=-40), SLOPE_Z(on="비탈이었죠", t="가파른 비탈", op=0.55)]), legend=LEG_F, scale=FS, src=[1])
sc(2, FIELD([MARSH_Z(on="질척했습니다", t="늪과 웅덩이", op=0.6)], counters=[cnt(3, "m", "1315년 호수면 · 지금보다 많아야", on="이삼", fmt="0", dur=0.8)]), legend=LEG_F, scale=FS, src=[9])
sc(1, FIELD([MARSH_Z(op=0.65, t="늪과 웅덩이"), LOCK("marsh", on="늪과")]), legend=LEG_F, scale=FS, src=[9])
sc(1, PASS([ring("col_head", 0.06, "벌려 설 땅이 없다", "#ffd400", on="땅이")]), legend=LEG_F, scale=PS)
sc(1, FIELD([SWX(SWISS, on="숲에"), unit("ambush", "골짜기 사람들", "blue", 0.5, pulse=True)]), legend=LEG_F, scale=FS, src=[1, 2])
sc(1, ai("slope_ambush", lower={"title": "비탈 위의 매복", "sub": "돌과 통나무를 쌓아 두다"}), label=DRAMA, src=[1])
sc(2, ai("halberd", lower={"title": "할버드", "sub": "도끼날 · 창끝 · 갈고리"}), label=DRAMA, src=[1])
sc(1, FIELD([SWX(SWISS), badge("ambush", "할버드 · 훗날의 미늘창", SWI_C, on="할버드입니다", dy=-60)]), legend=LEG_F, scale=FS, src=[1])
sc(2, black("아주 끔찍한 살인 무기", "유스팅거의 베른 연대기 · 1430년 무렵"), src=[1])
sc(1, punch("기사를 말에서 끌어내리는 무기"))
sc(2, ranks([6, 7, 7, 7, 7, 6], vs=[3, 3, 3, 3, 3, 3], title="들판이라면", labels=[{"text": "기사 하나", "x": 0.25, "y": 0.42}, {"text": "농민 여럿", "x": 0.75, "y": 0.42}]))
sc(2, FIELD([SWX(SWISS), RD(glow=True), badge("ambush", "저 길로만 들어와라", SWI_C, on="저", dy=-60)]), legend=LEG_F, scale=FS)
next_act()

# ===== 제5막 · 호숫가의 아침 =====
MID.append(nid())
sc(1, VALLEY([red_a(ROUTE_N, 0.2, 1.2), LOCK("zug", 0.1)]), pauseBefore=0.5, chapter={"num": "제5막", "title": "호숫가의 아침"}, date="1315. 11. 15", clock="이른 아침",
   legend=LEG_F, scale=VS, sfx=SW(0), src=[3])
sc(2, ai("misty_lake", lower={"date": "1315년 11월 15일", "title": "늦가을의 에게리 호수", "sub": "낮게 깔린 안개"}), label=DRAMA)
sc(2, punch("달릴 땐 힘 · 떨어지면 짐"))
sc(1, LAKEV([HAX(COL_N, at=0.2), red_a(ROUTE_S[:3], on="내려가죠", w=1.0)]), legend=LEG_F, scale=LS, src=[1])
sc(2, LAKEV([HAX(COL_N), badge("col_tail", "기사 · 보병 · 짐수레", HAB_C, on="앞에는", dy=-50), badge("col_tail", "두세 줄", "#111", on="두세", dy=50)]), legend=LEG_F, scale=LS)
sc(1, LAKEV([HAX(COL), ring("col_mid", 1.0, "약 2km", "#ffd400", on="이 킬로미터")]), legend=LEG_F, scale=LS, src=[1])
sc(1, ai("column_lake", kb="out"), label=DRAMA, src=[1])
sc(2, black("고개만 넘으면 끝이다", "기사들의 속마음"))
sc(1, LAKEV([HAX(COL), SWX(SWISS, at=0.1, op=0.4), badge("ambush", "?", SWI_C, on="덤벼들리라고는", dy=-50)]), legend=LEG_F, scale=LS)
sc(1, FIELD([HAX(COL, at=0.1), red_a([[8.6395, 47.1050], [8.6420, 47.0990]], on="고갯길로", w=1.0)]), clock="아침", legend=LEG_F, scale=FS, src=[1])
sc(2, PASS([HAX(COL), mark("block", "blue", text="길을 막은 벽", on="막혀")]), legend=LEG_F, scale=PS, src=[2])
sc(1, PASS([HAX(COL), mark("block", "blue", text="길을 막은 벽"), swarm([[8.6385, 47.1080], [8.6415, 47.1010]], "red", 80, 1.8, on="밀려들어")]), legend=LEG_F, scale=PS)
sc(1, FIELD([HAX(COL), SWX(SWISS, on="함성이"), mark("block", "blue", text="벽", at=0)]), legend=LEG_F, scale=FS, sfx=FAR(0.2))
sc(1, FIELD([HAX(COL), SWX(SWISS), swarm(ROCK1, "blue", 90, 1.8, on="쏟아져"), swarm(ROCK2, "blue", 90, 1.8, on="쏟아져"), swarm(ROCK3, "blue", 70, 1.8, on="쏟아져")]),
   legend=LEG_F, scale=FS, src=[1])
sc(1, ai("rocks_fall", lower={"date": "1315년 11월 15일", "title": "비탈에서 쏟아진 돌", "sub": "놀라 날뛰는 말들"}), label=DRAMA, src=[1])
sc(1, PASS([HAX(COL), clash("col_head", on="들이받고", size=0.9), clash("col_mid", on="굴러떨어지죠", size=0.8)]), legend=LEG_F, scale=PS, src=[1])
sc(2, PASS([HAX(COL), ring("col_head", 0.05, "돌릴 자리가 없다", "#ffd400", on="자리가"), badge("flee", "물", "#111", on="물이었으니까요", dy=-40), badge("figlen", "비탈", "#111", on="비탈이고", dy=-40)]),
   legend=LEG_F, scale=PS)
sc(2, ranks([4, 4, 4, 4, 4, 4], vs=[2, 2, 2, 2, 2, 2], title="달릴 수 없는 기사", labels=[{"text": "비탈 위의 농민", "x": 0.25, "y": 0.42}, {"text": "멈춰 선 기사", "x": 0.75, "y": 0.42}]))
sc(1, FIELD([HAX(COL), SWX(SWISS, run=60, runOn="뛰어"), blue_a(CHARGE, on="뛰어", w=1.1)]), legend=LEG_F, scale=FS, src=[1])
sc(1, ai("halberd_attack", lower={"title": "미늘창의 돌격", "sub": "말에서 끌어내린 기사"}), label=DRAMA, src=[1])
sc(1, FIELD([HAX(COL), SWX(SWISS), clash("col_head", 0, 0.8), clash("col_mid", 0.2, 0.9), clash("col_tail", 0.4, 0.8)]), legend=LEG_F, scale=FS)
sc(2, LAKEV([HAX(COL), badge("col_tail", "앞이 보이지 않는다", HAB_C, on="보이지도", dy=-50)]), legend=LEG_F, scale=LS)
sc(2, FIELD([HAX(COL), badge("col_tail", "도망칠 길은 하나", HAB_C, on="하나뿐이었습니다", dy=-50)]), legend=LEG_F, scale=FS, src=[2])
sc(2, FIELD([HAX(COL), dash_r(DROWN1, on="뛰어들었죠"), dash_r(DROWN2, on="뛰어들었죠")]), legend=LEG_F, scale=FS, src=[1, 2])
sc(1, text("빈터투어 연대기", "yellow", "1340년대 · 가장 가까운 기록"), src=[1])
sc(2, ph("stumpf", pos="50% 50%", kb="out"), label=plabel("stumpf"), clip=CLIP("요하네스 폰 빈터투어 연대기 · 재구성", "이것은 싸움이 아니라\n[[도살]]이었다", on="도살이었다"), src=[1, 2])
sc(2, FIELD([LAKE()], counters=[cnt(1500, "명", "빈터투어가 적은 사망자", on="천오백"), cnt(0, "", "물에 빠진 사람 · 이 숫자에 넣지 않음", on="물에", fmt="0", dur=0.2)]), legend=LEG_F, scale=FS, src=[1])
sc(2, ph("bataille", pos="50% 40%"), label=plabel("bataille"), src=[1])
sc(1, punch("공작은?"))
sc(1, LAKEV([dash_r(ESCAPE, on="빠져나와"), mark("leo", "red", text="레오폴트", on="공작은")]), legend=LEG_F, scale=LS)
sc(1, ai("duke_escape", lower={"date": "1315년 11월 15일", "title": "달아나는 공작", "sub": "산길로"}), label=DRAMA)
sc(1, NORTH_M([red_a(LEO_FLEE, on="빈터투어에", w=1.1), LOCK("winterthur", on="빈터투어에")]), clock="저녁", legend=LEG, scale="20 km")
sc(2, NORTH_M([LOCK("winterthur", 0, "빈터투어"), badge("winterthur", "어린 요하네스", "#111", on="어린", dy=60)]), legend=LEG, scale="20 km")
sc(1, NORTH_M([LOCK("winterthur", 0, "빈터투어")]), legend=LEG, scale="20 km", clip=CLIP("빈터투어 연대기 · 요지 · 재구성", "슬픔에 짓눌려\n[[반쯤 죽은 사람]] 같았다", on="반쯤"))
sc(2, SWISS_M(VALS() + [dash_r(STRASS_BACK, on="돌렸습니다"), LOCK("brunig", 0.2), mark("brunig", "red", text="슈트라스베르크 백작", on="백작도")]), legend=LEG, scale="20 km", src=[1])
sc(2, SWISS_M(VALS() + [dash_r([[8.523, 47.063], [8.516, 47.166]], on="물러납니다"), dash_r([[8.366, 46.958], [8.31, 47.05]], on="물러납니다"), badge("schwyz_c", "풀려 버린 올가미", SWI_C, on="올가미가", dy=-60)]),
   legend=LEG, scale="20 km")
next_act()

# ===== 제6막 · 맹세를 다시 쓰다 =====
MID.append(nid())
sc(2, SWISS_M(VALS() + [LOCK("brunnen", on="브루넨에", text="브루넨")]), pauseBefore=0.5, chapter={"num": "제6막", "title": "맹세를 다시 쓰다"}, date="1315. 12. 9",
   legend=LEG, scale="20 km", sfx=SW(0), src=[3])
sc(1, SWISS_M(VALS() + [LOCK("brunnen", 0), badge("brunnen", "24년 전의 맹세", SWI_C, on="이십사", dy=60)]), legend=LEG, scale="20 km", src=[3])
sc(2, ai("brunnen_oath", lower={"date": "1315년 12월 9일", "title": "브루넨 맹약", "sub": "독일어로 적은 동맹 문서"}), label=DRAMA, src=[3])
sc(3, doc("브루넨 맹약 · 1315년 12월 9일", ["다른 둘의 뜻을 묻지 않고 바깥 주인을 받지 않는다", "우리를 치는 영주에게는 의무도 지지 않는다", "한 집이 무너지면 셋이 다 무너진다"], "맹약",
          "research.md [3] 요지 · 재구성"), src=[3])
sc(1, SWISS_M(VALS() + [badge("schwyz_c", "19세기 말까지 건국 문서", SWI_C, on="십구", dy=-60)]), legend=LEG, scale="20 km", src=[3])
sc(2, text("서약 동지", "yellow", "스위스 연방의 옛 이름 · 서약 동지들의 모임"))
sc(1, EUR([LOCK("munich", on="루트비히", text="루트비히 왕"), blue_a([[11.4, 48.0], [8.7, 47.1]], on="인정해", w=1.0)]), date="1316. 3", legend=LEG, scale="200 km", src=[1, 3])
sc(3, SWISS_M(VALS() + [LOCK("zug", 0.1, "합스부르크"), red_a([[8.516, 47.166], [8.58, 47.08]], on="준비를", w=0.9), blue_a([[8.62, 47.06], [8.53, 47.14]], on="습격했습니다", w=0.9)]),
   legend=LEG, scale="20 km", src=[1])
sc(3, SWISS_M(VALS() + [badge("schwyz_c", "휴전 · 10달 → 연장", "#111", on="열 달짜리", dy=-60)]), date="1318", legend=LEG, scale="20 km", src=[1])
sc(1, punch("작은 동맹이 커지다"))
sc(1, SWISS_M(VALS() + [ring("lucerne", 7, "루체른 · 1332", SWI_C, on="루체른과"), ring("zurich", 8, "취리히 · 1351", SWI_C, on="취리히"), ring("zug", 6, "추크 · 1352", SWI_C, on="추크가")]),
   legend=LEG, scale="20 km", src=[1])
sc(3, SWISS_M(VALS() + [ring("zug", 6, "추크", "#ffd400", 0.1), red_a(LEO_MAIN[:2], on="출발했던", w=0.9), badge("zug", "공작이 출발한 도시", HAB_C, on="출발했던", dy=60)]), legend=LEG, scale="20 km")
sc(1, SWISS_M(VALS() + [ring("zug", 6, "추크 · 서약 동지 편", SWI_C, on="편이")]), legend=LEG, scale="20 km", src=[1])
sc(2, SWISS_M(VALS() + [LOCK("sempach", on="젬파흐에서", text="젬파흐 · 1386"), clash("sempach", on="맞붙거든요", size=0.8)]), date="1386", legend=LEG, scale="20 km", src=[1])
sc(3, SWISS_M(VALS() + [LOCK("sempach", 0, "젬파흐"), mark("sempach", "red", text="레오폴트 3세 · 조카", on="조카였습니다")]), legend=LEG, scale="20 km")
sc(1, SWISS_M(VALS() + [LOCK("sempach", 0, "젬파흐 · 1386 · 다음에 따로")]), legend=LEG, scale="20 km")
sc(2, ph("rathaus", pos="50% 45%"), label=plabel("rathaus"))
sc(2, text("100여 년 뒤에 자란 이야기들", "yellow", "빌헬름 텔 · 휘넨베르크의 화살 · 어릿광대의 말"))
next_act()

# ===== 제7막 · 답 =====
sc(2, m("europe", "field", BASE() + [HAX(COL), SWX(SWISS), LOCK("col_mid", 0.2, "호수와 비탈 사이")], flight=["europe", "swiss", "lake", "field"], flightDur=3.0, tilt=12),
   pauseBefore=0.5, chapter={"num": "제7막", "title": "답"}, legend=LEG_F, scale=FS, sfx=SW(0))
sc(1, text("답은 세 가지", "yellow"))
sc(2, SWISS_M(VALS() + [mark("arth", "blue", text="렛치", at=0.1), red_a(LEO_MAIN, on="호숫가", w=1.2), ring("sattel", 3, "싸울 땅을 골랐다", "#ffd400", on="골랐습니다")]), legend=LEG, scale="20 km")
sc(2, LAKEV([HAX(COL), clash("col_head", 0.3, 0.7), clash("col_mid", 0.5, 0.8), clash("col_tail", 0.7, 0.7), badge("col_tail", "도울 수 없는 앞과 뒤", HAB_C, on="도울", dy=-50)]),
   legend=LEG_F, scale=LS)
sc(2, PASS([HAX(COL), SWX(SWISS), ring("col_head", 0.05, "달릴 수도 돌아설 수도 없다", "#ffd400", on="달릴")]), legend=LEG_F, scale=PS)
sc(2, ph("tschachtlan", pos="50% 30%", kb="out", marks=[mk("어릿광대의 말", 0.5, 0.12, "어릿광대의")]), label=plabel("tschachtlan"), src=[1])
sc(1, punch("공작이 진 곳은 회의실"))
sc(3, text("직접 본 기록은 없다", "yellow", "가장 가까운 기록도 20~30년 뒤 · 1340년대"), src=[1, 3])
sc(1, NORTH_M([LOCK("winterthur", 0.2, "빈터투어 연대기")]), legend=LEG, scale="20 km", clip=CLIP("스위스 역사 사전 요지", "성경 속 이야기를\n[[본떠 꾸민]] 대목이 많다", on="본떠", rec=False), src=[3])
sc(2, black("정말 큰 싸움이 있기는 했을까?", "몇몇 학자들의 물음"), src=[3, 10])
sc(1, VALLEY([ring("denkmal", 1.2, "2015년 금속 탐지 조사", "#ffd400", on="금속")]), date="2015", legend=LEG_F, scale=VS, src=[7, 8])
sc(1, VALLEY([ring("denkmal", 1.2, None, "#ffd400", 0), badge("denkmal", "단검 · 화살촉 · 박차", "#111", on="단검과", dy=-50)]), legend=LEG_F, scale=VS, src=[5, 7])
sc(1, FIELD([LOCK("denkmal", 0.2), LOCK("schornen", 0.4)]), legend=LEG_F, scale=FS, src=[1, 6])
sc(1, ph("denkmal", pos="50% 45%", marks=[mk("추크 설 · 호수 남쪽 끝 기슭", 0.5, 0.12, "추크")]), label=plabel("denkmal"), src=[1])
sc(1, ph("kapelle", pos="50% 45%", marks=[mk("슈비츠 설 · 셔르넨", 0.5, 0.12, "셔르넨을")]), label=plabel("kapelle"), src=[6])
sc(1, ph("denkmal", pos="50% 30%", kb="out", marks=[mk("1908년 · 슈비츠 대표 불참", 0.5, 0.12, "천구백팔년")]), label=plabel("denkmal"), date="1908", src=[1])
sc(1, FIELD([HAX(COL), SWX(SWISS), mark("col_mid", "red", text="공작의 패배", on="크게")]), legend=LEG_F, scale=FS, src=[1, 3])
sc(1, SWISS_M(VALS(on="세 골짜기를")), legend=LEG, scale="20 km", src=[3])
sc(1, punch("지도를 넓혀 보면"))
sc(3, globe([3.3, 50.8], [8.64, 47.11], [[3.27, 50.83], [-3.93, 56.09], [8.64, 47.11]],
            [{"ll": [3.27, 50.83], "text": "쿠르트레 · 1302", "on": "쿠르트레에서는"}, {"ll": [-3.93, 56.09], "text": "배넉번 · 1314", "on": "배넉번에서는"},
             {"ll": [8.64, 47.11], "text": "모르가르텐 · 1315", "on": "알프스의"}], on="쿠르트레에서는", dur=5.0, zoom={"to": 2.0, "at": 0.1, "dur": 1.6}), src=[1])
sc(1, cmp("걸어서 싸운 사람들", "13년 사이 3번", "기사", "3번 패배", "blue", "red"))
sc(2, ph("rathaus", pos="50% 60%", kb="out"), label=plabel("rathaus"))
sc(1, ph("plaque", pos="50% 50%", marks=[mk("해마다 11월 · 사격 대회와 추모식", 0.5, 0.12, "십일월이면")]), label=plabel("plaque"), date="오늘날", src=[1])
sc(1, globe([8.64, 47.11], [2.0, 50.2], [[8.64, 47.11], [2.0, 50.2]],
            [{"ll": [8.64, 47.11], "text": "모르가르텐 · 1315"}, {"ll": [1.93, 50.27], "text": "크레시 · 1346", "on": "프랑스로"}], on="프랑스로", dur=3.6, zoom={"to": 2.4, "at": 0.1, "dur": 1.6}))
sc(1, {"type": "endcard", "title": "에게리 호숫가에 쓰러진 모든 이들을 기억하며", "q": pin("kapelle")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))


# ===== 재연 그림 — 실사풍 시네마틱 재연 (지도사 표준 4-5항 · Cloudflare FLUX 무료 엔진) =====
RE = "Cinematic photorealistic historical reenactment, 1315 AD central Switzerland, a long narrow lake in a green pre-alpine valley with steep wooded slopes and alpine pastures, late autumn, natural film color, 35mm documentary still, "
NOFLAG = ", no flags, no banners, no pennants, no crosses or emblems on any cloth"
HAS2 = "early 14th century knights in mail hauberks and plain dark crimson surcoats without any symbols, great helms and blank shields on heavy warhorses"
HAS = "early 14th century Habsburg knights in mail hauberks and plain red surcoats with great helms and heater shields on heavy warhorses, plain red pennants"
SWS = "early 14th century Swiss mountain peasants in rough wool tunics and simple iron caps carrying halberds and long axes"
END = ", people seen from behind or at a distance, faces not identifiable, no blood, no gore, no modern national flags, no white cross flags, no text, no letters, no captions, no logos, no readable symbols, no religious figures depicted."
AI = {
    "column_lake": RE + "misty morning, a long column of " + HAS2 + " riding two abreast along a narrow path between a still lake and a steep forested slope, seen from far behind and above" + NOFLAG + END,
    "valley_men": RE + "a group of " + SWS + " standing on a forested hillside above a lake, seen from far behind" + END,
    "alpine_pasture": RE + "summer, cows and goats grazing on a steep green alpine pasture above a deep blue lake, a few wooden farmhouses, high mountains, seen from a distance" + END,
    "forest_clearing": RE + "herdsmen felling tall fir trees to clear a new mountain pasture on a forested slope, tree stumps, cattle nearby, seen from a distance" + END,
    "abbey_raid": RE + "winter night, a large Romanesque stone abbey in a snowy high valley, torch-carrying armed peasants streaming through the gate, seen from far away" + END,
    "young_duke": RE + "a young duke in a rich red mantle over armour seen from behind standing in a stone castle hall before a group of knights, bare stone walls, candlelight" + NOFLAG + END,
    "knights_zug": RE + "a small lakeside walled medieval town at dawn with many " + HAS2 + " assembling outside the gate, squires, foot soldiers with spears, seen from a high distance" + NOFLAG + END,
    "letzi_wall": RE + "a defensive barrier of sharpened tree trunks and an earth bank blocking a narrow mountain road between a lake and a hillside, armed peasants behind it, seen from a distance" + NOFLAG + END,
    "war_council": RE + "candlelit war council in a castle hall, armoured nobles around a table seen from behind, a court jester in a motley hood sitting at the side, seen from a distance" + END,
    "arrow_message": RE + "dusk, a crossbow bolt with a small rolled parchment tied to it flying over a wooden palisade on a mountain road, seen from the side at a distance" + END,
    "slope_ambush": RE + "dawn, " + SWS + " hiding among fir trees on a steep slope above a lakeside path, piles of large rocks and felled logs ready at the edge, seen from far behind them" + END,
    "halberd": RE + "close view of a medieval Swiss halberd with an axe blade, spike and hook held upright by a peasant seen from behind, other halberds in the forest behind" + END,
    "misty_lake": RE + "very early morning, dense low fog over a still dark lake below steep wooded slopes, a faint line of mounted riders on the shore path far away" + END,
    "rocks_fall": RE + "large rocks and logs tumbling down a steep wooded slope onto a crowded column of mounted knights on a narrow lakeside path, rearing horses, dust, seen from a high distance across the lake" + END,
    "halberd_attack": RE + SWS + " rushing down a slope with raised halberds into a stalled column of knights on a narrow path by a lake, seen from far behind the peasants" + NOFLAG + END,
    "duke_escape": RE + "late afternoon, a lone nobleman in a red mantle on horseback led by a guide on foot up a narrow steep forest path away from a lake, seen from far behind" + END,
    "brunnen_oath": RE + "December, a small lakeside village by a large mountain lake, three groups of representatives in winter cloaks around a table with a parchment and wax seals, seen from far behind" + NOFLAG + END,
    # 썸네일 배경: 2026-11-28 사용자 지시 — 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright daylight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Morgarten 1315. Seen from a high aerial angle: a long column of armoured knights trapped on a narrow path between a bright blue lake and a steep green forested slope, Swiss peasants with halberds rushing down the slope and rolling big rocks and logs onto them, snowy alps in the distance. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags, no flags or banners with crosses.",
    "thumb_bg2": "Epic historical war illustration, bright daylight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: armoured medieval knights on rearing warhorses falling into a bright blue alpine lake while big rocks and logs roll down a green slope, peasants with halberds on the slope. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags, no flags or banners with crosses.",
    "thumb_bg3": "Epic historical war illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a medieval court jester in a colourful motley hood whispering beside a young duke in shining armour and red mantle looking at a battle map on a table, knights in the background, bright window light. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags.",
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
# target_sec: 승현 eleven_v3 실측(EP14 7,599자 = 18:53 → 초당 약 6.7자) → 미리보기 실측으로 갱신
board = {"title": "호수와 비탈 사이: 모르가르텐 전투", "subtitle": "산골 농민들이 합스부르크 기사단을 호숫가에 가둔 날 · 1315년",
         "lang": "ko", "sub_max": 16, "sub_ideal": 13, "voice": "0mlAtfsvMzFpppUuNWkV", "tts_model": "eleven_v3", "tempo": 1.0, "max_pause": 0.65,
         "look": "archive", "sub_style": "dark", "map_tone": "day", "card_max": 0.25,
         "tts_mode": "act", "style": 2, "sfx_policy": "doc", "bgm_rel_db": -24, "sync_limit": 0.5,
         "target_sec": round(chars / 6.7), "midrolls": MID, "land": LAND, "places": P, "views": V, "music": music, "ai_images": AI, "scenes": S}
(HERE / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
types = collections.Counter(s["visual"]["type"] for s in S)
CARD = {"text", "black", "document", "compare", "bars", "checklist", "reasons", "punch", "quotes"}
print("scenes", len(S), "chars", chars, "target", board["target_sec"], "mid", MID, "chap", [sid(i) for i in chap],
      "ai", len(AI), "pins", len(PINS), dict(types))
print("map %.0f%% · card %.0f%%" % (100 * types["map"] / len(S), 100 * sum(types[k] for k in CARD) / len(S)))
