# EP13 (한국어 《격전의 세계사》) 쿠르트레 황금 박차 전투 (1302) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식(look archive · sub_style dark · map_tone day · date/clock/legend/scale · clip · 지도 60%↑ · 글자 카드 25%↓)
#       + DocuKit(research.md · src · globe · punch · counters · ring) + 승현 eleven_v3 · tempo 1.0 · max_pause 0.65 + 롱폼·후킹·말투 표준
# 막 번호: Act 1 = 콜드 오프닝(0~60초), Act 2~7 = 본편 → 장면 "act" 1~7 = act1.mp3~act7.mp3
# 전장: 쿠르트레(코르트레이크) 동쪽 흐로닝어 들판 — 세션에서 지형 래스터를 열 수 없어(DEM 서버 차단) 레이에강·개울·도랑·양군은 모식(개략).
#       ⚠️ 미리보기 시트에서 courtrai_zoom 래스터와 레이에강 선이 어긋나면 public/geo/courtrai_zoom.webp 픽셀을 읽어 고칠 것 (EP12 교훈)
#       플랑드르는 아주 평평해 지형 음영이 거의 없음(EP11 교훈) → 시내·수도원·진흙땅 zone으로 빈 종이 느낌을 줄임
# 색: 프랑스군 파랑 · 플랑드르군 빨강
# 재연 그림은 실사풍 시네마틱 재연 — 얼굴이 알아보이지 않게, 글자 없음, 피 표현 없음, 오늘날 국기 없음

# 자막 표기(숫자) ← 낭독 문장(단어) — 긴 것부터 (사용자 지시: 자막 숫자는 숫자로)
SUBS_EP = [
    ("천삼백이년 칠월 십일일", "1302년 7월 11일"), ("천이백팔십오년", "1285년"), ("천이백구십칠년", "1297년"), ("천삼백일년", "1301년"),
    ("천삼백이년", "1302년"), ("천삼백사년", "1304년"), ("천삼백팔십이년", "1382년"), ("천구백오년", "1905년"), ("천삼백십사년", "1314년"),
    ("천삼백년", "1300년"), ("칠월 십일일", "7월 11일"), ("칠월 십삼일", "7월 13일"), ("오월 십칠일", "5월 17일"), ("오월 십팔일", "5월 18일"),
    ("유월 이십육일", "6월 26일"), ("칠월 초", "7월 초"),
    ("이천삼백", "2,300"), ("이천오백", "2,500"), ("구천 명", "9천 명"), ("팔천 명", "8천 명"), ("칠백 킬로그램", "700kg"), ("십 킬로미터", "10km"),
    ("이천 명", "2천 명"), ("이백 명", "200명"), ("칠백 명", "700명"), ("천 명이 넘는", "1천 명이 넘는"), ("석궁병 천 명과", "석궁병 1천 명과"), ("일흔다섯 명", "75명"),
    ("오백 쌍", "500쌍"), ("열일곱 살", "17살"), ("열 명", "10명"), ("오 년 뒤", "5년 뒤"), ("칠백 년", "700년"), ("육백 주년", "600주년"),
    ("두 명", "2명"), ("두 줄기", "2줄기"), ("두 무리", "2무리"), ("세 가지", "3가지"), ("세 면", "3면"),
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


def checklist(title, items):
    return {"type": "checklist", "title": title, "items": items}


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


# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-09)
PH = {
    # ⚠️ nuova·cavalry·infantry = 바티칸 도서관 워터마크(ALL RIGHTS RESERVED)가 찍혀 있어 쓰지 않음 (2026-12-09 미리보기)
    "nuova": ("File:Guldensporenslag (Bataille de Courtrai) 1302 Nuova Cronica.jpg", "조반니 빌라니 『새 연대기』 삽화 · 14세기 · 바티칸 도서관", ("쿠르트레 전투", "14세기 삽화")),
    "cavalry": ("File:Cavalerie Guldensporenslag (Bataille de Courtrai) 1302 Nuova Cronica.jpg", "『새 연대기』 삽화 · 프랑스 기병 · 14세기", ("프랑스 기병", "14세기 삽화")),
    "infantry": ("File:Vlaamse Infanterie Guldensporenslag (Bataille de Courtrai) 1302 Nuova Cronica.jpg", "『새 연대기』 삽화 · 플랑드르 보병 · 14세기", ("플랑드르 보병", "14세기 삽화")),
    "chest": ("File:De Kist van Oxford.jpg", "쿠르트레 궤짝 · 14세기 초 참나무 조각 · 옥스퍼드 뉴 칼리지", ("쿠르트레 궤짝", "14세기 초")),
    "goedendag": ("File:Goedendag on chest of Kortrijk.jpg", "쿠르트레 궤짝에 새겨진 고덴닥 · 14세기 초", ("고덴닥을 든 시민군", "14세기 초 조각")),
    "monument": ("File:Kortrijk-Groeningemonument.jpg", "쿠르트레 흐로닝어 기념상 · 600주년 기념 · 2007년 촬영", ("흐로닝어 기념상", "오늘날")),
    "broel": ("File:Broeltorens, Kortrijk (DSCF9278).jpg", "쿠르트레 레이에강가의 브루얼 탑 · 14세기 이후 · 오늘날", ("레이에강 · 쿠르트레", "오늘날")),
    "statue": ("File:Statue of Jan Breydel and Pieter de Coninck 03.JPG", "브뤼헤 광장의 브레이델과 더 코닝크 동상 · 1887년", ("브레이델 · 더 코닝크 동상", "1887년")),
    "battle2": ("File:Battle of Courtrai2.jpg", "쿠르트레 전투를 그린 14세기 그림", ("쿠르트레 전투", "14세기 그림")),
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
SW = lambda at=0: [{"id": "whoosh", "at": at}]
PING = lambda at=0.6: [{"id": "ping", "at": at}]
FAR = lambda at=0: [{"id": "artillery_far", "at": at, "db": -32}]
HUD = lambda big, sub=None, sub2=None, at=0.0, color=None, on=None: dict({"big": big, "count": False}, **({"sub": sub} if sub else {}), **({"sub2": sub2} if sub2 else {}),
                                                                         **({"on": on} if on else {"at": at}), **({"color": color} if color else {}))
CLIP = lambda source, t, on=None, at=0.3, pos=None, rec=True: dict({"source": source, "text": t, "recreated": rec}, **({"on": on} if on else {"at": at}), **({"pos": pos} if pos else {}))


# ===== 좌표 (경도, 위도) =====
P = {
    # --- 서유럽 · 플랑드르 ---
    "paris": [2.352, 48.857, "파리"], "bruges": [3.2247, 51.2093, "브뤼헤"], "ghent": [3.7174, 51.0543, "헨트"], "ypres": [2.885, 50.851, "이프르"],
    "courtrai": [3.2658, 50.8275, "쿠르트레"], "lille": [3.0573, 50.6292, "릴"], "arras": [2.781, 50.291, "아라스"], "bulskamp": [2.65, 51.04, "불스캄프"],
    "london": [-0.128, 51.507, "런던"], "namur": [4.867, 50.467, "나뮈르"], "julich": [6.361, 50.922, "윌리크"], "zeeland": [3.75, 51.32, "제일란트"],
    "mons": [3.1, 50.48, "몽상페벨"], "roosebeke": [3.005, 50.925, "로제베커"], "oxford": [-1.257, 51.752, "옥스퍼드"], "stanton": [-1.165, 51.785, "스탠턴 세인트 존"],
    "fl_c": [3.05, 51.0, "플랑드르"], "fr_c": [2.4, 48.2, "프랑스"], "eng_c": [-1.3, 52.0, "잉글랜드"], "brabant": [4.55, 50.85, "브라반트"],
    "sea_n": [2.2, 51.55, "북해"],
    # --- 쿠르트레 근접 (모식 · 개울·도랑·양군 개략) ---
    "town": [3.2652, 50.8272, "쿠르트레 시내"], "castle": [3.2625, 50.8314, "쿠르트레 성"], "church": [3.2700, 50.8298, "성모 교회"],
    "abbey": [3.2836, 50.8268, "흐로닝어 수도원"], "field": [3.2765, 50.8268, "흐로닝어 들판"], "fl_pos": [3.2768, 50.8276, "플랑드르군"],
    "fr_pos": [3.2765, 50.8222, "프랑스군"], "fr_camp": [3.2615, 50.8172, "프랑스 진영"], "brook1": [3.2735, 50.8256, "흐로닝어 개울"],
    "brook2": [3.2815, 50.8251, "큰 개울"], "reserve": [3.2768, 50.8292, "예비대"], "rear": [3.2705, 50.8186, "프랑스 후위"],
    "baggage": [3.2652, 50.8165, "짐 마차"], "leie": [3.2790, 50.8392, "레이에강"], "mud": [3.2765, 50.8252, "진흙땅"], "gap": [3.2768, 50.8270, "뚫린 곳"],
    "right": [3.2812, 50.8264, "오른쪽 끝"], "block": [3.2690, 50.8292, "막힌 길"],
}
V = {
    # 2026-12-09 미리보기: 실제 화면 폭이 span의 약 0.6배라 모든 뷰가 좁게 보여 지명·화살표가 잘림 → 넓힘
    "europe": {"center": [2.4, 50.2], "span": 15.0}, "flanders": {"center": [3.25, 50.92], "span": 3.2},
    "field": {"center": [3.2760, 50.8268], "span": 0.07}, "town": {"center": [3.2680, 50.8290], "span": 0.06},
    "brook": {"center": [3.2772, 50.8256], "span": 0.032},
}
LAND = {"home": ["056"], "foreign": ["250", "528", "826", "276", "442"]}

FR_C = "#1f5fbf"
FL_C = "#c9242c"
RIVER_C = "#5aa0d8"
BROOK_C = "#7fb8e0"

# --- 레이에강 (모식 · 오늘날 지도 기준 개략 — 쿠르트레 북쪽을 서→동으로 굽이침) ---
# 2026-12-09: courtrai_zoom.webp 래스터의 강둑을 픽셀로 읽어 다시 그림 (오늘날 운하화된 물길)
LEIE = [[3.230, 50.8143], [3.2368, 50.8235], [3.2454, 50.8268], [3.2574, 50.8295], [3.2660, 50.8333], [3.2703, 50.8354], [3.2780, 50.8381],
        [3.2849, 50.8436], [3.2952, 50.8479], [3.3021, 50.8517], [3.3072, 50.856]]
# --- 개울 2줄기 (모식 · 위치는 학계에서도 논쟁) ---
GROEN = [[3.2688, 50.8243], [3.2712, 50.8251], [3.2738, 50.8257], [3.2762, 50.8258], [3.2785, 50.8254]]
GROTE = [[3.2785, 50.8254], [3.2808, 50.8249], [3.2832, 50.8247], [3.2856, 50.8256], [3.2872, 50.8285], [3.2882, 50.8322], [3.2878, 50.8366], [3.2866, 50.8410], [3.2858, 50.8446]]
DITCH = [[3.2722, 50.8263], [3.2768, 50.8265], [3.2812, 50.8259]]
TOWNZ = [[3.2572, 50.8236], [3.2690, 50.8236], [3.2712, 50.8266], [3.2700, 50.8316], [3.2622, 50.8330], [3.2568, 50.8292]]
ABBEYZ = [[3.2818, 50.8257], [3.2856, 50.8257], [3.2856, 50.8281], [3.2818, 50.8281]]
MUDZ = [[3.2700, 50.8246], [3.2790, 50.8248], [3.2860, 50.8250], [3.2860, 50.8262], [3.2790, 50.8262], [3.2700, 50.8258]]
BOXZ = [[3.2712, 50.8262], [3.2826, 50.8258], [3.2846, 50.8300], [3.2700, 50.8318]]
# --- 양군 (모식) ---
FL = [[3.2716, 50.8273], [3.2822, 50.8267]]
FL_ARC = FL  # 2점 전열 (phalanx path는 양 끝 두 점)
FR = [[3.2712, 50.8222], [3.2818, 50.8216]]
FR_INF = [[3.2722, 50.8240], [3.2810, 50.8236]]
FR_INF_X = [[3.2726, 50.8262], [3.2806, 50.8258]]
RES = [[3.2742, 50.8292], [3.2796, 50.8290]]
CH1 = [[3.2738, 50.8224], [3.2740, 50.8250], [3.2742, 50.8266]]
CH2 = [[3.2795, 50.8218], [3.2794, 50.8247], [3.2792, 50.8262]]
ART = [[3.2832, 50.8222], [3.2822, 50.8247], [3.2814, 50.8262]]
XB_FR = [[3.2766, 50.8236], [3.2766, 50.8262]]
XB_FL = [[3.2766, 50.8266], [3.2766, 50.8290]]
INF_BACK = [[3.2766, 50.8258], [3.2766, 50.8226]]
SORTIE = [[3.2625, 50.8314], [3.2662, 50.8302], [3.2690, 50.8292]]
REAR_GO = [[3.2705, 50.8186], [3.2660, 50.8166]]
PURSUE = [[3.2765, 50.8222], [3.2700, 50.8170], [3.2620, 50.8110]]
PROBE = [[3.2615, 50.8172], [3.2850, 50.8200], [3.2900, 50.8260]]
SIEGE = [[3.2600, 50.8290], [3.2650, 50.8296], [3.2660, 50.8330]]
FR_COME = [[3.2615, 50.8120], [3.2615, 50.8165]]
# --- 넓은 지도 경로 (개략) ---
FLZ = [[2.55, 51.08], [3.35, 51.38], [3.95, 51.25], [4.15, 50.95], [3.85, 50.72], [3.2, 50.7], [2.75, 50.72], [2.55, 51.08]]
WOOL = [[-1.3, 52.4], [0.8, 51.9], [3.2, 51.2]]
CLOTH = [[3.3, 51.0], [3.6, 49.8], [4.5, 47.8]]
TAX = [[2.352, 48.857], [2.7, 49.8], [3.0, 50.9]]
ALLY = [[3.0, 51.1], [1.4, 51.5], [-0.1, 51.5]]
INV97 = [[2.352, 48.857], [2.6, 49.9], [2.75, 50.7], [2.65, 51.04]]
INV00 = [[2.352, 48.857], [2.8, 49.9], [3.05, 50.62], [3.2, 51.15]]
ED_BACK = [[3.2, 51.3], [1.4, 51.2], [-0.1, 51.45]]
GOV = [[2.352, 48.857], [2.9, 50.0], [3.2247, 51.2093]]
GOV_IN = [[3.05, 50.95], [3.2247, 51.2093]]
REBELS_IN = [[3.08, 51.24], [3.2247, 51.2093]]
ESCAPE = [[3.2247, 51.2093], [3.12, 51.05], [3.0573, 50.68]]
G_BRUGES = [[3.2247, 51.2093], [3.22, 51.0], [3.262, 50.84]]
G_YPRES = [[2.885, 50.851], [3.07, 50.85], [3.25, 50.83]]
G_ZEE = [[3.75, 51.32], [3.55, 51.2], [3.38, 51.0], [3.28, 50.84]]
G_GHENT = [[3.7174, 51.0543], [3.5, 50.94], [3.29, 50.835]]
FR_MARCH = [[2.781, 50.291], [3.0573, 50.6292], [3.25, 50.81]]
G_NAMUR = [[4.867, 50.467], [4.2, 50.7], [3.3, 50.83]]
G_JULICH = [[6.361, 50.922], [4.9, 50.9], [3.3, 50.84]]
FLEE97 = [[3.26, 50.81], [3.0573, 50.62], [2.781, 50.29]]


# 대열: 프랑스 face -1(북쪽) · 플랑드르 face 1(남쪽)
FLX = lambda path=FL, on=None, at=0, **kw: dict({"k": "phalanx", "path": path, "depth": [8, 9, 10, 10, 9, 8], "face": 1, "px": 4, "color": "red"}, **({"on": on} if on else {"at": at}), **kw)
FRX = lambda path=FR, on=None, at=0, run=0, **kw: dict({"k": "phalanx", "path": path, "depth": [4, 5, 5, 5, 5, 4], "face": -1, "px": 4, "color": "blue"},
                                                       **({"on": on} if on else {"at": at}), **({"run": run, "runAt": at + 0.3} if run else {}), **kw)
INF = lambda path=FR_INF, on=None, at=0, **kw: dict({"k": "phalanx", "path": path, "depth": [3, 3, 3, 3, 3, 3], "face": -1, "px": 3, "color": "blue"}, **({"on": on} if on else {"at": at}), **kw)
RESX = lambda on=None, at=0: dict({"k": "phalanx", "path": RES, "depth": [4, 4, 4, 4], "face": 1, "px": 3, "color": "red"}, **({"on": on} if on else {"at": at}))
RIV = lambda: dict(line(LEIE, 0, RIVER_C), glow=False)
BRK = lambda at=0, on=None: [dict(line(GROEN, at, BROOK_C, on), glow=False), dict(line(GROTE, at, BROOK_C, on), glow=False)]
TOWN_Z = lambda: dict(zone(TOWNZ, None, 0, color="#9a8f80"), op=0.42)
ABBEY_Z = lambda: dict(zone(ABBEYZ, None, 0, color="#b49a6a"), op=0.5)
MUD_Z = lambda at=0, on=None, t=None: dict(zone(MUDZ, t, at, on, color="#7f6a4a"), op=0.45)
BASE = lambda: [RIV(), TOWN_Z(), ABBEY_Z(), MUD_Z()] + BRK()
FIELD = lambda items, tilt=10, **kw: m("field", "field", BASE() + items, tilt=tilt, **kw)
BROOK = lambda items, tilt=20, **kw: m("brook", "brook", BASE() + items, tilt=tilt, **kw)
TOWN = lambda items, tilt=14, **kw: m("town", "town", [RIV(), TOWN_Z(), ABBEY_Z()] + BRK() + items, tilt=tilt, **kw)
FLA = lambda items, tilt=0, **kw: m("flanders", "flanders", items, tilt=tilt, **kw)
EUR = lambda items, tilt=0, **kw: m("europe", "europe", items, tilt=tilt, **kw)
ZFL = lambda at=0, text=None, on=None, color=FL_C: dict(zone(FLZ, text, at, on, color=color), op=0.22)
LEG = [{"icon": "enemy", "text": "프랑스군", "color": FR_C}, {"icon": "ally", "text": "플랑드르군", "color": FL_C}]
LEG_F = LEG + [{"icon": "line", "text": "레이에강", "color": RIVER_C}, {"icon": "line", "text": "개울 · 모식", "color": BROOK_C}]
FS = "500 m"
BS = "200 m"
QUESTION = "직조공과 푸줏간 주인들은\n어떻게 유럽 최강 기사단을\n진흙탕에 묻었을까"

# ===== 제1막 · 콜드 오프닝 (사건 직격 → 모순 3단 → X 반전 → 중앙 질문 카드 → 타이틀) =====
sc(1, m("europe", "field", BASE() + [FLX(), FRX(at=1.2), red_a(CH1, 1.8), red_a(CH2, 2.0), LOCK("field", 2.6, "흐로닝어 들판")], flight=["europe", "flanders", "field"], flightDur=5.0, hud=True, tilt=16),
   date="1302. 7. 11", clock="아침", legend=LEG_F, scale=FS,
   hook={"hud": [HUD("1302년 7월 11일", "아침 · 쿠르트레", "플랑드르", on="쿠르트레입니다")]}, sfx=SW(0) + PING(2.6), src=[1])
sc(1, ai("charge_knights"), label=DRAMA, src=[1])
sc(2, FIELD([FLX(), FRX(), badge("fl_pos", "직조공 · 푸줏간 주인", FL_C, on="직조공과", dy=-60)]), legend=LEG_F, scale=FS, src=[4])
sc(1, punch("그런데 이상한 점"))
sc(1, ranks([5, 6, 6, 6, 6, 5], vs=[9, 10, 10, 10, 10, 9], title="기사 대 시민군", labels=[{"text": "프랑스 기사", "x": 0.25, "y": 0.42}, {"text": "플랑드르 시민군", "x": 0.75, "y": 0.42}]),
   hook={"hud": [HUD("유럽 최고", "프랑스 기사", "어릴 때부터 싸움만", color="#FF3B30", on="최고의")]}, src=[1])
sc(1, FIELD([FLX(), FRX(), badge("fl_pos", "기병 10명?", FL_C, on="열 명뿐", dy=-60)]), legend=LEG_F, scale=FS,
   hook={"hud": [HUD("10명", "플랑드르 기병", "헨트 연대기", color="#FF3B30", on="열 명뿐")]}, src=[1])
sc(1, cmp("기사 1명", "=", "보병", "10명 몫", "blue", "red"), src=[4])
sc(2, black("숫자로 이긴 싸움?", "두 군대의 수는 비슷했다"), hook={"neg": {"text": "숫자로 이긴 싸움", "on": "숫자가", "xOn": "비슷했습니다"}}, src=[1])
sc(1, ai("spurs_church", kb="out"), label=DRAMA, hook={"hud": [HUD("500쌍", "금빛 박차", "이튿날 교회에", color="#FF3B30", on="오백")]}, src=[1, 4])
sc(1, FIELD([FLX(), FRX(), LOCK("mud", 0, "진흙 개울")]), legend=LEG_F, scale=FS, hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "기사를 진흙에 묻었다", "sub": "쿠르트레 황금 박차 전투 · 1302년", "at": 0, "q": pin("battle2")}, flash=True)
next_act()

# ===== 제2막 · 부자 땅을 노린 왕 =====
sc(3, ai("young_king", lower={"date": "1285년", "title": "필리프 4세", "sub": "미남왕 · 17살에 즉위"}), label=DRAMA, chapter={"num": "제2막", "title": "부자 땅을 노린 왕"}, date="1285", sfx=SW(0), src=[1])
sc(2, EUR([LOCK("paris", 0.2), ZFL(on="플랑드르였습니다", text="플랑드르"), badge("fl_c", "지금의 벨기에 서쪽", "#111", on="벨기에", dy=60)]), legend=LEG, scale="200 km")
sc(2, FLA([ZFL(0.1), LOCK("bruges", on="브뤼헤와"), LOCK("ghent", on="헨트"), badge("fl_c", "손꼽히는 부자 땅", FL_C, on="부자", dy=60)]), legend=LEG, scale="50 km", src=[4])
sc(2, FLA([ZFL(), LOCK("bruges", 0), badge("bruges", "이탈리아 · 독일 상인", "#111", on="이탈리아와", dy=-60), badge("sea_n", "북해", "#111", at=0.2, dy=0)]), legend=LEG, scale="50 km")
sc(2, EUR([ZFL(), arr(WOOL, "#e8d8a8", w=1.2, on="양털은"), badge("eng_c", "양털", "#111", on="양털은", dy=60), red_a(CLOTH, on="모직물이", w=1.1), badge("fr_c", "모직물", "#111", on="모직물이", dy=-60)]),
   legend=LEG, scale="200 km")
sc(1, punch("몸은 프랑스 · 지갑은 잉글랜드"))
sc(1, EUR([ZFL(), LOCK("paris", 0.1, "프랑스 왕"), LOCK("london", 0.3, "잉글랜드 왕"), mark("fl_c", "red", text="기 드 당피에르", on="당피에르는"), badge("fl_c", "줄타기", "#111", on="줄타기를", dy=60)]),
   legend=LEG, scale="200 km")
sc(1, EUR([ZFL(), badge("paris", "칼을 쥔 주인", FR_C, on="칼을", dy=60), badge("london", "밥줄을 쥔 거래처", "#111", on="밥줄을", dy=60)]), legend=LEG, scale="200 km")
sc(1, EUR([ZFL(), blue_a(TAX, on="세금을", w=1.2), badge("fl_c", "세금 · 간섭", FR_C, on="세금을", dy=60)]), legend=LEG, scale="200 km")
sc(2, EUR([ZFL(), arr(ALLY, "#ffd400", w=1.0, on="잉글랜드 편에"), blue_a(INV97, on="군대를", w=1.3)]), date="1297", legend=LEG, scale="200 km", src=[1, 4])
sc(3, globe([-0.5, 51.5], [3.0, 51.1], [[-0.13, 51.5], [1.4, 51.4], [3.2, 51.3]], [{"ll": [-0.13, 51.5], "text": "런던"}, {"ll": [3.2, 51.3], "text": "플랑드르 · 1297", "on": "에드워드가"}],
            on="에드워드가", dur=3.4, zoom={"to": 2.6, "at": 0.2, "dur": 1.6}), src=[1])
sc(2, FLA([ZFL(), blue_a(INV97[1:], 0, 1.2), LOCK("bulskamp", on="불스캄프에서"), clash("bulskamp", on="집니다", size=0.8), unit("bulskamp", "로베르 다르투아", "blue", 1.2, pulse=True)]),
   date="1297. 8", legend=LEG, scale="50 km", src=[4])
sc(2, ai("robert_artois", lower={"date": "1297년", "title": "아르투아 백작 로베르", "sub": "불스캄프의 승자"}), label=DRAMA, src=[4])
sc(2, text("승리의 대가", "yellow", "로베르의 아들 · 불스캄프에서 크게 다쳐 이듬해 숨짐"))
sc(2, EUR([ZFL(), dash_r(ED_BACK, on="휴전을"), badge("fl_c", "홀로 남은 플랑드르", FL_C, on="홀로", dy=60)]), legend=LEG, scale="200 km")
sc(2, EUR([ZFL(), blue_a(INV00, on="쳐들어옵니다", w=1.3), LOCK("paris", on="감옥에", text="프랑스 감옥 · 백작과 아들들")]), date="1300", legend=LEG, scale="200 km", src=[1, 4])
sc(2, EUR([ZFL(color=FR_C), badge("fl_c", "이제 플랑드르는 내 것", FR_C, on="좋아", dy=60)]), legend=LEG, scale="200 km")
sc(1, FLA([ZFL(color=FR_C), blue_a(GOV, 0.1, 1.0), unit("bruges", "총독 샤티용의 자크", "blue", 0.4, pulse=True)]), legend=LEG, scale="50 km", src=[1])
sc(3, ai("bruges_welcome", lower={"date": "1301년 봄", "title": "브뤼헤 입성", "sub": "필리프 4세와 왕비 잔"}), label=DRAMA, date="1301", src=[5])
sc(1, FLA([ZFL(color=FR_C), LOCK("bruges", 0)]), legend=LEG, scale="50 km",
   clip=CLIP("왕비 잔의 말로 전해지는 일화 · 재구성", "여왕은 나 하나인 줄 알았더니\n[[여왕이 수백 명]]이구나", on="여왕은"))
sc(2, FLA([ZFL(color=FR_C), badge("bruges", "성벽 허물기 · 무거운 세금", FR_C, on="성벽을", dy=-60)]), legend=LEG, scale="50 km", src=[4])
sc(1, FLA([ZFL(color=FR_C), badge("bruges", "백합파", FR_C, on="둘로", dy=-60), badge("ghent", "사자파", FL_C, on="둘로", dy=60)]), legend=LEG, scale="50 km")
sc(3, cmp("백합파", "부자 · 프랑스 편", "사자파", "장인 · 플랑드르 편", "blue", "red"), src=[4])
next_act()

# ===== 제3막 · 새벽의 암호 =====
MID = []
sc(2, ph("statue", pos="50% 35%", marks=[mk("얀 브레이델 · 피터르 더 코닝크", 0.5, 0.12, "직조공")]), label=plabel("statue"), pauseBefore=0.5,
   chapter={"num": "제3막", "title": "새벽의 암호"}, date="1302", sfx=SW(0), src=[4, 6])
sc(2, ai("guild_leaders", lower={"date": "1302년", "title": "브뤼헤 사자파", "sub": "직조공과 푸줏간 주인"}), label=DRAMA, src=[4])
sc(2, FLA([LOCK("bruges", 0.1), dash_b([[3.2247, 51.2093], [3.08, 51.24]], on="쫓겨납니다"), blue_a(GOV_IN, on="총독이", w=1.2)]), date="1302. 5. 17", legend=LEG, scale="50 km", src=[4])
sc(3, ai("rebels_night", lower={"date": "1302년 5월 17일 밤", "title": "성 밖의 사자파", "sub": "놈들이 잠든 사이에"}), label=DRAMA)
sc(1, FLA([LOCK("bruges", 0), red_a(REBELS_IN, on="쏟아져", w=1.3), clash("bruges", on="쏟아져", size=0.8)]), date="1302. 5. 18", clock="새벽", legend=LEG, scale="50 km", src=[5])
sc(3, FLA([LOCK("bruges", 0), badge("bruges", "집집마다 한 마디", FL_C, on="집집마다", dy=60)]), legend=LEG, scale="50 km",
   clip=CLIP("브뤼헤의 암호 · 전승", "[[방패와 친구]]\n플랑드르 말로 따라 해 보라", on="방패와"), src=[6])
sc(2, ai("matins_street", lower={"date": "1302년 5월 18일 새벽", "title": "브뤼헤의 아침 기도", "sub": "발음이 목숨을 갈랐다"}), label=DRAMA, src=[4])
sc(1, FLA([LOCK("bruges", 0)], counters=[cnt(2000, "명", "죽은 사람 · 기록마다 200~2,000", on="이천")]), legend=LEG, scale="50 km", src=[4])
sc(1, FLA([LOCK("bruges", 0), dash_b(ESCAPE, on="빠져나가죠"), badge("lille", "평민 옷으로 탈출", FR_C, on="평민", dy=60)]), legend=LEG, scale="50 km", src=[4])
sc(1, punch("브뤼헤의 아침 기도"))
sc(2, FLA([ZFL(), badge("ypres", "사자파", FL_C, on="곳곳으로", dy=-50), badge("courtrai", "백합파는 성으로", FR_C, on="백합파", dy=60), badge("bruges", "문을 걸어 잠그다", FL_C, on="잠갔죠", dy=-60)]),
   legend=LEG, scale="50 km")
sc(2, black("돌아갈 길은 없다", "왕이 반드시 복수하러 온다"))
sc(2, EUR([ZFL(), LOCK("namur", on="나뮈르의"), LOCK("julich", on="윌리크의"), red_a(G_NAMUR, on="나뮈르의", w=0.9), red_a(G_JULICH, on="윌리크의", w=0.9)]), legend=LEG, scale="200 km", src=[1])
sc(2, FLA([ZFL(), badge("fl_c", "따르는 기사 · 손에 꼽을 정도", FL_C, on="손에", dy=-60), badge("lille", "귀족 대부분은 프랑스 편", FR_C, on="대부분은", dy=60)]), legend=LEG, scale="50 km", src=[1])
sc(2, ai("militia_guilds", lower={"date": "1302년 6월", "title": "도시의 장인들", "sub": "베 짜는 사람 · 고기 써는 사람 · 물들이는 사람"}), label=DRAMA, src=[4])
sc(1, FLA([ZFL(), LOCK("ghent", on="헨트는"), badge("ghent", "꿈쩍 않는 부자 도시", "#111", on="꿈쩍도", dy=60)]), legend=LEG, scale="50 km", src=[1])
sc(2, FLA([ZFL(), LOCK("ghent", 0), red_a(G_GHENT, on="보를뤼트라는", w=0.8), badge("ghent", "얀 보를뤼트 일행", FL_C, on="보를뤼트라는", dy=-60)]), legend=LEG, scale="50 km", src=[1])
sc(1, FLA([ZFL(), LOCK("zeeland", on="제일란트의"), red_a(G_ZEE, on="합류했습니다", w=0.9)]), legend=LEG, scale="50 km", src=[1])
sc(1, FLA([ZFL(), red_a(G_BRUGES, 0.1, 1.2), red_a(G_YPRES, 0.2, 1.0), red_a(G_GHENT, 0.3, 0.8), LOCK("courtrai", on="쿠르트레")]), date="1302. 6. 26", legend=LEG, scale="50 km", src=[1])
sc(2, TOWN([LOCK("castle", on="레이에강", text="쿠르트레 성"), unit("castle", "프랑스 수비대", "blue", 0.5, pulse=True)]), legend=LEG_F, scale=FS, src=[1])
sc(2, TOWN([unit("castle", "프랑스 수비대", "blue", 0), ring("castle", 0.18, "포위", "#ffd400", on="둘러쌌습니다"), red_a(SIEGE, on="기계까지", w=0.9)]), legend=LEG_F, scale=FS, src=[1])
sc(2, TOWN([unit("castle", "프랑스 수비대", "blue", 0), ring("castle", 0.18, "미끼", "#ffd400", on="미끼에"), dash_b(FR_COME, on="본대가")]), legend=LEG_F, scale=FS)
sc(2, FIELD([FLX(on="길목에서"), LOCK("field", 0.2, "흐로닝어 들판")]), legend=LEG_F, scale=FS)
next_act()

# ===== 제4막 · 사람이 고른 들판 =====
MID.append(nid())
sc(1, FIELD([LOCK("field", 0.3)]), pauseBefore=0.5, chapter={"num": "제4막", "title": "사람이 고른 들판"}, date="1302. 7", legend=LEG_F, scale=FS, sfx=SW(0), src=[1])
sc(1, FIELD([LOCK("leie", on="레이에강이", text="레이에강 · 등 뒤")]), legend=LEG_F, scale=FS, src=[1])
sc(1, FIELD([badge("town", "도시 성벽", "#111", on="성벽이", dy=-50), badge("abbey", "흐로닝어 수도원", "#111", on="수도원이", dy=-50)]), legend=LEG_F, scale=FS, src=[1])
sc(2, FIELD([dict(line(GROEN, color=BROOK_C, on="흐로닝어 개울과"), glow=True), dict(line(GROTE, color=BROOK_C, on="큰 개울이죠"), glow=True),
             badge("brook1", "흐로닝어 개울", "#111", on="흐로닝어 개울과", dy=50), badge("brook2", "큰 개울", "#111", on="큰 개울이죠", dy=60)]), legend=LEG_F, scale=FS, src=[1, 3])
sc(3, BROOK([MUD_Z(on="진흙땅", t="진흙땅"), badge("brook1", "몇 걸음 폭", "#111", on="몇 걸음", dy=-50)]), legend=LEG_F, scale=BS, src=[1])
sc(1, BROOK([line(DITCH, on="도랑을", color="#c9a060"), badge("mud", "도랑 · 강물을 끌어들임", "#111", on="도랑을", dy=60)]), legend=LEG_F, scale=BS, src=[1])
sc(2, black("숨긴 구덩이?", "학자들 사이에서 의견이 엇갈린다"), src=[1, 3])
sc(3, FIELD([dict(zone(BOXZ, "상자", on="상자", color="#ffd400"), op=0.25), badge("leie", "강", "#111", on="세 면이", dy=0), badge("town", "벽", "#111", on="세 면이", dy=0),
             ring("mud", 0.25, "열린 곳 · 개울", "#ffd400", on="열린")]), legend=LEG_F, scale=FS)
sc(1, punch("말이 달릴 길이 없었다"))
sc(1, FIELD([FLX(at=0.2), FRX(at=0.6)]), legend=LEG_F, scale=FS)
sc(2, FIELD([FLX(), badge("fl_pos", "거의 다 걸어서 싸우는 시민군", FL_C, on="시민군이었죠", dy=-70)], counters=[cnt(9000, "명", "플랑드르군 · 추정", on="구천")]), legend=LEG_F, scale=FS, src=[1, 4])
sc(2, ph("goedendag", pos="50% 50%", marks=[mk("고덴닥", 0.5, 0.12, "고덴닥이라는")]), label=plabel("goedendag"), src=[4])
sc(2, text("고덴닥", "yellow", "이름은 '좋은 하루'에서 왔다는 이야기도"))
sc(2, ai("flemish_line", lower={"date": "1302년 7월", "title": "플랑드르 시민군", "sub": "고덴닥 · 긴 창 · 석궁"}), label=DRAMA, src=[1, 4])
sc(2, cmp("프랑스군", "8천 남짓", "플랑드르군", "약 9천", "blue", "red"), src=[1])
sc(3, FIELD([FLX(), FRX(on="기사와"), badge("fr_pos", "불스캄프의 승자 · 로베르", FR_C, on="승자", dy=60)], counters=[cnt(2500, "기", "프랑스 기사 · 기병", on="이천오백")]), legend=LEG_F, scale=FS, src=[1, 4])
sc(3, ai("knight_mounted", lower={"title": "말 · 사람 · 쇠", "sub": "합치면 700kg 넘게 · 추정"}), label=DRAMA)
sc(3, ranks([5, 6, 6, 6, 6, 5], vs=[9, 10, 10, 10, 10, 9], title="기사들의 계산", labels=[{"text": "한 번 들이받으면", "x": 0.25, "y": 0.42}, {"text": "흩어진다?", "x": 0.75, "y": 0.42}]))
sc(1, TOWN([mark("fr_camp", "blue", text="프랑스 진영", on="남쪽에"), dash_b(FR_COME, on="진을")]), date="1302. 7 초", legend=LEG_F, scale=FS, src=[1])
sc(3, doc("브뤼헤 시 기록", ["1302년 7월 8~10일", "쿠르트레 군대에 고기 공급", "푸줏간 주인 얀 브레이델"], "기록", "research.md [7] 요지"), src=[7])
sc(2, FIELD([FLX(), mark("fr_camp", "blue", text="프랑스 진영"), dash_b(PROBE, on="둘레를"), badge("brook2", "물과 도랑", "#111", on="도랑이", dy=60)]), legend=LEG_F, scale=FS)
sc(4, checklist("로베르가 돌아가지 않은 이유", [{"text": "성 안 수비대가 버티기 어려움", "on": "첫째"}, {"text": "강 따라 돌면 며칠 더", "on": "둘째"}, {"text": "기사가 시민을 피한다? · 체면", "on": "체면이"}]))
sc(1, FIELD([FLX(), FRX(), blue_a(CH1, on="정면으로", w=1.1), blue_a(CH2, on="정면으로", w=1.1)]), legend=LEG_F, scale=FS)
next_act()

# ===== 제5막 · 물러나라는 명령 =====
MID.append(nid())
sc(3, FIELD([FLX(FL_ARC, on="늘어섭니다"), LOCK("leie", on="등지고", text="레이에강 · 등 뒤")]), pauseBefore=0.5, chapter={"num": "제5막", "title": "물러나라는 명령"},
   date="1302. 7. 11", clock="아침", legend=LEG_F, scale=FS, sfx=SW(0), src=[1])
sc(4, ph("goedendag", pos="60% 50%", marks=[mk("귀족도 말에서 내려 같은 줄에", 0.5, 0.12, "말에서")]), label=plabel("goedendag"), src=[4])
sc(3, ai("priest_blessing", lower={"date": "7월 11일 아침", "title": "싸움 전의 기도", "sub": "전해지는 이야기"}), label=DRAMA)
sc(4, checklist("플랑드르 지휘관들의 명령", [{"text": "포로를 잡지 말 것", "on": "첫째"}, {"text": "전리품에 손대지 말 것", "on": "둘째"}, {"text": "대열을 벗어나 쫓지 말 것", "on": "셋째"}]), src=[1, 4])
sc(3, text("몸값 = 목숨 보험", "yellow", "지면 포로 · 몸값 내면 풀려나는 기사의 규칙"))
sc(2, FIELD([FLX(FL_ARC), FRX(), badge("fl_pos", "보험을 찢다 · 포로 없음", FL_C, on="찢어", dy=-70)]), legend=LEG_F, scale=FS, src=[4])
sc(3, ai("war_council", lower={"date": "7월 11일", "title": "프랑스 진영의 마지막 회의", "sub": "대원수 라울 드 네슬"}), label=DRAMA)
sc(3, black("겁이 나는가?", "뒷날 연대기에 실린 일화"))
sc(3, FIELD([FLX(FL_ARC), FRX(), mark("fr_pos", "blue", text="대원수 네슬")]), legend=LEG_F, scale=FS,
   clip=CLIP("뒷날 연대기 일화 · 재구성", "내가 가는 곳까지\n그대는 [[따라오지도 못할 것]]이오", on="내가"))
sc(2, FIELD([FLX(FL_ARC), FRX(), INF(), blue_a(XB_FR, on="화살을", w=0.8)]), legend=LEG_F, scale=FS, sfx=FAR(0.4), src=[1, 4])
sc(1, BROOK([FLX(FL_ARC), INF(), dash_r(XB_FL, on="물러납니다")]), legend=LEG_F, scale=BS, src=[1])
sc(2, FIELD([FLX(FL_ARC), INF(), badge("fl_pos", "꿈쩍 않는 대열", FL_C, on="방패를", dy=-70)]), legend=LEG_F, scale=FS, src=[1])
sc(2, BROOK([FLX(FL_ARC), INF(FR_INF_X, on="건너기"), badge("mud", "프랑스 쪽으로 기우는 듯", FR_C, on="기우는", dy=60)]), legend=LEG_F, scale=BS, src=[4])
sc(2, punch("보병은 물러나라"))
sc(3, BROOK([FLX(FL_ARC), INF(FR_INF_X), badge("mud", "기병이 건널 자리가 없다", FR_C, on="자리가", dy=60)]), legend=LEG_F, scale=BS, src=[1])
sc(3, FIELD([FLX(FL_ARC), FRX(), INF(FR_INF_X), badge("fr_pos", "영광은 기사의 것", FR_C, on="영광은", dy=60)]), legend=LEG_F, scale=FS)
sc(2, BROOK([FLX(FL_ARC), INF(FR_INF_X), dash_b(INF_BACK, on="물러나는"), blue_a(CH1, on="말을", w=1.0), clash("mud", on="밟혔다고", size=0.7)]), legend=LEG_F, scale=BS, src=[1])
sc(1, FIELD([FLX(FL_ARC), FRX(), blue_a(CH1, 0.2, 1.3), blue_a(CH2, 0.3, 1.3)], counters=[cnt(2300, "기", "돌격하는 기병", on="이천삼백")]), legend=LEG_F, scale=FS, sfx=PING(0.3), src=[1])
next_act()

# ===== 제6막 · 진흙에 멈춘 돌격 =====
MID.append(nid())
sc(3, BROOK([FLX(FL_ARC), FRX([[3.2726, 50.8246], [3.2806, 50.8242]], at=0), badge("mud", "속도가 뚝", FR_C, on="속도가", dy=60)]), pauseBefore=0.5,
   chapter={"num": "제6막", "title": "진흙에 멈춘 돌격"}, legend=LEG_F, scale=BS, sfx=SW(0) + FAR(0.6), src=[1, 4])
sc(2, BROOK([FLX(FL_ARC), FRX([[3.2728, 50.8258], [3.2804, 50.8254]], at=0), blue_a(CH1, 0, 1.0), blue_a(CH2, 0, 1.0)]), legend=LEG_F, scale=BS, src=[1])
sc(3, ai("scattered_charge", lower={"date": "7월 11일", "title": "흩어진 돌격", "sub": "개울을 건넌 다음"}), label=DRAMA, src=[4])
sc(3, BROOK([FLX(FL_ARC), FRX([[3.2730, 50.8262], [3.2802, 50.8258]], at=0), clash("gap", on="창과", size=1.0), badge("fl_pos", "창 · 고덴닥", FL_C, on="고덴닥이", dy=-60)]),
   legend=LEG_F, scale=BS, src=[1])
sc(1, ph("chest", pos="50% 75%", kb="out", marks=[mk("쓰러지는 기사들", 0.5, 0.12, "떨어진")]), label=plabel("chest"), src=[1])
sc(3, FIELD([FLX(FL_ARC), FRX([[3.2730, 50.8262], [3.2802, 50.8258]], at=0), badge("fl_pos", "포로 없음", FL_C, on="명령뿐이었죠", dy=-70)]), legend=LEG_F, scale=FS, src=[4])
sc(2, doc("브라반트 기사들의 일화", ["프랑스 편 브라반트 기사들", "플랑드르 말로 '사자여'를 외침", "박차를 단 사람은 살려 주지 않음"], "일화", "The Low Countries [4] 요지"), src=[4])
sc(3, FIELD([FLX(FL_ARC), RESX(on="예비대가"), red_a([[3.2768, 50.8290], [3.2768, 50.8272]], on="메웁니다", w=1.0), unit("reserve", "예비대 · 얀 판 레네서", "red", 0.6)]), legend=LEG_F, scale=FS, src=[1])
sc(3, ranks([5, 4, 3, 3, 4, 5], vs=[10, 11, 12, 12, 11, 10], title="두꺼운 대열", labels=[{"text": "흩어진 기사", "x": 0.25, "y": 0.42}, {"text": "등을 받쳐 주는 시민군", "x": 0.75, "y": 0.42}]))
sc(2, BROOK([FLX(FL_ARC), FRX([[3.2730, 50.8262], [3.2802, 50.8258]], at=0), ring("mud", 0.12, "앞은 창 · 뒤는 진흙", "#ffd400", on="갇힌")]), legend=LEG_F, scale=BS, src=[1])
sc(3, FIELD([FLX(FL_ARC), blue_a(ART, on="다시", w=1.2), clash("right", on="찢었다고", size=0.9), mark("right", "blue", text="로베르 다르투아", on="끌려")]), legend=LEG_F, scale=FS, src=[4])
sc(1, ph("battle2", pos="50% 50%"), label=plabel("battle2"), src=[1])
sc(4, doc("이 들판에서 쓰러진 프랑스 지휘부", ["로베르 다르투아 · 총사령관", "라울 드 네슬 · 대원수", "원수 2명", "피에르 플로트 · 옛 총독 샤티용"], "전사", "research.md [1] 요지"), src=[1])
sc(2, TOWN([unit("castle", "프랑스 수비대", "blue", 0), blue_a(SORTIE, on="뛰쳐나옵니다", w=1.0), clash("block", on="막았죠", size=0.7)]), legend=LEG_F, scale=FS, src=[1])
sc(2, FIELD([FLX(FL_ARC), mark("rear", "blue", text="프랑스 후위 700"), dash_b(REAR_GO, on="짐"), mark("baggage", "blue", text="짐 마차", on="짐")]), legend=LEG_F, scale=FS, src=[1])
sc(2, FIELD([FLX(FL_ARC), red_a(PURSUE, on="쫓았습니다", w=1.2)], counters=[cnt(10, "km", "추격", on="십 킬로미터", fmt="0")]), legend=LEG_F, scale=FS, src=[1])
sc(1, FIELD([FLX(FL_ARC)], counters=[cnt(1000, "명+", "프랑스 기사 · 귀족 전사", on="천 명이")]), clock="해 질 무렵", legend=LEG_F, scale=FS, src=[1, 4])
sc(2, FIELD([FLX(FL_ARC), badge("fl_pos", "이름난 귀족 75명 · 플랑드르 전사 수백", FR_C, on="일흔다섯", dy=-70)]), legend=LEG_F, scale=FS, src=[1, 4])
next_act()

# ===== 제7막 · 답 =====
sc(3, ai("spurs_collect", lower={"date": "1302년 7월 12일", "title": "금빛 박차", "sub": "기사의 신분 표시"}), label=DRAMA, pauseBefore=0.5,
   chapter={"num": "제7막", "title": "답"}, date="1302. 7. 12", sfx=SW(0), src=[1, 4])
sc(2, TOWN([LOCK("church", on="성모", text="쿠르트레 성모 교회")], counters=[cnt(500, "쌍", "교회에 내건 박차", on="오백")]), legend=LEG_F, scale=FS, src=[1])
sc(1, TOWN([LOCK("castle", on="항복합니다", text="쿠르트레 성 · 항복")]), date="1302. 7. 13", legend=LEG_F, scale=FS, src=[1])
sc(2, m("europe", "field", BASE() + [FLX(FL_ARC), LOCK("mud", 0.2, "진흙 개울")], flight=["europe", "flanders", "field"], flightDur=3.0, tilt=16), legend=LEG_F, scale=FS)
sc(3, FIELD([FLX(FL_ARC), ring("mud", 0.3, "속도를 빼앗은 땅", "#ffd400", on="속도를")] + [dict(x, glow=True) for x in BRK()]), legend=LEG_F, scale=FS)
sc(2, FIELD([FLX(FL_ARC), RESX(), ring("fl_pos", 0.45, "한 덩어리", "#ffd400", on="덩어리로")]), legend=LEG_F, scale=FS)
sc(2, BROOK([FLX(FL_ARC), INF(FR_INF_X), dash_b(INF_BACK, 0.1), blue_a(CH1, on="뛰어든", w=1.1), blue_a(CH2, on="뛰어든", w=1.1)]), legend=LEG_F, scale=BS)
sc(1, punch("기사는 자기 싸움 방식에 졌다"))
sc(2, FLA([ZFL(), LOCK("mons", on="몽상페벨에서"), clash("mons", on="꺾습니다", size=0.8)]), date="1304", legend=LEG, scale="50 km", src=[1])
sc(1, FLA([ZFL(color=FR_C), badge("fl_c", "무거운 배상금", FR_C, on="배상금을", dy=60)]), date="1305", legend=LEG, scale="50 km", src=[1])
sc(1, FLA([LOCK("roosebeke", 0.1), blue_a([[3.005, 50.925], [3.26, 50.83]], on="박차를", w=1.0), clash("courtrai", on="불태웁니다", size=0.8)]), date="1382", legend=LEG, scale="50 km", src=[1])
sc(2, EUR([LOCK("oxford", on="잉글랜드의", text="옥스퍼드 · 스탠턴 세인트 존")]), date="1905", legend=LEG, scale="200 km", src=[8])
sc(2, ph("chest", pos="50% 50%", marks=[mk("고덴닥을 든 시민들", 0.5, 0.12, "고덴닥을")]), label=plabel("chest"), src=[8])
sc(2, ph("goedendag", pos="50% 45%", kb="out", marks=[mk("옥스퍼드 뉴 칼리지 소장", 0.5, 0.12, "옥스퍼드의")]), label=plabel("goedendag"), src=[8])
sc(2, ph("broel", pos="50% 50%", marks=[mk("장인 조합 · 시의회에", 0.5, 0.12, "조합이")]), label=plabel("broel"), src=[4])
sc(1, ph("monument", pos="50% 35%", marks=[mk("600주년 기념상", 0.5, 0.12, "육백")]), label=plabel("monument"), src=[9])
sc(2, ph("monument", pos="50% 40%", kb="out", marks=[mk("7월 11일 · 플랑드르 공동체 기념일", 0.5, 0.12, "기념일입니다")]), label=plabel("monument"), src=[1])
sc(2, text("땅을 고르고 대열을 지키면", "yellow", "걷는 사람도 말 탄 기사를 이긴다"))
sc(1, globe([3.3, 50.8], [-3.94, 56.09], [[3.27, 50.83], [0.5, 53.5], [-3.94, 56.09]],
            [{"ll": [3.27, 50.83], "text": "쿠르트레 · 1302"}, {"ll": [-3.94, 56.09], "text": "배넉번 · 1314", "on": "스코틀랜드였습니다"}], on="스코틀랜드였습니다", dur=3.6, zoom={"to": 2.4, "at": 0.1, "dur": 1.6}))
sc(1, {"type": "endcard", "title": "쿠르트레 들판에 쓰러진 모든 이들을 기억하며", "q": pin("monument")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))


# ===== 재연 그림 — 실사풍 시네마틱 재연 (지도사 표준 4-5항 · Cloudflare FLUX 무료 엔진) =====
RE = "Cinematic photorealistic historical reenactment, 1302 AD Flanders, flat green meadows with brooks and muddy ditches near a medieval brick town on a river, summer overcast light, natural film color, 35mm documentary still, "
FRS = "early 14th century French knights in mail hauberks and surcoats with great helms and heater shields on heavy barded warhorses, plain blue pennants"
FLS = "early 14th century Flemish town militia in padded jackets and iron caps holding long spiked wooden clubs and long pikes in a dense formation, plain red and yellow banners"
END = ", people seen from behind or at a distance, faces not identifiable, no blood, no gore, no modern national flags, no text, no letters, no captions, no logos, no readable symbols, no religious figures depicted."
AI = {
    "charge_knights": RE + "morning, thousands of " + FRS + " charging at full gallop across a wide flat meadow toward a dense dark line of town militia, seen from a high distance" + END,
    "spurs_church": RE + "inside a dim brick gothic church, hundreds of pairs of gilded golden knight spurs hanging on cords from a wooden beam, candlelight, no people" + END,
    "young_king": RE + "1285 Paris, a tall young French king in a blue royal mantle seen from behind standing in a stone palace hall before kneeling courtiers" + END,
    "robert_artois": RE + "1297, an older French nobleman in mail and a blue surcoat on a warhorse surveying a coastal marsh battlefield, seen from behind at a distance" + END,
    "bruges_welcome": RE + "1301 spring, a richly dressed crowd of wealthy medieval burghers and their wives in colorful silk gowns lining a brick street of Bruges as a royal procession passes, seen from far behind" + END,
    "guild_leaders": RE + "inside a medieval Flemish weavers' workshop with large wooden looms at night, a group of craftsmen and butchers gathered around a table by candlelight, seen from behind" + END,
    "rebels_night": RE + "night, armed townsmen with clubs and torches gathering in a field outside the brick walls and gate of a medieval city, seen from behind" + END,
    "matins_street": RE + "dawn, a narrow medieval brick street in Bruges with armed townsmen knocking on wooden doors, smoke and torchlight, seen from far behind" + END,
    "militia_guilds": RE + "a medieval Flemish town square where weavers, butchers and dyers in work clothes take up long spiked clubs and pikes from a cart, seen from behind" + END,
    "flemish_line": RE + "a long dense formation of " + FLS + " standing behind a muddy brook, a medieval town and church tower behind them, seen from behind and above" + END,
    "knight_mounted": RE + "a single heavily armored French knight on a huge barded warhorse standing still in a meadow, seen from the side at a distance, scale and weight emphasized" + END,
    "priest_blessing": RE + "morning, a priest in plain robes walking along the front of a kneeling dense formation of town militia with pikes raised, seen from far behind" + END,
    "war_council": RE + "inside a large blue campaign tent, French noblemen in mail arguing around a table with a map, seen from far behind" + END,
    "scattered_charge": RE + "French knights on horseback struggling out of a muddy brook in disorder, horses stumbling in the mud, a dense wall of long pikes and spiked clubs waiting just ahead, seen from a distance" + END,
    "spurs_collect": RE + "the morning after a battle, townsmen in work clothes gathering gilded golden spurs into baskets on a muddy meadow by a brook, seen from far behind, no bodies visible" + END,
    # 썸네일 배경: 2026-11-28 사용자 지시 — 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright daylight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Courtrai 1302. Seen from a high aerial angle: French knights in shining armor with blue pennants charging on horseback into a muddy brook and getting stuck, on the near green bank a huge dense formation of Flemish townsmen militia with long spiked clubs and pikes and red and yellow banners waiting, a medieval brick town with a church tower by a river in the distance. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags.",
    "thumb_bg2": "Epic historical war illustration, bright daylight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: armored French knights with blue pennants and their horses stuck knee deep in a muddy brook in front of a wall of Flemish townsmen holding long spiked wooden clubs and pikes. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags.",
    "thumb_bg3": "Epic historical war illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 close shot. Scene: hundreds of shining golden knight spurs piled and hanging in a bright medieval church, sunlight through stained glass windows, a sense of triumph. No people, no text, no letters, no logos, no watermark, no frame, no borders.",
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
# target_sec: 승현 eleven_v3 실측(EP12 7,563자 = 18:47 → 초당 약 6.7자) → 미리보기 실측으로 갱신
board = {"title": "기사를 진흙에 묻었다: 쿠르트레 황금 박차 전투", "subtitle": "직조공과 푸줏간 주인들이 유럽 최강 기사단을 꺾은 날 · 1302년",
         "lang": "ko", "sub_max": 28, "voice": "0mlAtfsvMzFpppUuNWkV", "tts_model": "eleven_v3", "tempo": 1.0, "max_pause": 0.65,
         "look": "archive", "sub_style": "dark", "map_tone": "day", "card_max": 0.25,
         "tts_mode": "act", "style": 2, "sfx_policy": "doc", "bgm_rel_db": -24, "sync_limit": 0.5,
         "target_sec": round(chars / 6.7), "midrolls": MID, "land": LAND, "places": P, "views": V, "music": music, "ai_images": AI, "scenes": S}
(HERE / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
types = collections.Counter(s["visual"]["type"] for s in S)
CARD = {"text", "black", "document", "compare", "bars", "checklist", "reasons", "punch", "quotes"}
print("scenes", len(S), "chars", chars, "target", board["target_sec"], "mid", MID, "chap", [sid(i) for i in chap],
      "ai", len(AI), "pins", len(PINS), dict(types))
print("map %.0f%% · card %.0f%%" % (100 * types["map"] / len(S), 100 * sum(types[k] for k in CARD) / len(S)))
