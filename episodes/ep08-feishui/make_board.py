# EP08 (한국어 《격전의 세계사》) 비수대전 (383) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식(look archive · sub_style dark · map_tone day · date/clock/legend · clip · 지도 60%↑ · 글자 카드 25%↓)
#       + DocuKit(research.md · src · globe · weapon · punch · counters · stamp · ring) + 승현 eleven_v3 · tempo 1.0 · max_pause 0.65 + 롱폼·후킹·말투 표준
# 막 번호: Act 1 = 콜드 오프닝(0~60초), Act 2~7 = 본편 → 장면 "act" 1~7 = act1.mp3~act7.mp3
# 전장: 비수(오늘날 물길 없음 · 안휘성 수현 옛 수양 동쪽에서 회수로 흘러들던 강) — 근접 지도의 강·진영·팔공산·협석·낙간 위치는 모식(추정)
# EP07 교훈 반영: 근접 지도 진영 zone은 작고 옅게(phalanx 띠가 주인공) · weapon 장면 없음 · 장면 date를 막마다 다시 지정
# 재연 그림은 실사풍 시네마틱 재연(지도사 표준 4-5항) — 얼굴이 알아보이지 않게, 글자 없음, 피 표현 없음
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
SUBS = [
    ("삼백팔십삼년", "383년"), ("삼백팔십이년", "382년"), ("삼백팔십사년", "384년"), ("삼백팔십오년", "385년"), ("삼백오십칠년", "357년"),
    ("삼백칠십삼년", "373년"), ("삼백칠십육년", "376년"), ("삼백칠십오년", "375년"), ("삼백칠십구년", "379년"), ("삼백칠십년", "370년"),
    ("사세기", "4세기"), ("십일월", "11월"), ("시월", "10월"), ("오월", "5월"), ("팔월", "8월"),
    ("보병 육십만", "보병 60만"), ("기병 이십칠만", "기병 27만"), ("팔십칠만", "87만"), ("삼십만 오천 명", "30만 5천 명"), ("이천칠백 명", "2,700명"),
    ("군사 팔만", "군사 8만"), ("북부병 팔만", "북부병 8만"), ("근위 기병 삼만", "근위 기병 3만"), ("모용수의 삼만", "모용수의 3만"),
    ("삼십만이었죠", "30만이었죠"), ("십만이었는데요", "10만이었는데요"), ("오만으로", "5만으로"), ("수군 오천", "수군 5천"), ("군사 오만을", "군사 5만을"),
    ("정예병 오천을", "정예병 5천을"), ("양성의 오만", "양성의 5만"), ("만 오천에", "1만 5천에"),
    ("팔천 명만", "8천 명만"), ("팔천 명과", "8천 명과"), ("팔천 기병", "8천 기병"), ("기병 팔천을", "기병 8천을"),
    ("백만", "100만"), ("열 배", "10배"), ("천 리", "1천 리"), ("열에 일고여덟이", "10명 중 7~8명이"),
    ("사 년 뒤", "4년 뒤"), ("사 년 만에", "4년 만에"), ("이 년 만이었죠", "2년 만이었죠"), ("십 년 만에", "10년 만에"),
    ("백칠십오 년", "175년"), ("이백여 년", "200여 년"), ("마흔이", "40이"),
]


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
    """정면 전열 대열 (Hook.tsx PhalanxTroops) — profile: 열마다 대열 깊이 · gr = 앞쪽(파랑 = 동진군) · pe = 상대(빨강 = 전진군)"""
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


# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-01)
PH = {
    "wangmeng": ("File:Wang Meng, WuShuangPu (1694, 1996).jpg", "왕맹 · 청나라 『무쌍보』 판화 (1694년)", ("왕맹", "청나라 판화")),
    "xiean": ("File:Guo Xu - Portrait of Xie An (undated).jpg", "사안 초상 · 명나라 곽후 그림", ("사안", "명나라 그림")),
    "xiean_statue": ("File:Statue of xie an.JPG", "사안 석상 · 푸젠성 장저우", ("사안 석상", "오늘날")),
    "tongfei": ("File:Tongfei Gate, Shou County.jpg", "오늘날 수현 옛 성의 성문 · 옛 수양 (성벽은 송나라 때)", ("수현 옛 성", "옛 수양 · 오늘날")),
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
    # --- 중국 전역 ---
    "changan": [108.94, 34.27, "장안 · 전진의 서울"], "xianyang": [108.71, 34.33, "함양"], "luoyang": [112.45, 34.62, "낙양"],
    "ye": [114.38, 36.3, "업 · 전연의 서울"], "chengdu": [104.07, 30.67, "촉 · 오늘날 쓰촨"], "guzang": [102.64, 37.93, "전량"],
    "dai": [111.8, 40.4, "대나라"], "xiangyang": [112.14, 32.04, "양양"], "jiangling": [112.19, 30.35, "강릉"],
    "jiankang": [118.78, 32.06, "건강 · 동진의 서울"], "guangling": [119.42, 32.39, "광릉"], "xiangcheng": [114.88, 33.45, "항성"],
    "shouyang_r": [116.79, 32.56, "수양"], "feishui_r": [116.83, 32.6, "비수"], "qiang": [106.6, 35.2, "강족"], "xianbei": [115.0, 37.6, "선비족"],
    "chibi": [113.63, 29.86, "적벽 · 208년"], "salsu": [125.6, 39.6, "살수 · 다음 편"], "yellow_s": [113.8, 34.4, "황하 남쪽"],
    # --- 수양 일대 (모식) ---
    "shouyang": [116.79, 32.565, "수양 · 오늘날 수현"], "xiashi": [116.81, 32.668, "협석"], "luojian": [117.08, 32.7, "낙간"],
    "bagong": [116.875, 32.635, "팔공산"], "jin_camp": [116.858, 32.585, "동진 진영"], "qin_camp": [116.812, 32.585, "전진 진영"],
    "ford": [116.833, 32.585, "비수 나루"], "rear": [116.8, 32.6, "대열 뒤쪽"], "huai_n": [116.75, 32.75, "회수 북쪽"],
}
V = {
    "china": {"center": [111.5, 33.5], "span": 17.0}, "north": {"center": [110.5, 35.6], "span": 11.0},
    "huai": {"center": [115.6, 32.9], "span": 6.2}, "shou": {"center": [116.9, 32.62], "span": 0.62}, "field": {"center": [116.835, 32.592], "span": 0.13},
}
LAND = {"home": ["156"], "foreign": ["408", "410", "392", "496", "704", "418", "104", "158"]}

# --- 강 (개략) ---
YANGTZE = [[104.6, 28.8], [106.5, 29.55], [108.4, 30.8], [110.4, 31.0], [111.29, 30.7], [111.75, 30.42], [112.2, 30.3], [112.4, 29.73], [112.88, 29.82],
           [113.13, 29.47], [113.4, 29.67], [113.6, 29.89], [113.92, 29.99], [114.05, 30.17], [114.28, 30.57], [114.89, 30.4], [115.08, 30.22],
           [115.55, 29.85], [116.0, 29.72], [116.22, 29.74], [117.05, 30.52], [118.0, 31.3], [118.78, 32.06], [119.45, 32.2], [120.5, 31.95], [121.5, 31.4]]
HAN = [[110.3, 32.75], [111.5, 32.6], [112.14, 32.04], [112.26, 31.72], [112.58, 31.17], [112.95, 30.65], [113.45, 30.37], [113.9, 30.45], [114.27, 30.56]]
YELLOW = [[103.8, 36.1], [105.2, 37.5], [106.5, 39.2], [107.0, 40.8], [109.5, 40.6], [111.0, 40.3], [110.6, 38.0], [110.4, 35.6], [110.3, 34.6],
          [112.4, 34.85], [113.6, 34.9], [114.8, 35.0], [116.0, 35.9], [117.0, 36.7], [118.9, 37.7]]
HUAI = [[113.2, 32.4], [114.5, 32.45], [115.6, 32.45], [116.3, 32.45], [116.55, 32.5], [116.72, 32.6], [116.8, 32.652], [116.848, 32.666], [116.92, 32.66],
        [117.0, 32.655], [117.08, 32.71], [117.2, 32.9], [117.6, 33.0], [118.2, 33.1], [118.7, 33.3], [119.2, 33.6]]
FEI = [[117.15, 31.95], [117.0, 32.2], [116.9, 32.4], [116.865, 32.5], [116.845, 32.54], [116.833, 32.565], [116.83, 32.59], [116.835, 32.615], [116.842, 32.64], [116.848, 32.666]]
LUO = [[117.15, 32.45], [117.12, 32.58], [117.09, 32.66], [117.08, 32.71]]
RIVER = lambda path, at=0, on=None, color="#5aa0d8": dict({"k": "line", "path": path, "color": color, "glow": bool(on)}, **({"on": on} if on else {"at": at}))
RIVS = lambda: [RIVER(YANGTZE), RIVER(HAN), RIVER(YELLOW), RIVER(HUAI)]
LRIVS = lambda: [RIVER(HUAI), RIVER(FEI), RIVER(LUO)]
# --- 진군·행렬 (개략) ---
COLUMN = [[108.94, 34.27], [110.5, 34.45], [112.45, 34.62], [113.7, 34.0], [114.88, 33.45]]
TO_SHOU = [[114.88, 33.45], [115.6, 33.05], [116.3, 32.75], [116.79, 32.6]]
FU_RONG = [[114.88, 33.45], [115.9, 32.9], [116.55, 32.62], [116.78, 32.58]]
JIN_UP = [[119.42, 32.39], [118.5, 32.6], [117.6, 32.75], [117.15, 32.72]]
HUAN = [[112.19, 30.35], [112.2, 31.3], [112.14, 31.95]]
TO_XIANG = [[108.94, 34.27], [110.4, 33.4], [111.6, 32.5], [112.1, 32.08]]
TO_YAN = [[108.94, 34.27], [111.0, 35.2], [113.2, 35.9], [114.3, 36.25]]
TO_SHU = [[108.94, 34.27], [107.2, 33.0], [105.6, 31.8], [104.15, 30.72]]
TO_JIANKANG = [[108.94, 34.27], [112.5, 33.6], [115.8, 32.8], [118.7, 32.1]]
FLEE = [[116.79, 32.565], [116.7, 32.65], [116.62, 32.8], [116.5, 33.1], [115.6, 33.6], [113.5, 34.3], [112.45, 34.62]]
HOME = [[116.79, 32.565], [117.5, 32.4], [118.2, 32.2], [118.75, 32.07]]
NORTHGO = [[118.6, 32.4], [117.6, 33.5], [116.5, 34.4], [115.5, 34.95]]
# --- 수양 일대 (모식) ---
SHOU_Z = [[116.775, 32.552], [116.805, 32.552], [116.808, 32.578], [116.775, 32.58], [116.775, 32.552]]
BAGONG_Z = [[116.852, 32.618], [116.885, 32.612], [116.905, 32.632], [116.89, 32.652], [116.86, 32.648], [116.852, 32.618]]
LUO_FENCE = [[117.06, 32.69], [117.1, 32.71]]
XIASHI_RUN = [[116.79, 32.56], [116.8, 32.62], [116.81, 32.66]]
LETTER_X = [[116.81, 32.668], [116.9, 32.69], [117.0, 32.69]]
ENVOY = [[116.8, 32.57], [116.855, 32.585]]
LIU_GO = [[117.4, 32.75], [117.2, 32.72], [117.1, 32.705]]
LIU_BEHIND = [[117.18, 32.66], [117.12, 32.74], [117.06, 32.73]]
LUO_FLEE = [[117.08, 32.7], [117.07, 32.75], [117.04, 32.8]]
JIN_ADV = [[117.08, 32.7], [117.0, 32.66], [116.92, 32.63], [116.87, 32.6]]
QIN_LINE = [[116.818, 32.545], [116.818, 32.625]]
JIN_LINE = [[116.848, 32.565], [116.848, 32.608]]
CROSS = [[[116.848, 32.575], [116.81, 32.575]], [[116.848, 32.595], [116.81, 32.595]], [[116.848, 32.59], [116.825, 32.61]]]
ROUT = [[[116.81, 32.57], [116.775, 32.6]], [[116.81, 32.595], [116.78, 32.635]], [[116.805, 32.58], [116.77, 32.57]]]
HALF = [[116.81, 32.588], [116.828, 32.588]]

LOCK = lambda p, at=0.3, text=None, on=None: dict({"k": "lock", "p": p, "text": text if text is not None else P[p][2]}, **({"on": on} if on else {"at": at}))
badge = lambda p, t, c="#111", at=0.3, dy=-70, on=None: dict({"k": "badge", "p": p, "text": t, "color": c, "dy": dy}, **({"on": on} if on else {"at": at}))
red_a = lambda path, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": "red", "width": w}, **({"on": on} if on else {"at": at}))
blue_a = lambda path, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": "blue", "width": w}, **({"on": on} if on else {"at": at}))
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
WINDS = lambda at=0: [{"id": "wind", "at": at}]
FAR = lambda at=0: [{"id": "artillery_far", "at": at, "db": -32}]
HUD = lambda big, sub=None, sub2=None, at=0.0, color=None, on=None: dict({"big": big, "count": False}, **({"sub": sub} if sub else {}), **({"sub2": sub2} if sub2 else {}),
                                                                         **({"on": on} if on else {"at": at}), **({"color": color} if color else {}))
CLIP = lambda source, t, on=None, at=0.3, pos=None, rec=True: dict({"source": source, "text": t, "recreated": rec}, **({"on": on} if on else {"at": at}), **({"pos": pos} if pos else {}))

QIN_C = "#c9242c"
JIN_C = "#1f5fbf"
GREEN = "#4f7a45"


def QIN(run=0, on=None, at=0, depth=None, **kw):
    """비수 서쪽 기슭 전진 대열 — face 1 = 동쪽(강) · run 음수 = 서쪽으로 물러남"""
    d = {"k": "phalanx", "path": QIN_LINE, "depth": depth or [9, 12, 14, 14, 14, 12, 9], "face": 1, "px": 4, "color": "red", "at": at}
    if run:
        d.update(run=run, **({"runOn": on} if on else {"runAt": at + 0.2}))
    d.update(kw)
    return d


def JIN(run=0, on=None, at=0, **kw):
    """비수 동쪽 기슭 동진 대열 — face -1 = 서쪽(강) · run 양수 = 강을 건넘"""
    d = {"k": "phalanx", "path": JIN_LINE, "depth": [4, 5, 5, 5, 4], "face": -1, "px": 4, "color": "blue", "at": at}
    if run:
        d.update(run=run, **({"runOn": on} if on else {"runAt": at + 0.2}))
    d.update(kw)
    return d


FBASE = lambda: LRIVS() + [zone(SHOU_Z, None, 0, color="#8a7a5a"), zone(BAGONG_Z, None, 0, color=GREEN)]
FIELD = lambda items, tilt=32, **kw: m("field", "field", FBASE() + items, tilt=tilt, **kw)
ARMIES = lambda: [QIN(), JIN()]
SHOU = lambda items, tilt=22, **kw: m("shou", "shou", LRIVS() + [zone(BAGONG_Z, None, 0, color=GREEN)] + items, tilt=tilt, **kw)
HUAIV = lambda items, tilt=14, **kw: m("huai", "huai", RIVS() + [RIVER(FEI)] + items, tilt=tilt, **kw)
CHINA = lambda items, tilt=10, **kw: m("china", "china", RIVS() + items, tilt=tilt, **kw)
NORTH = lambda items, tilt=12, **kw: m("north", "north", RIVS() + items, tilt=tilt, **kw)
LEG = [{"icon": "enemy", "text": "전진군", "color": QIN_C}, {"icon": "ally", "text": "동진군", "color": JIN_C}]
LEG_R = LEG + [{"icon": "line", "text": "회수 · 비수", "color": "#5aa0d8"}]
QUESTION = "조금만 물러나 달라는\n부탁 하나가 어떻게\n100만 대군을 무너뜨렸을까"
# 영역 (개략)
QINZ = [[101.0, 33.0], [104.0, 31.5], [108.0, 32.3], [111.5, 32.3], [114.5, 32.4], [117.5, 33.2], [120.5, 36.5], [122.0, 40.5], [118.0, 42.0], [111.0, 41.5], [104.0, 40.0], [100.0, 37.5], [101.0, 33.0]]
JINZ = [[104.5, 27.0], [108.0, 28.5], [111.5, 31.6], [114.5, 31.9], [117.0, 32.4], [120.8, 32.6], [121.8, 30.5], [119.5, 26.5], [111.0, 24.5], [106.0, 24.5], [104.5, 27.0]]
GUANZ = [[106.2, 33.8], [110.4, 33.6], [110.6, 35.6], [106.5, 35.8], [106.2, 33.8]]
YANZ = [[112.8, 34.6], [119.5, 34.8], [121.5, 39.5], [118.0, 41.5], [113.0, 40.0], [112.8, 34.6]]
SHUZ = [[102.5, 29.0], [107.5, 29.0], [108.5, 32.6], [104.0, 33.0], [102.5, 29.0]]
LIANGZ = [[98.5, 36.0], [103.5, 35.5], [104.5, 38.5], [99.5, 40.0], [98.5, 36.0]]
DAIZ = [[109.5, 39.5], [114.0, 39.6], [114.5, 42.0], [110.0, 42.0], [109.5, 39.5]]
SHARDS = [([[112.8, 34.8], [119.0, 35.0], [120.5, 39.0], [114.0, 40.0]], "후연", "#7a4fa0"), ([[106.2, 33.8], [109.0, 33.8], [109.3, 35.8], [106.5, 35.8]], "후진", "#a06a2f"),
          ([[108.5, 36.0], [112.0, 36.0], [112.5, 38.5], [109.0, 38.5]], "서연", "#2f7a7a"), ([[99.0, 36.0], [104.0, 35.5], [104.5, 38.5], [99.5, 40.0]], "후량", "#7a7a2f")]

# ===== 제1막 · 콜드 오프닝 (0~10초 사건 직격 → 모순 3단 → X 반전 → 중앙 질문 카드 → 타이틀) =====
sc(2, m("china", "field", FBASE() + [QIN(at=0.45), LOCK("ford", 2.2, "비수")], flight=["china", "huai", "shou", "field"], flightDur=5.0, hud=True, tilt=30),
   date="383. 겨울", legend=LEG_R, scale="1 km",
   hook={"hud": [HUD("383년 겨울", "중국 회수 남쪽 · 비수", "오늘날 안휘성 수현 근처", on="비수입니다")]}, sfx=SW(0) + PING(2.0), src=[1])
sc(1, ai("qin_host"), label=DRAMA, src=[1])
sc(1, FIELD([QIN(), badge("qin_camp", "보병 60만 · 기병 27만", QIN_C, on="육십만과", dy=-80)]),
   hook={"hud": [HUD("87만", "『진서』에 남은 전진군", "보병 60만 + 기병 27만", color="#FF3B30", on="이십칠만이었는데요")]}, src=[1, 3])
sc(2, ai("fujian_boast"), label=DRAMA, clip=CLIP("『진서』 · 부견의 말", "채찍을 강에 던지면\n그 [[흐름도 끊을]] 수 있다", on="채찍만", pos="right"), src=[3, 12])
sc(1, ranks([3] * 5, [10] * 16, title="동진군 대 전진군", labels=[{"text": "8만", "x": 0.5, "y": 0.45, "color": "blue", "on": "팔만이"}]),
   hook={"hud": [HUD("8만", "동진 북부병", "사석 · 사현", color="#1f5fbf", on="팔만이")]}, src=[1])
sc(1, punch("10배", "기록 속 숫자로 따지면"), src=[1])
sc(3, FIELD(ARMIES() + [dash_b([[116.85, 32.6], [116.815, 32.6]], on="편지가")], clip=CLIP("사현의 편지 · 『진서』", "진을 [[조금만]] 뒤로 물려 주시오\n우리가 건너가 승부를 내겠소", on="편지가")), src=[1])
sc(1, ai("fujian_river"), label=DRAMA, src=[1])
sc(2, FIELD(ARMIES() + [ring("ford", 0.6, "반쯤 건너오면", QIN_C, on="반쯤")]), src=[1])
sc(1, ai("retreat_flags"), label=DRAMA, src=[1])
sc(2, FIELD([QIN(-70, "무너져"), JIN(), mark("rear", "red", text="주서", on="졌다"), badge("rear", "진나라 군대가 졌다", QIN_C, on="졌다", dy=-80)]), sfx=FAR(0.3), src=[1])
sc(1, ai("night_flight"), label=DRAMA, sfx=WINDS(0.2), src=[6])
sc(2, black("외침 한마디에 무너졌다?", "정말 그랬을까"), hook={"neg": {"text": "외침 한마디에 무너졌다", "on": "외침", "xOn": "그랬을까요"}})
sc(1, FIELD(ARMIES(), tilt=28), hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "한 발 물러섰다", "sub": "비수대전 · 383년", "at": 0, "q": pin("tongfei")}, flash=True)
next_act()

# ===== 제2막 · 북쪽의 천왕 =====
sc(2, NORTH([zone(GUANZ, None, 0.2, color="#a06a2f"), zone(YANZ, None, 0.35, color="#7a4fa0"), zone(LIANGZ, None, 0.5, color="#7a7a2f"), zone(DAIZ, None, 0.65, color="#2f7a7a")]),
   chapter={"num": "제2막", "title": "북쪽의 천왕"}, date="4세기", legend=LEG_R, scale="300 km", sfx=SW(0))
sc(3, NORTH([zone(GUANZ, "전진 · 저족", on="전진이었죠", color=QIN_C), badge("changan", "적은 수가 다수를 다스린 나라", "#111", on="다스리는", dy=-70)]), src=[1])
sc(1, ai("fujian_young", lower={"date": "357년", "title": "부견", "sub": "전진의 천왕"}), label=DRAMA, date="357", src=[10])
sc(2, ph("wangmeng", pos="50% 30%", marks=[mk("왕맹", 0.5, 0.1, "왕맹이라는")]), label=plabel("wangmeng"), src=[9])
sc(1, NORTH([zone(GUANZ, None, 0, color=QIN_C), LOCK("changan", on="나랏일을")]))
sc(2, ai("changan_street", lower={"date": "4세기", "title": "장안", "sub": "길에 떨어진 물건도 줍지 않았다"}), label=DRAMA)
sc(1, NORTH([zone(GUANZ, None, 0, color=QIN_C), LOCK("changan", 0.1), badge("changan", "밖으로", QIN_C, on="밖으로", dy=60)]))
sc(1, NORTH([zone(GUANZ, None, 0, color=QIN_C), red_a(TO_YAN, on="전연을", w=1.2), zone(YANZ, "전연", on="전연을", color=QIN_C)]), date="370", src=[1])
sc(1, CHINA([zone(GUANZ, None, 0, color=QIN_C), zone(YANZ, None, 0, color=QIN_C), red_a(TO_SHU, on="촉", w=1.2), LOCK("chengdu", on="촉")]), date="373", src=[1])
sc(1, CHINA([zone(GUANZ, None, 0, color=QIN_C), zone(YANZ, None, 0, color=QIN_C), zone(SHUZ, None, 0, color=QIN_C),
             zone(LIANGZ, "전량", on="전량과", color=QIN_C), zone(DAIZ, "대", on="대나라까지", color=QIN_C)]), date="376", src=[10])
sc(1, CHINA([zone(QINZ, "전진 · 북쪽 통일", on="모인", color=QIN_C)], stamp={"text": "북방 통일", "on": "모인", "x": 0.5, "y": 0.42, "rot": -6}), sfx=PING(0.8), src=[1])
sc(2, text("항복한 적에게 높은 자리", "yellow", "죽이지 않고 품는다"))
sc(1, ai("murong_chui", lower={"date": "370년 뒤", "title": "모용수", "sub": "전연의 왕족 · 부견의 장군"}), label=DRAMA, src=[13])
sc(2, NORTH([zone(GUANZ, None, 0, color=QIN_C), badge("ye", "선비 · 모용수", "#7a4fa0", at=0.1, dy=-60), badge("qiang", "강족 · 요장", "#a06a2f", on="요장도", dy=60)]), src=[1])
sc(2, ai("wangmeng_deathbed", lower={"date": "375년", "title": "왕맹의 마지막", "sub": "전해지는 유언"}), label=DRAMA, date="375", src=[2, 11])
sc(4, doc("왕맹의 유언", ["동진은 구석에 있으나 정통을 이은 나라", "제가 죽은 뒤에도 동진을 치지 마십시오", "걱정할 것은 나라 안의 선비와 강족"], "경고", "『진서』 왕맹전 · 전승"), src=[2, 11])
sc(1, punch("적은 안에 있다", "왕맹의 경고"))
sc(2, ph("wangmeng", pos="50% 30%", marks=[mk("따르지 않은 경고", 0.5, 0.1, "따르지")]), label=plabel("wangmeng"))
sc(2, CHINA([zone(QINZ, None, 0, color=QIN_C), red_a(TO_XIANG, on="양양을", w=1.2), LOCK("xiangyang", on="양양을", text="양양 · 379년"),
             badge("xiangyang", "주서 사로잡힘", JIN_C, on="주서가", dy=60)]), date="379", src=[1])
sc(1, ai("zhuxu_captive", lower={"date": "379년", "title": "주서", "sub": "양양을 지키던 동진 장수"}), label=DRAMA, src=[3, 16])
sc(2, HUAIV([LOCK("feishui_r", on="비수에서", text="비수 · 4년 뒤")]))
sc(1, CHINA([zone(QINZ, None, 0, color=QIN_C), zone(JINZ, "동진", on="동진 하나뿐", color=JIN_C)]))
sc(2, CHINA([zone(QINZ, None, 0, color=QIN_C), zone(JINZ, None, 0, color=JIN_C), dash_r(TO_JIANKANG, on="남쪽만"), badge("jiankang", "이제 남쪽만", QIN_C, on="남쪽만", dy=-70)]))
next_act()

# ===== 제3막 · 채찍으로 강을 막겠다 =====
sc(2, ai("court_council", lower={"date": "382년 겨울", "title": "장안의 회의", "sub": "동진을 치겠다"}), label=DRAMA, pauseBefore=0.5,
   chapter={"num": "제3막", "title": "채찍으로 강을 막겠다"}, date="382 겨울", sfx=SW(0), src=[12])
sc(1, CHINA([zone(QINZ, None, 0, color=QIN_C), zone(JINZ, None, 0, color=JIN_C), LOCK("changan", 0.2, "장안 · 싸늘한 반응")]))
sc(2, CHINA([zone(JINZ, None, 0, color=JIN_C), RIVER(YANGTZE, on="장강이라는", color="#7fc4ff"), badge("jiankang", "석월: 장강이 있다", "#111", on="장강이라는", dy=-70)]), src=[12])
sc(2, ai("fujian_boast", kb="out"), label=DRAMA, clip=CLIP("『진서』 · 부견의 말", "채찍을 강에 던지면\n그 [[흐름도 끊을]] 수 있다", on="채찍을", pos="right"), src=[3, 12])
sc(1, text("투편단류", "yellow", "채찍을 던져 강물을 끊는다"), src=[12])
sc(1, CHINA([zone(QINZ, None, 0, color=QIN_C), LOCK("changan", 0.1, "반대가 이어지다")]))
sc(3, doc("부융의 반대", ["오랜 싸움에 군사는 지쳤다", "백성은 전쟁을 꺼린다", "선비와 강족이 서울 가까이에 가득하다"], "반대", "『진서』 · 부융의 말"), src=[15])
sc(2, cmp("왕맹 · 375년", "선비와 강족을 경계하라", "부융 · 382년", "선비와 강족이 서울 곁에", "red", "red"), src=[15])
sc(1, ai("monk_daoan", lower={"date": "382년", "title": "도안", "sub": "부견이 아끼던 스님"}), label=DRAMA, src=[13])
sc(2, NORTH([LOCK("ye", on="모용수였죠", text="모용수 · 전연의 왕족")]), src=[13])
sc(1, ai("murong_chui", kb="out"), label=DRAMA, clip=CLIP("『진서』 · 모용수의 말", "[[폐하의 뜻대로]] 하십시오\n신하들 말을 들을 필요가 없습니다", on="폐하의", pos="right"), src=[13])
sc(2, black("모용수의 속마음", "기록에는 없다"))
sc(3, CHINA([zone(QINZ, None, 0, color=QIN_C), zone(JINZ, None, 0, color=JIN_C), blue_a(HUAN, on="양양을", w=1.2), unit("xiangyang", "전진 5만", "red", 0.1),
             badge("xiangyang", "막아 내다", QIN_C, on="막아", dy=60)], counters=[cnt(100000, "명", "환충의 동진군", on="십만이었는데요")]), date="383. 5", src=[1])
sc(2, punch("동진은 약하다", "부견의 확신"))
sc(3, ai("conscription", lower={"date": "383년", "title": "끌려 나온 장정들", "sub": "기록마다 다른 동원 비율"}), label=DRAMA, src=[1, 15])
sc(2, CHINA([zone(QINZ, None, 0, color=QIN_C), red_a(COLUMN, on="출발합니다", w=1.3)],
            counters=[cnt(600000, "명", "보병", on="육십만에"), cnt(270000, "명", "기병", on="이십칠만")]), date="383. 8", src=[1, 3])
sc(1, ranks([10] * 16, title="장안을 떠난 대군", labels=[{"text": "근위 기병 3만", "x": 0.5, "y": 0.42, "color": "red", "on": "삼만이"}]), src=[1])
sc(2, CHINA([zone(QINZ, None, 0, color=QIN_C), line(COLUMN, on="천 리나", color="#ff5a4a"), badge("luoyang", "앞뒤 1천 리", QIN_C, on="천 리나", dy=-70)]), src=[3])
sc(2, CHINA([line(COLUMN, 0, "#ff5a4a"), LOCK("xiangcheng", on="항성에", text="항성 · 부견"), LOCK("xianyang", on="함양에", text="함양 · 양주 군사")]))
sc(1, punch("100만 = 흩어진 행렬", "한자리에 모인 군대가 아니었다"))
sc(2, HUAIV([red_a(FU_RONG, on="부융이", w=1.3), unit("xiangcheng", "부견 본대", "red", 0.1)], counters=[cnt(300000, "명", "부융의 선봉", on="삼십만이었죠")]), src=[1, 16])
sc(1, HUAIV([LOCK("jiankang", on="건강은")]), legend=LEG_R, scale="100 km")
sc(3, ph("xiean", pos="50% 18%", marks=[mk("사안", 0.5, 0.1, "사안이었는데요"), mk("동산재기", 0.5, 0.2, "동산재기라는")]), label=plabel("xiean"), src=[4, 16])
sc(1, ai("xie_xuan", lower={"date": "383년", "title": "사현", "sub": "사안의 조카"}), label=DRAMA, src=[16])
sc(3, ai("beifu_army", lower={"date": "383년", "title": "북부병", "sub": "북쪽에서 내려온 피난민의 군대"}), label=DRAMA, src=[15])
sc(1, HUAIV([blue_a(JIN_UP, on="회수로", w=1.2), LOCK("guangling", 0.1, "광릉 · 북부병")], counters=[cnt(80000, "명", "북부병", on="팔만을")]), src=[1])
sc(3, ph("xiean_statue", pos="50% 30%"), label=plabel("xiean_statue"), clip=CLIP("『진서』 사안전 · 사안의 말", "이미 다 [[생각해 두었다]]", on="이미", pos="right"), src=[4])
sc(4, ai("go_villa", lower={"date": "383년", "title": "별장의 바둑", "sub": "마음이 콩밭에 가 있던 사현"}), label=DRAMA, src=[4, 16])
next_act()

# ===== 제4막 · 낙간의 오천 =====
MID = [nid()]
sc(2, SHOU([red_a([[116.72, 32.78], [116.76, 32.64], [116.79, 32.575]], on="회수를", w=1.3), LOCK("shouyang", on="수양을")]), pauseBefore=0.5,
   chapter={"num": "제4막", "title": "낙간의 오천"}, date="383. 10", legend=LEG_R, scale="5 km", sfx=SW(0), src=[3])
sc(1, SHOU([LOCK("shouyang", 0, "수양 · 전진"), dash_b(XIASHI_RUN, 0.1), LOCK("xiashi", on="협석이라는")], counters=[cnt(5000, "명", "동진 수군", on="오천은")]), src=[3])
sc(3, SHOU([LOCK("shouyang", 0, "수양 · 전진"), unit("luojian", "양성 5만", "red", 0.1, pulse=True), LOCK("luojian", on="낙간이라는"),
            line(LUO_FENCE, on="울타리를", color="#ffd400")], counters=[cnt(50000, "명", "양성의 군사", on="오만을")]), src=[3])
sc(1, ai("xiashi_hunger", lower={"date": "383년 10월", "title": "협석에 갇힌 수군", "sub": "떨어진 식량"}), label=DRAMA, src=[3])
sc(2, SHOU([LOCK("xiashi", 0, "협석"), dash_b(LETTER_X, on="편지를"), mark("luojian", "red", text="가로챈 편지", on="손에")]), src=[3])
sc(3, doc("부융의 보고", ["적은 군사가 적다", "식량이 떨어졌다", "지금 빨리 치면 된다"], "기회", "『진서』 · 부융이 부견에게"), src=[3])
sc(3, HUAIV([unit("xiangcheng", "대군은 항성에", "red", 0.1, pulse=True), red_a(TO_SHOU, on="팔천", w=1.4)], counters=[cnt(8000, "명", "부견의 경기병", on="팔천")]), src=[1, 3])
sc(2, ai("fujian_ride", lower={"date": "383년 10월", "title": "경기병 8천", "sub": "맨 앞으로 달려간 황제"}), label=DRAMA, src=[1])
sc(2, punch("첫 번째 단추", "100만 대군의 황제가 맨 앞에"))
sc(2, SHOU([LOCK("shouyang", 0, "수양 · 부견"), dash_r(ENVOY, on="보냅니다"), LOCK("jin_camp", on="주서였죠", text="사신 · 주서")]), src=[3])
sc(1, ai("zhuxu_envoy", lower={"date": "383년 10월", "title": "주서", "sub": "항복을 권하러 간 사신"}), label=DRAMA, src=[3])
sc(4, SHOU([LOCK("jin_camp", 0, "동진 진영"), badge("jin_camp", "모이기 전에 선봉을", JIN_C, on="선봉을", dy=-70)],
           clip=CLIP("『자치통감』 · 주서의 말", "100만이 다 모이면 [[당해 낼 수 없다]]\n모이기 전에 선봉을 치라", on="만약")), src=[3, 5])
sc(2, black("항복을 권하러 간 사람이", "공격 날짜를 잡아 주다"))
sc(3, ai("zhuxu_envoy", kb="out"), label=DRAMA, src=[16])
sc(2, SHOU([blue_a(LIU_GO, on="낙간으로", w=1.3), unit("luojian", "양성 5만", "red", 0)], counters=[cnt(5000, "명", "유뢰지의 정예병", on="오천을")]), date="383. 11", src=[1, 3])
sc(2, ranks([3] * 4, [10] * 14, title="유뢰지 5천 대 양성 5만", labels=[{"text": "10배", "x": 0.5, "y": 0.42, "color": "red", "on": "열 배"}]), src=[1, 5])
sc(1, punch("이번엔 동진이 10배 적었다"))
sc(2, SHOU([unit("luojian", "양성 5만", "red", 0), blue_a(LIU_GO, 0.1, 1.3), clash("luojian", on="들이치죠"), dash_b(LIU_BEHIND, on="뒤로")]), sfx=FAR(0.3), src=[3])
sc(1, ai("luojian_night", lower={"date": "383년 11월", "title": "낙간의 밤", "sub": "양성이 쓰러지다"}), label=DRAMA, src=[4, 5])
sc(2, SHOU([clash("luojian", 0, 0.8), dash_r(LUO_FLEE, on="달아나다")], counters=[cnt(15000, "명", "전진군 전사 (기록)", on="만 오천에")]), src=[1, 5])
sc(2, SHOU([blue_a(JIN_ADV, on="물길과", w=1.3), LOCK("bagong", on="동쪽 기슭에", text="팔공산 아래 · 동진 진영")]), src=[4])
sc(1, FIELD(ARMIES() + [RIVER(FEI, color="#7fc4ff", on="비수"), badge("ford", "비수 하나", "#111", on="비수", dy=-80)]), legend=LEG_R, scale="1 km")
next_act()

# ===== 제5막 · 풀과 나무가 병사로 보이다 =====
MID.append(nid())
sc(2, ph("tongfei", pos="50% 50%", marks=[mk("옛 수양 · 오늘날 수현", 0.5, 0.1, at=0.1)]), label=plabel("tongfei"), pauseBefore=0.5,
   chapter={"num": "제5막", "title": "풀과 나무가 병사로 보이다"}, date="383. 11", sfx=SW(0), src=[4])
sc(2, ai("wall_view", lower={"date": "383년 11월", "title": "수양성 위의 부견과 부융", "sub": "강 건너 동진 진영"}), label=DRAMA, src=[7])
sc(2, FIELD(ARMIES() + [badge("jin_camp", "반듯한 동진 진영", JIN_C, on="반듯하게", dy=-70)]), legend=LEG_R, scale="1 km", src=[7])
sc(2, FIELD(ARMIES() + [zone(BAGONG_Z, "팔공산", on="팔공산이", color="#6fae5f"), badge("bagong", "사람처럼 보이는 풀과 나무", GREEN, on="사람처럼", dy=-70)]), src=[7])
sc(1, ai("bagong_grass", lower={"date": "383년 11월", "title": "팔공산", "sub": "풀과 나무가 사람처럼 보였다"}), label=DRAMA, src=[7])
sc(2, FIELD(ARMIES(), clip=CLIP("『진서』 부견재기", "이 또한 [[만만찮은 적]]인데\n어찌 약하다 했느냐", on="이것도")), src=[7])
sc(1, text("초목개병", "yellow", "풀과 나무가 모두 병사로 보이다"), src=[7])
sc(1, ai("bagong_grass", kb="out"), label=DRAMA)
sc(3, FIELD(ARMIES() + [LOCK("shouyang", on="수양성과", text="수양성 · 전진"), LOCK("jin_camp", on="팔공산 아래", text="동진 진영")]))
sc(1, FIELD(ARMIES() + [RIVER(FEI, color="#7fc4ff", on="비수가"), RIVER(HUAI, color="#7fc4ff", on="회수로")]))
sc(2, FIELD(ARMIES() + [ring("ford", 0.35, "건너는 쪽이 불리하다", "#ffd400", on="불리한")]))
sc(2, HUAIV([unit("shouyang_r", "전진", "red", 0), dash_r(TO_SHOU, on="대군이"), badge("xiangcheng", "계속 내려오는 대군", QIN_C, on="대군이", dy=-60)]), legend=LEG_R, scale="100 km", src=[1])
sc(1, punch("시간은 동진의 적"))
sc(4, doc("사현의 편지", ["강가에 바짝 붙어 진을 쳤으니 오래 버티려는 것", "진을 조금 물려 우리가 건너게 하라", "함께 승부를 가리자"], "제안", "『진서』 · 사현이 부융에게"), src=[1])
sc(1, text("좁은 골목 말고 넓은 마당에서", "yellow", "사현의 제안"))
sc(4, FIELD(ARMIES() + [badge("qin_camp", "막으면 이긴다", QIN_C, on="많고", dy=-80), line([[116.832, 32.55], [116.832, 32.62]], on="강을 막고", color="#ffd400")]), src=[1])
sc(2, black("부견은 왜", "적의 부탁을 들어주려 했을까"))
sc(1, FIELD(ARMIES() + [red_a(HALF, on="반쯤", w=1.2), badge("ford", "반쯤 건넜을 때", QIN_C, on="반쯤", dy=-80)]), src=[1])
sc(2, cmp("병법의 기본", "반쯤 건넌 적을 쳐라", "부견의 계산", "일부러 반쯤 건너게 하자", "blue", "red"), src=[1])
sc(2, FIELD(ARMIES() + [LOCK("qin_camp", on="찬성하죠", text="부융 · 찬성")]), src=[1])
sc(2, ranks([12] * 18, title="강가의 수십만 대군", labels=[{"text": "여러 민족이 뒤섞인 대열", "x": 0.5, "y": 0.4, "color": "red", "on": "뒤섞인"}]))
next_act()

# ===== 제6막 · 진나라 군대가 졌다 =====
MID.append(nid())
sc(1, FIELD(ARMIES(), tilt=30), pauseBefore=0.5, chapter={"num": "제6막", "title": "진나라 군대가 졌다"}, date="383. 11", legend=LEG_R, scale="1 km", sfx=SW(0), src=[1])
sc(1, FIELD([QIN(-45, "후퇴"), JIN()]), src=[1])
sc(1, ai("retreat_flags", kb="out"), label=DRAMA)
sc(1, FIELD([QIN(-45, at=0), JIN(), badge("qin_camp", "영문 모를 후퇴", QIN_C, on="영문을", dy=-80)]))
sc(2, FIELD([QIN(-70, at=0), JIN(), badge("rear", "뒤쪽은 설명이 없다", QIN_C, on="설명이", dy=-80)]))
sc(1, text("꽉 찬 경기장", "yellow", "앞사람이 갑자기 뒤로 쏟아지면"))
sc(2, ai("confused_ranks", lower={"date": "383년 11월", "title": "영문을 모르는 뒤쪽 병사들", "sub": "무슨 일이야?"}), label=DRAMA)
sc(1, FIELD([QIN(-90, at=0), JIN(), {"k": "shock", "pts": [[116.81, 32.56], [116.8, 32.585], [116.81, 32.61]], "period": 0.8, "size": 0.8, "on": "번져"}]))
sc(2, ai("zhuxu_shout", lower={"date": "383년 11월", "title": "진나라 군대가 졌다", "sub": "대열 뒤쪽의 외침"}), label=DRAMA, sfx=FAR(0.4), src=[1])
sc(2, FIELD([QIN(-90, at=0), JIN(), mark("rear", "blue", text="주서", on="주서였습니다"), badge("rear", "항복을 권하러 왔던 사신", JIN_C, on="권하러", dy=-80)]), src=[1])
sc(1, punch("진나라 군대가 졌다", "그 말을 그대로 믿다"))
sc(1, FIELD([QIN(-170, "도망으로", at=0), JIN()]), sfx=FAR(0), src=[1])
sc(1, FIELD([QIN(-170, at=0), JIN(90, "강을")] + [blue_a(p, on="강을", w=1.2) for p in CROSS[:2]], counters=[cnt(8000, "명", "사현 · 사염 · 환이의 정예 기병", on="팔천을")]), src=[1])
sc(2, FIELD([QIN(-170, at=0), JIN(90, at=0), badge("ford", "반쯤 건넜을 때?", QIN_C, on="반쯤", dy=-80)]), src=[1])
sc(2, ai("fu_rong_fall", lower={"date": "383년 11월", "title": "부융", "sub": "말이 쓰러지다"}), label=DRAMA, src=[1])
sc(2, black("선봉 대장 부융 전사", "붙잡을 사람이 없었다"), src=[1])
sc(2, FIELD([JIN(90, at=0)] + [dash_r(p, 0.1 + 0.15 * i) for i, p in enumerate(ROUT)] + [clash("qin_camp", on="밟히며", size=0.8)]), src=[6])
sc(2, FIELD([JIN(90, at=0), RIVER(FEI, color="#d85a4a", on="비수가")] + [dash_r(p, 0) for p in ROUT],
            clip=CLIP("『진서』 사현전", "서로 밟고 물에 빠져 죽은 자가 셀 수 없어\n[[비수가 흐르지 않았다]]", on="물에")), src=[6])
sc(1, HUAIV([dash_r(FLEE, on="회수 북쪽으로"), badge("huai_n", "화살에 맞은 부견", QIN_C, on="화살에", dy=-60)]), legend=LEG_R, scale="100 km", src=[1])
sc(2, ai("night_flight", kb="out", lower={"date": "383년 겨울", "title": "갑옷을 버린 병사들", "sub": "밤에도 쉬지 않고"}), label=DRAMA, src=[6])
sc(2, text("풍성학려", "yellow", "바람 소리와 학 울음에도 놀라다"), sfx=WINDS(0), src=[6])
sc(1, HUAIV([dash_r(FLEE, 0)], clip=CLIP("『진서』 사현전", "굶주리고 얼어\n죽은 자가 [[열에 일고여덟]]", on="굶주림과")), src=[6])
sc(2, HUAIV([LOCK("jiankang", on="건강입니다")]))
sc(2, ai("go_letter", lower={"date": "383년 11월", "title": "사안의 바둑", "sub": "승전 편지가 도착하다"}), label=DRAMA, src=[8])
sc(2, ph("xiean", pos="50% 18%"), label=plabel("xiean"), src=[8])
sc(2, text("아이들이 적을 크게 깨뜨렸다더군", "yellow", "『세설신어』 · 사안의 말"), src=[8])
sc(3, ai("broken_clog", lower={"date": "383년 11월", "title": "부러진 나막신 굽", "sub": "『진서』 사안전"}), label=DRAMA, src=[8, 14])
sc(3, HUAIV([dash_b(HOME, on="돌아가"), LOCK("jiankang", on="고향으로", text="주서의 귀환")]), src=[16])
next_act()

# ===== 제7막 · 답 =====
sc(2, FIELD([QIN(-170, at=0), JIN(90, at=0)], tilt=28), hook={"question": {"text": QUESTION, "on": "어떻게", "kicker": "■ 답 ■"}}, pauseBefore=0.5,
   chapter={"num": "제7막", "title": "답"}, legend=LEG_R, scale="1 km", sfx=SW(0))
sc(2, CHINA([zone(QINZ, None, 0, color=QIN_C), line(COLUMN, 0, "#ff5a4a"), badge("luoyang", "1천 리에 흩어진 행렬", QIN_C, on="천 리에", dy=-70)]), src=[3])
sc(2, NORTH([badge("ye", "선비", "#7a4fa0", on="선비와", dy=-60), badge("qiang", "강족", "#a06a2f", on="강족", dy=60), badge("changan", "끌려온 사람들", "#111", on="끌려온", dy=-60)]), src=[1, 15])
sc(2, HUAIV([unit("xiangcheng", "대군", "red", 0.1, pulse=True), red_a(TO_SHOU, on="팔천", w=1.4)], counters=[cnt(8000, "명", "맨 앞의 경기병", on="팔천")]), src=[1])
sc(2, FIELD(ARMIES() + [zone(BAGONG_Z, "팔공산", on="팔공산", color="#6fae5f"), badge("shouyang", "먼저 무너진 마음", QIN_C, on="마음을", dy=-80)]), src=[7])
sc(2, FIELD([QIN(-110, "물러날", at=0), JIN()]), src=[1])
sc(1, FIELD([QIN(-110, at=0), JIN(), mark("rear", "blue", text="주서", on="주서라는")]), src=[1])
sc(3, punch("칼이 아니라 열쇠", "물러나 달라는 한마디"))
sc(2, NORTH([LOCK("luoyang", 0.2, "낙양")], counters=[cnt(30000, "명", "온전한 모용수 부대", on="삼만")]), date="383 겨울", src=[1])
sc(3, NORTH([dash_r([[116.79, 32.56], [114.88, 33.45], [112.45, 34.62]], on="낙양까지"), badge("luoyang", "한 번은 은혜를", "#7a4fa0", on="은혜를", dy=-60)]), src=[1, 13])
sc(2, NORTH([zone(YANZ, "후연 · 모용수", on="연나라를", color="#7a4fa0")]), date="384", src=[1])
sc(1, NORTH([zone(YANZ, None, 0, color="#7a4fa0"), badge("qiang", "요장도 등을 돌리다", "#a06a2f", on="요장도", dy=60)]), src=[1])
sc(3, NORTH([LOCK("changan", on="장안마저", text="장안 함락 · 385년"), badge("changan", "부견 최후", "#111", on="목숨을", dy=60)]), date="385", src=[1, 13])
sc(2, ph("wangmeng", pos="50% 30%", marks=[mk("10년 만에 들어맞은 경고", 0.5, 0.1, "십 년")]), label=plabel("wangmeng"))
sc(1, CHINA([zone(p, t, 0.1 + 0.15 * i, color=c) for i, (p, t, c) in enumerate(SHARDS)]), src=[1])
sc(2, CHINA([zone(JINZ, None, 0, color=JIN_C), blue_a(NORTHGO, on="황하", w=1.3), badge("yellow_s", "황하 남쪽을 되찾다", JIN_C, on="황하", dy=-60)]), src=[1])
sc(1, CHINA([zone(JINZ, "남조", on="남북조", color=JIN_C), zone(QINZ, "북조", on="남북조", color="#8a6a5a")]))
sc(2, CHINA([LOCK("chibi", on="적벽대전"), LOCK("shouyang_r", on="무너졌죠", text="비수 · 383년")]))
sc(2, cmp("적벽 · 208년", "불", "비수 · 383년", "말 한마디", "red", "blue"))
sc(4, doc("숫자 논쟁", ["『진서』 87만 · 진 쪽 역사책", "오늘날 학자들: 실제는 훨씬 적었다", "전투 자체가 부풀려졌다는 주장도"], "과장?", "research.md [1]"), src=[1])
sc(1, punch("큰 줄기는 사실", "큰 군대가 작은 군대에게 졌다"), src=[1])
sc(2, SHOU([LOCK("shouyang", on="수현", text="오늘날 안휘성 수현"), RIVER(FEI, color="#7fc4ff", on="비수라는")]), legend=LEG_R, scale="5 km", src=[1])
sc(1, ph("tongfei", pos="50% 50%", marks=[mk("옛 수양", 0.5, 0.1, "말들은")]), label=plabel("tongfei"))
sc(3, checklist("비수가 남긴 말", [{"text": "투편단류 · 채찍으로 강을 막는다", "on": "투편단류"}, {"text": "초목개병 · 풀과 나무가 병사로", "on": "초목개병"},
                                   {"text": "풍성학려 · 바람 소리 학 울음에도", "on": "풍성학려"}]), src=[3, 6, 7])
sc(2, FIELD([QIN(-170, at=0), JIN(90, at=0), badge("rear", "대열 안의 적", QIN_C, on="대열 안에", dy=-80)]))
sc(2, CHINA([LOCK("salsu", on="또 다른", text="또 다른 강")], counters=[cnt(305000, "명", "강을 건넌 수나라 군", on="삼십만")]))
sc(1, CHINA([LOCK("salsu", on="살수대첩", text="살수 · 다음 편")]))
sc(1, {"type": "endcard", "title": "비수의 강가에서 쓰러진 모든 이들을 기억하며", "q": pin("tongfei")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))

# ===== 재연 그림 — 실사풍 시네마틱 재연 (지도사 표준 4-5항 · Cloudflare FLUX 무료 엔진) =====
# ⚠️ EP05 교훈: "calm uncluttered darker area in the upper right" 문구는 검은 상자를 그리게 하므로 넣지 않음
RE = "Cinematic photorealistic historical reenactment, 383 AD Sixteen Kingdoms era China, Huai river plain in late autumn, natural film color, 35mm documentary still, "
QINS = "northern Former Qin soldiers and cavalry in lamellar armor with dark red banners"
JINS = "southern Eastern Jin soldiers in lamellar armor with dark blue banners"
END = ", people seen from behind or at a distance, faces not identifiable, no blood, no gore, no text, no letters, no captions, no logos, no readable symbols, no chinese characters."
AI = {
    "qin_host": RE + "an endless army camp of tents and banners on the west bank of a small river, " + QINS + " in countless ranks stretching to the horizon, grey winter sky" + END,
    "fujian_boast": RE + "a proud emperor in golden armor on horseback raising a horse whip above a wide river, a huge army of cavalry behind him, seen from behind" + END,
    "fujian_river": RE + "an emperor in golden armor on a horse on a riverbank looking across a narrow river at a smaller enemy army with blue banners on the far bank, seen from behind" + END,
    "retreat_flags": RE + "a dense mass of " + QINS + " beginning to step backwards, red banners tilting and turning back, dust rising, seen from a distance" + END,
    "night_flight": RE + "defeated soldiers without armor fleeing across a dark marshy field at night, reeds bending in the wind, cranes flying up from the reeds, cold moonlight" + END,
    "fujian_young": RE + "a young ruler in a dark red robe and crown standing on palace steps in Chang'an, officials bowing, seen from behind" + END,
    "changan_street": RE + "a calm orderly ancient city street in Chang'an with wooden houses, a dropped bundle lying untouched on the road, people walking past it" + END,
    "murong_chui": RE + "a tall Xianbei general in armor and fur collar standing among northern cavalry, seen from behind, a red banner nearby" + END,
    "wangmeng_deathbed": RE + "an old minister lying ill on a bed in a dim palace room, a young ruler in red robe kneeling beside him holding his hand, candlelight, seen from behind" + END,
    "zhuxu_captive": RE + "a captured southern general in blue robes being led out of a fallen city gate by northern soldiers, smoke behind, seen from behind" + END,
    "court_council": RE + "a palace hall with many kneeling officials in robes before a ruler on a raised throne, tense atmosphere, seen from the back of the hall" + END,
    "monk_daoan": RE + "an old Buddhist monk in a plain robe bowing before a ruler in a palace garden, autumn leaves, seen from behind" + END,
    "conscription": RE + "village men being gathered and lined up by soldiers on a dusty road, families watching from doorways, carts and spears" + END,
    "xie_xuan": RE + "a young southern general in armor and a blue cloak standing on a river embankment looking north, seen from behind" + END,
    "beifu_army": RE + "ranks of tough southern infantry with blue banners drilling on a field near a river, refugees' huts in the background" + END,
    "go_villa": RE + "two men in robes playing go on a wooden board in a mountain villa pavilion, guests watching, pine trees and mist, seen from the side at a distance" + END,
    "xiashi_hunger": RE + "exhausted southern soldiers on a rocky hill beside a river looking at empty rice sacks, small boats moored below, grey sky" + END,
    "fujian_ride": RE + "a small fast group of light cavalry with red banners galloping along a dusty country road toward a walled city, an emperor in golden armor at the front, seen from behind" + END,
    "zhuxu_envoy": RE + "a lone envoy in robes walking into an enemy army camp with blue banners, soldiers watching him, seen from behind" + END,
    "luojian_night": RE + JINS + " wading across a shallow river at night and charging a wooden palisade camp with torches, seen from a distance" + END,
    "wall_view": RE + "two men in armor standing on top of an ancient city wall looking across a narrow river at an orderly enemy camp below green hills, seen from behind" + END,
    "bagong_grass": RE + "a low green hill covered with dense bushes and trees and tall grass swaying in the wind under a grey sky, from far away the shapes look like rows of standing soldiers" + END,
    "confused_ranks": RE + "a crowded mass of soldiers being pushed backwards in confusion, dust and tilted spears and banners, men looking back over their shoulders, seen from behind" + END,
    "zhuxu_shout": RE + "chaos in a huge retreating army, one man at the rear raising his arm and shouting, soldiers turning to run, banners falling, seen from a distance" + END,
    "fu_rong_fall": RE + "a general's horse stumbling and falling among fleeing soldiers on a riverbank, dust cloud, cavalry with blue banners charging in the distance, seen from far away" + END,
    "go_letter": RE + "a calm elderly statesman in robes holding an unrolled letter beside a go board in a pavilion, a guest across the board leaning forward, seen from the side at a distance" + END,
    "broken_clog": RE + "close view of an old wooden high-soled clog with a broken tooth lying at a wooden doorway threshold of a traditional house, warm light" + END,
    # 썸네일 배경: 2026-11-28 사용자 지시 — 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright sunny daytime, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Fei River 383 AD in China. Seen from a high aerial angle: a narrow blue river runs through green plains. On the left bank a gigantic army with red banners is turning around and running away in total chaos, dust clouds rising, ranks breaking apart. On the right bank a much smaller disciplined army with blue banners and cavalry charges across the river. Green hills behind. No text, no letters, no logos, no watermark, no frame, no borders.",
    "thumb_bg2": "Epic historical war illustration, bright sunny daytime, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Fei River 383 AD. In the foreground ancient Chinese cavalry with blue banners splash across a shallow blue river at full gallop. In the middle distance a huge army with red banners has turned its back and flees in panic across the plain, banners falling. No text, no letters, no logos, no watermark, no frame, no borders.",
    "thumb_bg3": "Epic historical war illustration, bright sunny daytime, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a proud ancient Chinese emperor in shining golden armor on a white horse seen from behind, on a riverbank, looking at his own enormous army with red banners stretching to the horizon, which is suddenly turning back and breaking into chaos, across a narrow blue river a small army with blue banners. No text, no letters, no logos, no watermark, no frame, no borders.",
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
         {"id": "analysis", "from": sid(chap[3]), "to": sid(chap[4] - 1), "volume": 0.16},
         {"id": "march", "from": sid(chap[4]), "to": sid(chap[5] - 1), "volume": 0.17},
         {"id": "somber", "from": sid(chap[5]), "to": ids[-1], "volume": 0.16}]
(HERE / "photo_pins.json").write_text(json.dumps(PINS, ensure_ascii=False, indent=1), encoding="utf-8")
chars = sum(len(say(l)) for s in S for l in s["lines"])
# target_sec: 승현 eleven_v3 실측(EP05~07) 초당 약 6.5자 → 미리보기 실측으로 갱신
board = {"title": "한 발 물러섰다: 비수대전", "subtitle": "물러나 달라는 부탁이 100만 대군을 무너뜨린 날 · 383년",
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
