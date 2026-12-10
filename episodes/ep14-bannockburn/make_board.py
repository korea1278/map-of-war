# EP14 (한국어 《격전의 세계사》) 배넉번 전투 (1314) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식(look archive · sub_style dark · map_tone day · date/clock/legend/scale · clip · 지도 60%↑ · 글자 카드 25%↓)
#       + DocuKit(research.md · src · globe · punch · counters · ring) + 승현 eleven_v3 · tempo 1.0 · max_pause 0.65 + 롱폼·후킹·말투 표준
# 막 번호: Act 1 = 콜드 오프닝(0~60초), Act 2~7 = 본편 → 장면 "act" 1~7 = act1.mp3~act7.mp3
# 전장: 스털링 남쪽 뉴 파크·배넉번·카스(늪지) — 세션에서 새 지형 래스터를 열 수 없어(DEM 서버 차단) 배넉번·펠스트림·로마 길·양군은 모식(개략).
#       포스강은 EP12 stirling_zoom 래스터 강둑을 픽셀로 읽은 선을 재사용. 카스 가장자리(급경사)는 stirling_zoom 아래쪽 가장자리에서 약 -3.925°로 확인.
#       ⚠️ 미리보기 시트에서 bannock_zoom 래스터와 개울 선이 어긋나면 public/geo/bannock_zoom.webp 픽셀을 읽어 고칠 것 (EP12·EP13 교훈)
# 색: 잉글랜드군 빨강 · 스코틀랜드군 파랑 (EP12와 같게)
# 재연 그림은 실사풍 시네마틱 재연 — 얼굴이 알아보이지 않게, 글자 없음, 피 표현 없음, 오늘날 국기 없음

# 자막 표기(숫자) ← 낭독 문장(단어) — 긴 것부터 (사용자 지시: 자막 숫자는 숫자로)
SUBS_EP = [
    ("천삼백십사년 유월 이십사일", "1314년 6월 24일"), ("천삼백칠년 칠월 칠일", "1307년 7월 7일"), ("천삼백이십팔년", "1328년"), ("천삼백이십년", "1320년"),
    ("천삼백십사년", "1314년"), ("천삼백십삼년", "1313년"), ("천삼백십오년", "1315년"), ("천삼백오년", "1305년"), ("천구백육십사년", "1964년"),
    ("이월 십일", "2월 10일"), ("삼월 이십오일", "3월 25일"), ("유월 십구일", "6월 19일"), ("유월 이십사일", "6월 24일"), ("유월 이십삼일", "6월 23일"),
    ("유월 이십이일", "6월 22일"), ("에드워드 이세", "에드워드 2세"), ("에드워드 일세", "에드워드 1세"),
    ("이만 오천 명", "2만 5천 명"), ("일만 오천", "1만 5천"), ("육천에서 칠천 명", "6천~7천 명"), ("기병 이천", "기병 2천"), ("이천이었는데요", "2천이었는데요"),
    ("기병 삼백", "기병 300"), ("칠백 명", "700명"), ("오백 명", "500명"), ("기병 오백", "기병 500"), ("기사 오백", "기사 500"),
    ("오백을", "500을"), ("오백이", "500이"), ("오백도", "500도"), ("십육 년 전", "16년 전"), ("육 주 뒤", "6주 뒤"), ("일 년", "1년"),
    ("두 배", "2배"), ("두 명", "2명"), ("단 한 명", "단 1명"), ("팔 년 만에", "8년 만에"), ("육십 년쯤", "60년쯤"), ("칠백 주년", "700주년"),
    ("세 가지", "3가지"), ("열두 해 전", "12년 전"),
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




# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-10)
PH = {
    "statue": ("File:Robert the Bruce statue, Bannockburn - geograph.org.uk - 1538090.jpg", "배넉번의 로버트 브루스 기마상 · 필킹턴 잭슨 작 · 1964년", ("브루스 기마상", "1964년 · 배넉번")),
    "statue2": ("File:Robert The Bruce - geograph.org.uk - 1193766.jpg", "배넉번 유적지의 브루스 동상 · 2008년 촬영", ("브루스 동상", "오늘날")),
    "plaque": ("File:Bannockburn Monument plaque - geograph.org.uk - 1538086.jpg", "배넉번 기념비 명판 · 브루스가 깃발을 세운 자리", ("배넉번 기념비", "오늘날")),
    "castle": ("File:Stirlingcastle.jpg", "스털링 성 · 바위산 위의 성", ("스털링 성", "오늘날")),
    "addresses": ("File:Battle of Bannockburn - Bruce addresses troops.jpg", "싸움 전 병사들에게 말하는 브루스 · 20세기 초 삽화", ("배넉번 전투", "20세기 초 삽화")),
    "arbroath": ("File:Declaration of arbroath.jpg", "아브로스 선언 · 1320년 · 티닝엄 사본 복제", ("아브로스 선언", "1320년")),
    "abbey": ("File:Arbroath Abbey - geograph.org.uk - 3180.jpg", "아브로스 수도원 · 1320년 선언이 나온 곳", ("아브로스 수도원", "오늘날")),
    "wallace": ("File:Wfm wallace monument.jpg", "애비 크레이그 위의 월리스 기념탑 · 1869년 완공", ("월리스 기념탑", "오늘날")),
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
    # --- 브리튼 · 스코틀랜드 ---
    "stirling": [-3.937, 56.119, "스털링"], "berwick": [-2.004, 55.771, "버윅"], "dunbar": [-2.517, 56.0, "던바"],
    "falkirk": [-3.783, 55.999, "폴커크"], "dumfries": [-3.611, 55.07, "덤프리스"], "scone": [-3.404, 56.42, "스콘"],
    "methven": [-3.567, 56.415, "메스번"], "burgh": [-3.05, 54.92, "버러 바이 샌즈"], "london": [-0.128, 51.507, "런던"],
    "linlithgow": [-3.601, 55.977, "린리스고 성"], "edinburgh": [-3.200, 55.949, "에든버러 성"], "torwood": [-3.865, 56.035, "토우드 숲"],
    "arbroath": [-2.586, 56.559, "아브로스"], "carlisle": [-2.933, 54.892, "칼라일"], "scot_c": [-4.0, 56.9, "스코틀랜드"],
    "eng_c": [-1.6, 53.4, "잉글랜드"], "wales_c": [-3.7, 52.4, "웨일스"], "ire_c": [-7.6, 53.3, "아일랜드"], "highlands": [-4.8, 57.0, "고지대"],
    # --- 배넉번 근접 (모식 · 배넉번·펠스트림·로마 길·양군은 개략) ---
    "castle": [-3.9463, 56.1239, "스털링 성"], "newpark": [-3.937, 56.0945, "뉴 파크"], "ninians": [-3.939, 56.1065, "세인트 니니언스 교회"],
    "gillies": [-3.972, 56.1065, "길리스 힐"], "burn_lbl": [-3.950, 56.0858, "배넉번"], "carse": [-3.906, 56.1025, "카스 늪지"],
    "pel": [-3.914, 56.1100, "펠스트림 개울"], "forth": [-3.895, 56.1215, "포스강"], "road": [-3.926, 56.0800, "로마 길"],
    "duel": [-3.9325, 56.0912, "결투 자리"], "bohun": [-3.929, 56.0885, "헨리 드 보훈"], "bruce": [-3.935, 56.0932, "로버트 브루스"],
    "eng_van": [-3.926, 56.0830, "잉글랜드 선두"], "eng_camp": [-3.905, 56.1035, "잉글랜드 야영지"], "clif": [-3.918, 56.0990, "클리퍼드 · 보몬트"],
    "randolph": [-3.938, 56.1058, "랜돌프"], "intercept": [-3.927, 56.1060, "맞선 곳"], "ed_bruce": [-3.929, 56.0985, "에드워드 브루스"],
    "douglas": [-3.933, 56.1015, "더글러스"], "keith": [-3.946, 56.1035, "키스 기병 500"], "archers": [-3.908, 56.1065, "잉글랜드 궁수"],
    "gloucester": [-3.912, 56.1005, "글로스터 백작"], "eng_cav": [-3.908, 56.1020, "잉글랜드 기병"], "sco_line": [-3.920, 56.1020, "쉴트론"],
    "crush": [-3.902, 56.1000, "막힌 곳"], "seton": [-3.920, 56.0995, "알렉산더 시턴"], "folk": [-3.950, 56.1040, "하인과 짐꾼"],
    "pit1": [-3.9300, 56.0893, "구덩이"], "pit2": [-3.9312, 56.0905, "구덩이"], "pit3": [-3.9325, 56.0918, "구덩이"], "pit4": [-3.9282, 56.0898, "구덩이"],
    "pit5": [-3.9342, 56.0910, "구덩이"],
}
V = {
    "britain": {"center": [-2.8, 54.5], "span": 16.0}, "scot": {"center": [-3.6, 56.6], "span": 8.5},
    "south": {"center": [-3.0, 55.62], "span": 6.0}, "stir": {"center": [-3.55, 56.05], "span": 2.2},
    "area": {"center": [-3.928, 56.105], "span": 0.25}, "field": {"center": [-3.918, 56.100], "span": 0.12},
    "carse": {"center": [-3.910, 56.1015], "span": 0.08}, "duel": {"center": [-3.931, 56.0905], "span": 0.05},
}
LAND = {"home": ["826"], "foreign": ["372", "250"]}

ENG_C = "#c9242c"
SCO_C = "#1f5fbf"
RIVER_C = "#5aa0d8"
BURN_C = "#7fb8e0"

# --- 포스강 (EP12 stirling_zoom 래스터 강둑에서 읽은 선) ---
FORTH = [[-3.9832, 56.1424], [-3.9764, 56.1418], [-3.9742, 56.1396], [-3.9729, 56.1363], [-3.9695, 56.136], [-3.9674, 56.1387], [-3.9652, 56.1413], [-3.9609, 56.1426], [-3.9558, 56.1424], [-3.9515, 56.1401], [-3.9523, 56.1377], [-3.9571, 56.1356], [-3.9588, 56.1339], [-3.9571, 56.1322], [-3.9523, 56.1327], [-3.9455, 56.1327], [-3.9395, 56.132], [-3.9365, 56.1303], [-3.9356, 56.1277], [-3.9334, 56.1267], [-3.9292, 56.1267], [-3.927, 56.1286], [-3.9262, 56.131], [-3.927, 56.1332], [-3.9249, 56.1344], [-3.9206, 56.1345], [-3.9184, 56.1334], [-3.9197, 56.1317], [-3.9236, 56.1301], [-3.9244, 56.1272], [-3.9244, 56.1243], [-3.9283, 56.1238], [-3.9317, 56.1231], [-3.9313, 56.12], [-3.9283, 56.1191], [-3.9223, 56.1198], [-3.9163, 56.1207], [-3.915, 56.1243], [-3.9133, 56.1272], [-3.9094, 56.1289], [-3.9043, 56.1284], [-3.9021, 56.126], [-3.9056, 56.1234], [-3.9051, 56.1214], [-3.9008, 56.1212], [-3.8965, 56.1253], [-3.8914, 56.1303], [-3.8871, 56.1305], [-3.882, 56.1281], [-3.8785, 56.1234], [-3.8751, 56.1205], [-3.8682, 56.12]]
# --- 배넉번 · 펠스트림 (모식 · 서→동으로 흐르다 카스를 지나 포스강으로) ---
BANNOCK = [[-3.992, 56.0835], [-3.975, 56.0840], [-3.960, 56.0852], [-3.948, 56.0862], [-3.938, 56.0870], [-3.928, 56.0880], [-3.918, 56.0895], [-3.910, 56.0915],
           [-3.904, 56.0950], [-3.899, 56.1000], [-3.894, 56.1050], [-3.889, 56.1100], [-3.882, 56.1150], [-3.874, 56.1192]]
PEL = [[-3.936, 56.1095], [-3.928, 56.1090], [-3.920, 56.1093], [-3.912, 56.1100], [-3.904, 56.1112], [-3.896, 56.1135], [-3.889, 56.1155], [-3.882, 56.1175]]
ROAD = [[-3.920, 56.0700], [-3.924, 56.0800], [-3.929, 56.0878], [-3.934, 56.0935], [-3.938, 56.1000], [-3.940, 56.1065], [-3.944, 56.1150], [-3.9463, 56.1235]]
ESC = [[-3.926, 56.0900], [-3.923, 56.0970], [-3.921, 56.1030], [-3.924, 56.1090]]
WOODZ = [[-3.975, 56.0875], [-3.941, 56.0890], [-3.937, 56.0960], [-3.942, 56.1030], [-3.958, 56.1040], [-3.976, 56.0990]]
CARSEZ = [[-3.921, 56.0935], [-3.908, 56.0925], [-3.900, 56.0990], [-3.893, 56.1080], [-3.888, 56.1145], [-3.900, 56.1125], [-3.912, 56.1105], [-3.921, 56.1080], [-3.920, 56.1000]]
RILLS = [[[-3.916, 56.0985], [-3.909, 56.0990], [-3.902, 56.0985]], [[-3.917, 56.1045], [-3.908, 56.1048], [-3.897, 56.1060]]]
# --- 양군 (모식) ---
SCO_NP = [[-3.9395, 56.0925], [-3.9335, 56.0938]]   # 첫날 뉴 파크 들머리 · 남쪽을 봄
VAN = [[-3.9330, 56.0848], [-3.9245, 56.0838]]      # 첫날 잉글랜드 선두 · 북쪽을 봄
RAND = [[-3.9305, 56.1062], [-3.9255, 56.1062]]     # 랜돌프 쉴트론 · 남쪽을 봄
SCH = [[[-3.9235, 56.0972], [-3.9235, 56.1002]], [[-3.9228, 56.1010], [-3.9228, 56.1040]], [[-3.9242, 56.1047], [-3.9242, 56.1072]]]  # 둘째 날 쉴트론 3 · 동쪽을 봄
ENG_CAV = [[-3.9100, 56.1062], [-3.9100, 56.0975]]   # 둘째 날 잉글랜드 기병 · 서쪽을 봄
ENG_FOOT = [[-3.9030, 56.1052], [-3.9030, 56.0985]]  # 그 뒤 보병
# --- 화살표 ---
VAN_X = [[-3.925, 56.0780], [-3.928, 56.0840], [-3.931, 56.0895]]
VAN_BACK = [[-3.931, 56.0900], [-3.928, 56.0840], [-3.924, 56.0785]]
SCO_PUSH = [[-3.935, 56.0935], [-3.930, 56.0875]]
BOHUN_RUN = [[-3.929, 56.0885], [-3.9335, 56.0925]]
CLIF = [[-3.913, 56.0905], [-3.917, 56.0975], [-3.921, 56.1035], [-3.928, 56.1080], [-3.940, 56.1180], [-3.945, 56.1225]]
RAND_OUT = [[-3.938, 56.1068], [-3.929, 56.1062]]
SPLIT1 = [[-3.925, 56.1068], [-3.936, 56.1150], [-3.945, 56.1225]]
SPLIT2 = [[-3.924, 56.1052], [-3.916, 56.0965], [-3.912, 56.0910]]
NIGHT_X = [[-3.921, 56.0850], [-3.912, 56.0920], [-3.906, 56.1000]]
SETON = [[-3.905, 56.1035], [-3.918, 56.0995], [-3.934, 56.0955]]
SCO_DOWN = [[-3.937, 56.0990], [-3.926, 56.1015]]
GLOU = [[-3.909, 56.1010], [-3.921, 56.1018]]
ARCH_GO = [[-3.902, 56.1070], [-3.909, 56.1068], [-3.917, 56.1060]]
KEITH = [[-3.946, 56.1035], [-3.932, 56.1075], [-3.913, 56.1070]]
FOLK = [[-3.968, 56.1060], [-3.950, 56.1042], [-3.930, 56.1032]]
ED_FLEE = [[-3.906, 56.1035], [-3.925, 56.1110], [-3.940, 56.1190], [-3.9463, 56.1232]]
DROWN1 = [[-3.903, 56.1000], [-3.8965, 56.1010]]
DROWN2 = [[-3.902, 56.1090], [-3.893, 56.1180]]
# --- 넓은 지도 경로 (개략) ---
SCOTZ = [[-5.2, 55.3], [-2.1, 55.8], [-1.8, 57.6], [-3.0, 58.7], [-5.0, 58.6], [-6.3, 57.6], [-5.8, 56.0], [-5.2, 55.3]]
ENGZ = [[-2.1, 55.8], [-5.2, 55.3], [-3.2, 54.0], [-3.2, 53.4], [-4.6, 52.8], [-5.2, 51.7], [-2.8, 51.0], [0.5, 51.0], [1.7, 52.7], [-0.3, 54.2], [-1.5, 55.0], [-2.1, 55.8]]
FAMILY = [[-3.6, 56.3], [-2.6, 55.4], [-1.6, 53.6]]
FAMILY_BACK = [[-1.6, 53.6], [-2.6, 55.4], [-3.6, 56.3]]
HEREFORD = [[-3.9, 56.05], [-2.9, 55.2], [-1.8, 53.8]]
E1_MARCH = [[-0.128, 51.507], [-1.6, 53.6], [-2.933, 54.892], [-3.05, 54.92]]
HIDE = [[-3.567, 56.415], [-4.3, 56.6], [-5.0, 56.9]]
SUM_E = [[-1.6, 53.4], [-2.2, 54.8], [-2.004, 55.771]]
SUM_W = [[-3.7, 52.4], [-3.0, 53.8], [-2.3, 55.0], [-2.004, 55.771]]
SUM_I = [[-7.6, 53.3], [-5.2, 54.4], [-3.0, 55.3], [-2.004, 55.771]]
UP = [[-2.004, 55.771], [-2.9, 55.95], [-3.783, 55.999]]
MARCH = [[-3.783, 55.999], [-3.865, 56.035], [-3.925, 56.085]]
AWAY = [[-3.946, 56.124], [-3.62, 55.99], [-3.05, 55.97], [-2.517, 56.0]]
BOAT = [[-2.517, 56.0], [-2.22, 55.93], [-2.004, 55.771]]

SCX = lambda path, on=None, at=0, run=0, runOn=None, d=(5, 6, 6, 5), **kw: dict({"k": "phalanx", "path": path, "depth": list(d), "face": 1, "px": 4, "color": "blue"},
                                                                                  **({"on": on} if on else {"at": at}), **({"run": run, **({"runOn": runOn} if runOn else {"runAt": at + 0.3})} if run else {}), **kw)
ENX = lambda path, on=None, at=0, run=0, face=1, d=(6, 7, 7, 6), **kw: dict({"k": "phalanx", "path": path, "depth": list(d), "face": face, "px": 4, "color": "red"},
                                                                             **({"on": on} if on else {"at": at}), **({"run": run, "runAt": at + 0.3} if run else {}), **kw)
SCH3 = lambda on=None, at=0, **kw: [SCX(p, on=on, at=at, d=(6, 7, 7, 6), **kw) for p in SCH]
RIV = lambda: dict(line(FORTH, 0, RIVER_C), glow=False)
BRN = lambda at=0, on=None, glow=False: dict(line(BANNOCK, at, BURN_C, on), glow=glow)
PELL = lambda at=0, on=None, glow=False: dict(line(PEL, at, BURN_C, on), glow=glow)
RD = lambda at=0, on=None, glow=False: dict(line(ROAD, at, "#e0a040", on), glow=glow)
WOOD_Z = lambda at=0, on=None, t=None: dict(zone(WOODZ, t, at, on, color="#3f7a3a"), op=0.35)
CARSE_Z = lambda at=0, on=None, t=None, op=0.4: dict(zone(CARSEZ, t, at, on, color="#7f6a4a"), op=op)
ESC_L = lambda: dict(line(ESC, 0, "#b08a50"), glow=False)
BASE = lambda: [RIV(), WOOD_Z(), CARSE_Z(), BRN(), PELL(), RD(), ESC_L()]
PITS = lambda on=None, at=0: [ring(f"pit{i}", 0.018, None, "#ffd400", at, on) for i in range(1, 6)]
AREA = lambda items, tilt=8, **kw: m("area", "area", BASE() + items, tilt=tilt, **kw)
FIELD = lambda items, tilt=12, **kw: m("field", "field", BASE() + items, tilt=tilt, **kw)
CARSE = lambda items, tilt=16, **kw: m("carse", "carse", BASE() + items, tilt=tilt, **kw)
DUEL = lambda items, tilt=18, **kw: m("duel", "duel", BASE() + items, tilt=tilt, **kw)
STIR = lambda items, tilt=0, **kw: m("stir", "stir", items, tilt=tilt, **kw)
SCOT = lambda items, tilt=0, **kw: m("scot", "scot", items, tilt=tilt, **kw)
SOUTH = lambda items, tilt=0, **kw: m("south", "south", items, tilt=tilt, **kw)
BRIT = lambda items, tilt=0, **kw: m("britain", "britain", items, tilt=tilt, **kw)
ZSC = lambda at=0, text=None, on=None: dict(zone(SCOTZ, text, at, on, color=SCO_C), op=0.2)
ZEN = lambda at=0, text=None, on=None: dict(zone(ENGZ, text, at, on, color=ENG_C), op=0.18)
LEG = [{"icon": "enemy", "text": "잉글랜드군", "color": ENG_C}, {"icon": "ally", "text": "스코틀랜드군", "color": SCO_C}]
LEG_F = LEG + [{"icon": "line", "text": "배넉번 · 개울 · 모식", "color": BURN_C}, {"icon": "line", "text": "로마 길", "color": "#e0a040"}]
AS = "1 km"
FS = "500 m"
CS = "300 m"
DS = "200 m"
QUESTION = "두 배가 넘는 잉글랜드군은\n왜 싸워 보기도 전에\n개울과 늪 사이에 갇혔을까"

# ===== 제1막 · 콜드 오프닝 (사건 직격 → 모순 3단 → X 반전 → 중앙 질문 카드 → 타이틀) =====
sc(1, m("britain", "field", BASE() + SCH3(at=1.4) + [ENX(ENG_CAV, at=1.6), ENX(ENG_FOOT, at=1.8, d=(5, 6, 6, 5)), LOCK("carse", 2.6, "배넉번 · 카스 늪지")],
        flight=["britain", "area", "field"], flightDur=5.0, hud=True, tilt=14),
   date="1314. 6. 24", clock="아침", legend=LEG_F, scale=FS,
   hook={"hud": [HUD("1314년 6월 24일", "아침 · 스털링 남쪽", "스코틀랜드", on="스털링")]}, sfx=SW(0) + PING(2.6), src=[1])
sc(1, ai("kneel_prayer"), label=DRAMA, src=[1])
sc(2, FIELD(SCH3() + [ENX(ENG_CAV), badge("eng_cav", "자비를 구하는구나", ENG_C, on="저것", dy=-70)]), legend=LEG_F, scale=FS, src=[1])
sc(2, black("하느님께 구하는 겁니다", "에드워드 2세 곁의 기사"), src=[1])
sc(1, punch("그런데 이상한 점"))
sc(1, ranks([9, 10, 11, 11, 10, 9], vs=[5, 6, 6, 6, 6, 5], title="잉글랜드 대 스코틀랜드",
            labels=[{"text": "잉글랜드군", "x": 0.25, "y": 0.42}, {"text": "스코틀랜드군", "x": 0.75, "y": 0.42}]),
   hook={"hud": [HUD("2배+", "잉글랜드군", "학자마다 1.5~3배", color="#FF3B30", on="두 배가")]}, src=[1, 2])
sc(2, FIELD(SCH3() + [ENX(ENG_CAV), ENX(ENG_FOOT, d=(5, 6, 6, 5))], counters=[cnt(2000, "기", "잉글랜드 중기병", on="이천"), cnt(500, "기", "스코틀랜드 기병 · 이하", on="오백")]),
   legend=LEG_F, scale=FS, hook={"hud": [HUD("2,000 대 500", "기병", "무거운 갑옷 대 가벼운 말", color="#FF3B30", on="오백")]}, src=[1, 2])
sc(1, ai("falkirk_archers", lower={"date": "1298년", "title": "폴커크", "sub": "화살에 무너진 창병 대열"}), label=DRAMA,
   hook={"hud": [HUD("1298", "폴커크", "16년 전의 패배", color="#FF3B30", on="폴커크에서")]}, src=[1])
sc(2, black("늪이 이긴 싸움?", "먼저 걸어 나간 건 창병이었다"), hook={"neg": {"text": "늪이 이긴 싸움", "on": "늪에", "xOn": "창병들이었습니다"}}, src=[1])
sc(1, ph("castle", pos="50% 45%", marks=[mk("성문 앞에서 쫓겨난 왕", 0.5, 0.12, "성문")]), label=plabel("castle"), src=[1])
sc(1, FIELD(SCH3() + [ENX(ENG_CAV), LOCK("carse", 0, "개울과 늪 사이")]), legend=LEG_F, scale=FS, hook={"question": {"text": QUESTION, "at": 0.02}}, src=[1, 2])
sc(1, {"type": "titlecard", "title": "늪으로 걸어 들어간 대군", "sub": "배넉번 전투 · 1314년", "at": 0, "q": pin("addresses")}, flash=True)
next_act()

# ===== 제2막 · 쫓기는 왕 =====
sc(1, ph("wallace", pos="50% 40%", marks=[mk("지난 이야기 · 스털링 다리의 영웅", 0.5, 0.12, "월리스를")]), label=plabel("wallace"), pauseBefore=0.5,
   chapter={"num": "제2막", "title": "쫓기는 왕"}, date="1305", sfx=SW(0))
sc(2, BRIT([ZSC(), LOCK("london", on="런던에서", text="런던 · 월리스 처형"), ZEN(text="에드워드 1세", on="에드워드 일세의")]), legend=LEG, scale="200 km", src=[1])
sc(1, BRIT([ZSC(), LOCK("dumfries", on="덤프리스의", text="덤프리스")]), date="1306. 2. 10", legend=LEG, scale="200 km", src=[4, 5])
sc(2, ai("comyn_church", lower={"date": "1306년 2월 10일", "title": "덤프리스의 교회", "sub": "브루스와 커민"}), label=DRAMA, src=[4, 5])
sc(2, black("물러설 곳이 없다", "교회 안의 살인 · 파문"))
sc(2, SCOT([ZSC(), badge("scot_c", "왕관을 쓰는 수밖에", SCO_C, on="이왕", dy=60)]), legend=LEG, scale="100 km")
sc(1, ai("scone_crown", lower={"date": "1306년 3월 25일", "title": "스콘의 즉위", "sub": "로버트 1세"}), label=DRAMA, date="1306. 3. 25", src=[4, 5])
sc(2, SCOT([ZSC(), LOCK("scone", 0.1), LOCK("methven", on="메스번에서"), clash("methven", on="크게", size=0.8)]), date="1306. 6. 19", legend=LEG, scale="100 km", src=[5, 6])
sc(1, ai("fugitive_hills", lower={"date": "1306년 여름", "title": "쫓기는 왕", "sub": "산과 섬으로"}), label=DRAMA, src=[6])
sc(2, BRIT([ZSC(), ZEN(), dash_r(FAMILY, on="끌려갔고요"), badge("eng_c", "왕비 · 딸 · 누이들", ENG_C, on="왕비와", dy=60), badge("scot_c", "형제 둘 처형", "#111", on="처형됐습니다", dy=-60)]),
   legend=LEG, scale="200 km", src=[6, 8])
sc(2, punch("몇 달 만에 왕에서 도망자로"))
sc(2, BRIT([ZSC(), ZEN(), red_a(E1_MARCH, 0.1, 1.2), LOCK("burgh", on="국경", text="버러 바이 샌즈 · 에드워드 1세 사망")]), date="1307. 7. 7", legend=LEG, scale="200 km", src=[5, 6])
sc(2, ai("edward2_court", lower={"date": "1307년", "title": "에드워드 2세", "sub": "아버지와 달랐던 왕"}), label=DRAMA, src=[5])
sc(3, STIR([ZSC(), badge("stirling", "넓은 들판 싸움은 피한다", SCO_C, on="피했습니다", dy=-60), LOCK("falkirk", on="폴커크에서", text="폴커크 · 1298")]), legend=LEG, scale="20 km", src=[1])
sc(1, STIR([ZSC(), LOCK("linlithgow", 0.2), LOCK("edinburgh", 0.4), LOCK("stirling", 0.6, "스털링 성")]), legend=LEG, scale="20 km")
sc(1, ai("linlithgow_cart", lower={"title": "린리스고 성", "sub": "건초 수레로 성문을 막다"}), label=DRAMA, src=[8])
sc(1, STIR([ZSC(), LOCK("edinburgh", on="에든버러", text="에든버러 성 · 절벽을 기어올라")]), legend=LEG, scale="20 km", src=[9])
sc(3, STIR([ZSC(), mark("linlithgow", "blue", text="허묾", on="허물어"), mark("edinburgh", "blue", text="허묾", on="허물어"), badge("falkirk", "성을 남겨 두면?", SCO_C, on="남겨", dy=60)]),
   legend=LEG, scale="20 km")
sc(2, STIR([ZSC(), LOCK("stirling", on="스털링", text="스털링 성 · 북쪽 길목"), ring("stirling", 8, "길목", "#ffd400", on="길목을")]), date="1314", legend=LEG, scale="20 km", src=[1])
next_act()

# ===== 제3막 · 한여름까지의 약속 =====
MID = []
sc(2, AREA([unit("castle", "잉글랜드 수비대 · 모브레이", "red", 0.5, pulse=True), ring("castle", 0.45, "포위", "#ffd400", on="에워쌉니다")]), pauseBefore=0.5,
   chapter={"num": "제3막", "title": "한여름까지의 약속"}, date="1313", legend=LEG_F, scale=AS, sfx=SW(0), src=[1, 2])
sc(1, ph("castle", pos="50% 40%", marks=[mk("바위 위의 성", 0.5, 0.12, "바위")]), label=plabel("castle"))
sc(2, doc("스털링 성의 약속", ["1314년 6월 24일 한여름까지", "잉글랜드 구원군이 오지 않으면", "성을 스코틀랜드에 내준다"], "약속", "research.md [1][2] 요지"), src=[1, 2])
sc(2, AREA([unit("castle", "잉글랜드 수비대", "red", 0), badge("ninians", "일 년만 기다리면", SCO_C, on="좋아", dy=60)]), legend=LEG_F, scale=AS)
sc(3, BRIT([ZSC(), ZEN(), badge("eng_c", "꼬박 1년의 준비 시간", ENG_C, on="꼬박", dy=60), badge("stirling", "날짜가 정해진 결전", "#111", on="날짜가", dy=-60)]), legend=LEG, scale="200 km", src=[2])
sc(3, BRIT([ZSC(), ZEN(), badge("eng_c", "반란군을 한꺼번에", ENG_C, on="이번에", dy=60)]), legend=LEG, scale="200 km")
sc(1, BRIT([ZSC(), ZEN(), red_a(SUM_E, on="잉글랜드와", w=1.2), red_a(SUM_W, on="웨일스", w=1.0), red_a(SUM_I, on="아일랜드에", w=0.9)]), date="1314 봄", legend=LEG, scale="200 km", src=[1])
sc(3, BRIT([ZSC(), ZEN(), red_a(UP, 0, 1.3), badge("berwick", "실제는 절반 남짓", ENG_C, on="절반", dy=60)], counters=[cnt(25000, "명", "명령서의 보병", on="이만")]), legend=LEG, scale="200 km", src=[1])
sc(1, ai("english_host", lower={"date": "1314년 6월", "title": "에드워드 2세의 대군", "sub": "기사 · 보병 · 장궁수"}), label=DRAMA, src=[2])
sc(2, cmp("잉글랜드군", "기병 2천 · 보병 1만 5천 안팎", "스코틀랜드군", "6천~7천", "red", "blue"), src=[1, 2])
sc(2, ranks([5, 6, 6, 6, 6, 5], vs=[9, 10, 11, 11, 10, 9], title="기병의 차이", labels=[{"text": "가벼운 기병 500", "x": 0.25, "y": 0.42}, {"text": "중기병 2,000", "x": 0.75, "y": 0.42}]), src=[1, 2])
sc(1, punch("부딪쳐 이기는 군대 대 그럴 수 없는 군대"))
sc(2, AREA([ring("newpark", 0.8, "싸울 땅", "#ffd400", on="싸울")]), legend=LEG_F, scale=AS)
sc(1, STIR([ZSC(), LOCK("torwood", on="토우드", text="토우드 숲 · 훈련")]), date="1314. 5", legend=LEG, scale="20 km", src=[7])
sc(3, ai("schiltron_drill", lower={"date": "1314년 5~6월", "title": "쉴트론", "sub": "창끝을 사방으로 내민 대열"}), label=DRAMA, src=[1])
sc(2, STIR([ZSC(), LOCK("falkirk", on="폴커크에서", text="폴커크 · 1298 · 서서 맞은 쉴트론"), clash("falkirk", on="무너졌는데요", size=0.8)]), legend=LEG, scale="20 km", src=[1])
sc(2, AREA([SCX(SCO_NP), badge("newpark", "서서 맞지 않는다 · 밀고 나간다", SCO_C, on="이번엔", dy=60)]), legend=LEG_F, scale=AS)
sc(2, AREA([blue_a([[-3.87, 56.04], [-3.91, 56.075], [-3.936, 56.092]], on="옮깁니다", w=1.1), LOCK("newpark", on="뉴 파크로", text="뉴 파크 · 왕실 사냥터")]), date="1314. 6. 22", legend=LEG_F, scale=AS, src=[10])
next_act()

# ===== 제4막 · 하나뿐인 길 =====
MID.append(nid())
sc(1, AREA([LOCK("castle", 0.3)]), pauseBefore=0.5, chapter={"num": "제4막", "title": "하나뿐인 길"}, legend=LEG_F, scale=AS, sfx=SW(0))
sc(2, AREA([RD(on="큰길은", glow=True), badge("road", "옛 로마 길", "#111", on="로마", dy=50)]), legend=LEG_F, scale=AS, src=[10])
sc(2, FIELD([BRN(on="배넉번이라는", glow=True), LOCK("newpark", on="뉴 파크의"), badge("burn_lbl", "배넉 개울", "#111", on="배넉 개울", dy=-50)]), legend=LEG_F, scale=FS, src=[1])
sc(2, FIELD([badge("burn_lbl", "가파르고 깊은 개울가", "#111", on="가파르고", dy=-50), WOOD_Z(on="숲이었고요", t="뉴 파크 숲")]), legend=LEG_F, scale=FS, src=[2])
sc(3, FIELD([CARSE_Z(on="카스라고", t="카스 늪지", op=0.6), badge("forth", "포스강", "#111", on="포스강까지", dy=0)] + [dict(line(r, color=BURN_C, on="실핏줄처럼"), glow=False) for r in RILLS]),
   legend=LEG_F, scale=FS, src=[2])
sc(1, FIELD([CARSE_Z(op=0.6)]), legend=LEG_F, scale=FS, clip=CLIP("토머스 그레이 기록 · 재구성", "[[깊고 젖은 고약한 늪]]", on="고약한"), src=[2])
sc(2, FIELD([RD(on="그 길뿐", glow=True), ring("newpark", 0.25, "기병이 달릴 수 있는 길", "#ffd400", on="그 길뿐")]), legend=LEG_F, scale=FS)
sc(1, DUEL(PITS(at=0.4)), legend=LEG_F, scale=DS)
sc(3, ai("pits_dig", lower={"date": "1314년 6월", "title": "길가의 구덩이", "sub": "나뭇가지와 풀로 덮다"}), label=DRAMA, src=[2, 9])
sc(1, FIELD([SCX(SCO_NP, at=0.1), unit("ninians", "랜돌프", "blue", 0.3), unit("ed_bruce", "에드워드 브루스", "blue", 0.5), unit("douglas", "더글러스", "blue", 0.7)]), legend=LEG_F, scale=FS, src=[1])
sc(2, AREA([unit("ninians", "랜돌프 부대", "blue", 0, pulse=True), dash_r(CLIF, on="샛길을")]), legend=LEG_F, scale=AS, src=[1])
sc(2, FIELD([unit("ed_bruce", "에드워드 브루스", "blue", 0, pulse=True), unit("douglas", "제임스 더글러스", "blue", 0.2, pulse=True), SCX(SCO_NP, on="막아섰고요"), unit("newpark", "로버트 브루스", "blue", 0.6)]),
   legend=LEG_F, scale=FS, src=[1])
sc(1, FIELD([SCX(SCO_NP), unit("keith", "키스 · 가벼운 기병 500", "blue", 0.3, pulse=True)]), legend=LEG_F, scale=FS, src=[2])
sc(2, AREA([SCX(SCO_NP), LOCK("gillies", on="언덕", text="뒤쪽 언덕"), blue_a([[-3.95, 56.095], [-3.962, 56.101], [-3.970, 56.105]], on="보낸", w=0.8)]), legend=LEG_F, scale=AS, src=[12])
sc(1, text("길리스 힐", "yellow", "하인들의 언덕 · Gillies' Hill"), src=[12])
sc(2, AREA([LOCK("gillies", 0), badge("gillies", "둘째 날의 뜻밖의 역할", SCO_C, on="뜻밖의", dy=60)]), legend=LEG_F, scale=AS)
sc(2, STIR([ZSC(), red_a(MARCH, on="올라오고", w=1.3), badge("falkirk", "약속한 날까지", ENG_C, on="약속한", dy=60)]), legend=LEG, scale="20 km", src=[1, 11])
sc(2, STIR([ZSC(), red_a(MARCH, 0, 1.3), LOCK("torwood", on="토우드")]), date="1314. 6. 23", clock="오후", legend=LEG, scale="20 km", src=[11])
sc(2, AREA([unit("castle", "모브레이", "red", 0.1), badge("castle", "굳이 싸울 필요가 없다", ENG_C, on="굳이", dy=60), dash_r(VAN_X, on="멈추지")]), legend=LEG_F, scale=AS, src=[2])
sc(2, ai("vanguard_march", lower={"date": "1314년 6월 23일", "title": "잉글랜드 선두", "sub": "깃발만 보고도 흩어질 거다"}), label=DRAMA)
next_act()

# ===== 제5막 · 도끼 한 자루 =====
MID.append(nid())
sc(2, FIELD([ENX(VAN, face=-1), unit("eng_van", "글로스터 · 헤리퍼드", "red", 0.3, pulse=True), badge("eng_van", "선봉 다툼", "#111", on="다툰", dy=60)]), pauseBefore=0.5,
   chapter={"num": "제5막", "title": "도끼 한 자루"}, date="1314. 6. 23", clock="오후", legend=LEG_F, scale=FS, sfx=SW(0), src=[1])
sc(1, FIELD([ENX(VAN, face=-1), red_a(VAN_X, on="건너", w=1.2), SCX(SCO_NP)]), legend=LEG_F, scale=FS, src=[1])
sc(2, DUEL([mark("bohun", "red", text="헨리 드 보훈", on="보훈이")] + PITS()), legend=LEG_F, scale=DS, src=[3])
sc(2, DUEL([mark("bohun", "red", text="헨리 드 보훈"), mark("bruce", "blue", text="작은 말 · 도끼 한 자루", on="한 사람이")] + PITS()), legend=LEG_F, scale=DS, src=[3])
sc(1, ph("statue", pos="50% 40%", marks=[mk("로버트 브루스", 0.5, 0.12, "브루스였죠")]), label=plabel("statue"), src=[15])
sc(2, DUEL([mark("bruce", "blue", text="로버트 브루스"), red_a(BOHUN_RUN, on="달려듭니다", w=1.2), badge("bohun", "저 사람만 쓰러뜨리면", ENG_C, on="저", dy=60)] + PITS()),
   legend=LEG_F, scale=DS, src=[3])
sc(1, punch("갑옷도 없는 왕은?"))
sc(2, ai("bohun_charge", lower={"date": "1314년 6월 23일", "title": "보훈의 돌격", "sub": "마주 달려간 왕"}), label=DRAMA, src=[3])
sc(2, DUEL([mark("bruce", "blue", text="로버트 브루스"), clash("duel", on="틉니다", size=0.9)] + PITS()), legend=LEG_F, scale=DS, src=[3])
sc(2, DUEL([mark("bruce", "blue", text="로버트 브루스"), mark("bohun", "red", text="보훈 쓰러짐", on="쓰러져"), badge("newpark", "함성", SCO_C, on="함성이", dy=-50)] + PITS()), legend=LEG_F, scale=DS, src=[3])
sc(2, ph("statue2", pos="50% 35%", marks=[mk("도끼를 든 왕", 0.5, 0.12, "도끼")]), label=plabel("statue2"), src=[15])
sc(1, DUEL([mark("bruce", "blue", text="로버트 브루스")] + PITS()), legend=LEG_F, scale=DS, clip=CLIP("바버 『브루스』 · 1375년 무렵 · 재구성", "내 좋은 [[도끼가 부러졌구나]]", on="도끼가"), src=[3])
sc(1, text("바버의 『브루스』", "yellow", "1375년 무렵 · 스코틀랜드 시인의 긴 시"), src=[3])
sc(2, FIELD([SCX(SCO_NP, run=40, runOn="쏟아져"), blue_a(SCO_PUSH, on="쏟아져", w=1.1), dash_r(VAN_BACK, on="밀려나죠")]), legend=LEG_F, scale=FS, src=[1, 2])
sc(2, AREA([unit("ninians", "랜돌프", "blue", 0), dash_r(CLIF, on="빠져나가려"), mark("clif", "red", text="클리퍼드 · 보몬트 300", on="클리퍼드와")]), legend=LEG_F, scale=AS, src=[1])
sc(1, AREA([dash_r(CLIF, 0), LOCK("castle", on="성에", text="스털링 성 · 구원군이 왔다?")]), legend=LEG_F, scale=AS)
sc(3, AREA([dash_r(CLIF, 0), unit("ninians", "랜돌프", "blue", 0, pulse=True)]), legend=LEG_F, scale=AS,
   clip=CLIP("바버 『브루스』의 일화 · 재구성", "네 화관에서\n[[장미 한 송이가 떨어졌구나]]", on="화관에서"), src=[2])
sc(2, AREA([unit("ninians", "랜돌프", "blue", 0), badge("ninians", "한 명도 지나가게 두지 않는다", SCO_C, on="이번엔", dy=60)]), legend=LEG_F, scale=AS)
sc(1, FIELD([SCX(RAND, on="창병들을"), blue_a(RAND_OUT, on="뛰어나갑니다", w=1.1), mark("clif", "red", text="클리퍼드 · 보몬트")]), legend=LEG_F, scale=FS, src=[1, 2])
sc(2, FIELD([SCX(RAND), mark("clif", "red", text="보몬트")]), legend=LEG_F, scale=FS,
   clip=CLIP("그레이 『스칼라크로니카』의 일화 · 재구성", "잠깐 기다려라\n[[들판으로 나오게]] 내버려 두자", on="기다려라"), src=[2])
sc(2, FIELD([SCX(RAND), mark("clif", "red", text="토머스 그레이")]), legend=LEG_F, scale=FS,
   clip=CLIP("그레이 『스칼라크로니카』의 일화 · 재구성", "지금 땅을 내주면\n저들이 [[금방 다 차지할]] 겁니다", on="땅을"), src=[2])
sc(2, ai("randolph_schiltron", lower={"date": "1314년 6월 23일", "title": "랜돌프의 쉴트론", "sub": "뚫리지 않은 창 숲"}), label=DRAMA, src=[1, 9])
sc(1, FIELD([SCX(RAND), clash("intercept", on="찔려", size=0.8), mark("intercept", "red", text="그레이 포로", on="사로잡힙니다")]), legend=LEG_F, scale=FS, src=[1])
sc(1, AREA([SCX(RAND), red_a(SPLIT1, on="성으로", w=0.9), dash_r(SPLIT2, on="본진으로")]), legend=LEG_F, scale=AS, src=[2])
sc(1, FIELD([SCX(RAND)], counters=[cnt(1, "명", "랜돌프 부대의 손실", on="한 명", fmt="0", dur=0.8)]), legend=LEG_F, scale=FS, src=[2])
sc(1, FIELD([ENX(VAN, face=-1), badge("eng_van", "무거운 분위기", ENG_C, on="무거웠습니다", dy=60)]), clock="해 질 무렵", legend=LEG_F, scale=FS)
next_act()

# ===== 제6막 · 늪에서 맞은 아침 =====
MID.append(nid())
sc(2, FIELD([red_a(NIGHT_X, on="건너", w=1.2), LOCK("eng_camp", on="늪지에서", text="잉글랜드 야영지")]), pauseBefore=0.5, chapter={"num": "제6막", "title": "늪에서 맞은 아침"},
   date="1314. 6. 23", clock="밤", legend=LEG_F, scale=FS, sfx=SW(0), src=[1, 2])
sc(1, FIELD([LOCK("eng_camp", 0), badge("eng_camp", "물이 가깝고 숲을 피한다", ENG_C, on="물이", dy=60)]), legend=LEG_F, scale=FS)
sc(2, CARSE([CARSE_Z(t="좁고 질척한 땅", op=0.6), BRN(glow=True), PELL(on="또 다른", glow=True), badge("pel", "펠스트림 개울", "#111", on="또 다른", dy=-40), badge("forth", "포스강", "#111", on="포스강이", dy=0)]),
   legend=LEG_F, scale=CS, src=[1, 2])
sc(1, ai("carse_night", lower={"date": "1314년 6월 23일 밤", "title": "늪 속의 야영", "sub": "거의 잠들지 못한 밤"}), label=DRAMA, src=[2])
sc(2, FIELD([LOCK("eng_camp", 0), arr(SETON, "#ffd400", on="빠져나옵니다", w=0.9), mark("seton", "blue", text="알렉산더 시턴", on="시턴이었죠")]), legend=LEG_F, scale=FS, src=[1, 2])
sc(2, FIELD([mark("seton", "blue", text="알렉산더 시턴"), LOCK("newpark", 0.1, "뉴 파크 · 브루스")]), legend=LEG_F, scale=FS,
   clip=CLIP("시턴의 말 · 연대기 요지 · 재구성", "잉글랜드군은 [[사기가 바닥]]입니다\n내일 치면 반드시 이깁니다", on="사기가"), src=[1, 2])
sc(3, punch("물러서지 않고 먼저 친다"), src=[1])
sc(2, FIELD(SCH3(on="걸어", run=30, runOn="내려갔죠") + [blue_a(SCO_DOWN, on="내려갔죠", w=1.0), ENX(ENG_CAV, at=0.2), ENX(ENG_FOOT, at=0.3, d=(5, 6, 6, 5))]),
   date="1314. 6. 24", clock="새벽", legend=LEG_F, scale=FS, src=[1, 2])
sc(2, ai("kneel_prayer", kb="out"), label=DRAMA, src=[1])
sc(1, CARSE(SCH3() + [ENX(ENG_CAV, at=0.2), ENX(ENG_FOOT, at=0.3, d=(5, 6, 6, 5)), badge("eng_cav", "허둥지둥", ENG_C, on="허둥지둥", dy=-50)]), legend=LEG_F, scale=CS, src=[2])
sc(2, ai("gloucester_charge", lower={"date": "1314년 6월 24일", "title": "글로스터 백작", "sub": "겁쟁이라니"}), label=DRAMA, src=[2])
sc(1, CARSE(SCH3() + [ENX(ENG_CAV), red_a(GLOU, on="뛰쳐나갑니다", w=1.0), mark("gloucester", "red", text="글로스터 · 문장 겉옷 없이", on="겉옷도")]), legend=LEG_F, scale=CS, src=[2])
sc(2, CARSE(SCH3() + [ENX(ENG_CAV), clash("sco_line", on="쓰러집니다", size=0.9), mark("gloucester", "red", text="글로스터 백작 전사", on="쓰러집니다")]), legend=LEG_F, scale=CS, src=[1, 2])
sc(2, CARSE(SCH3(run=40, runOn="밀고") + [ENX(ENG_CAV), {"k": "swarm", "path": [[-3.906, 56.1010], [-3.919, 56.1015]], "color": "red", "n": 120, "dur": 2.0, "on": "부딪쳤지만"}]),
   legend=LEG_F, scale=CS, src=[1])
sc(2, CARSE(SCH3() + [ENX(ENG_CAV), ENX(ENG_FOOT, d=(5, 6, 6, 5)), ring("crush", 0.12, "달릴 자리가 없다", "#ffd400", on="자리가"), BRN(on="개울이", glow=True)]), legend=LEG_F, scale=CS, src=[1, 2])
sc(2, ranks([4, 5, 5, 5, 5, 4], vs=[12, 13, 14, 14, 13, 12], title="좁은 골목의 버스들", labels=[{"text": "밀고 나가는 쉴트론", "x": 0.25, "y": 0.42}, {"text": "갇힌 기병과 보병", "x": 0.75, "y": 0.42}]))
sc(2, CARSE(SCH3() + [ENX(ENG_CAV), unit("archers", "잉글랜드 장궁수", "red", 0.2, pulse=True), badge("eng_cav", "자기 편 등에?", ENG_C, on="등에", dy=-50)]), legend=LEG_F, scale=CS, src=[1])
sc(1, CARSE(SCH3() + [ENX(ENG_CAV), unit("archers", "장궁수", "red", 0), red_a(ARCH_GO, on="옆으로", w=1.0)]), legend=LEG_F, scale=CS, src=[2])
sc(2, ai("keith_charge", lower={"date": "1314년 6월 24일", "title": "키스의 기병 500", "sub": "궁수의 옆구리로"}), label=DRAMA, src=[1, 2])
sc(1, FIELD(SCH3() + [ENX(ENG_CAV), unit("archers", "장궁수", "red", 0), blue_a(KEITH, 0, 1.2), clash("archers", on="흩어져", size=0.8)]), legend=LEG_F, scale=FS, src=[1, 2])
sc(2, AREA(SCH3() + [ENX(ENG_CAV), LOCK("gillies", 0, "길리스 힐"), blue_a(FOLK, on="나타납니다", w=1.0), unit("folk", "하인과 짐꾼", "blue", 0.6)]), legend=LEG_F, scale=AS, src=[12])
sc(2, ai("smallfolk_charge", lower={"date": "1314년 6월 24일", "title": "하인들의 언덕", "sub": "천 조각을 단 장대"}), label=DRAMA, src=[12])
sc(2, AREA(SCH3() + [ENX(ENG_CAV), badge("eng_camp", "또 온다 이제 끝이다", ENG_C, on="또", dy=60)]), legend=LEG_F, scale=AS)
sc(2, AREA([red_a(ED_FLEE, on="빠져나갑니다", w=1.1), mark("eng_camp", "red", text="다르장탕 전사", on="숨을")]), legend=LEG_F, scale=AS, src=[1])
sc(2, ph("castle", pos="50% 50%", kb="out", marks=[mk("열리지 않은 성문", 0.5, 0.12, "열리지")]), label=plabel("castle"), src=[1, 2])
sc(1, AREA([red_a(ED_FLEE, 0, 1.0), unit("castle", "모브레이 · 입성 거부", "red", 0.3, pulse=True)]), legend=LEG_F, scale=AS, src=[1])
sc(1, SOUTH([ZSC(), red_a(AWAY, on="달아나", w=1.1), dash_r(BOAT, on="배를"), LOCK("dunbar", on="던바"), LOCK("berwick", on="잉글랜드로", text="버윅")]), legend=LEG, scale="50 km", src=[1, 2])
sc(2, FIELD([BRN(glow=True), dash_r(DROWN1, on="물에"), dash_r(DROWN2, on="물에")]), clock="해 질 무렵", legend=LEG_F, scale=FS, src=[2, 13])
sc(1, FIELD([BRN(glow=True)]), legend=LEG_F, scale=FS, clip=CLIP("잉글랜드 연대기 요지 · 재구성", "배넉번이라는 이름이\n[[오랫동안 입에 오르내렸다]]", on="오랫동안"), src=[13])
sc(1, doc("이 들판의 잉글랜드 지휘부", ["글로스터 백작 · 전사", "로버트 클리퍼드 · 전사", "헤리퍼드 백작 · 보스웰 성에서 붙잡힘"], "전사 · 포로", "research.md [1] 요지"), src=[1])
sc(2, FIELD([BRN()], counters=[cnt(700, "명", "죽은 잉글랜드 기사 · 중기병", on="칠백"), cnt(500, "명", "몸값 포로", on="오백"), cnt(2, "명", "죽은 스코틀랜드 기사", on="두 명", fmt="0", dur=0.8)]),
   legend=LEG_F, scale=FS, src=[1])
next_act()

# ===== 제7막 · 답 =====
sc(2, AREA([LOCK("castle", on="항복합니다", text="스털링 성 · 항복"), mark("castle", "blue", text="허묾", on="허물어")]), pauseBefore=0.5, chapter={"num": "제7막", "title": "답"},
   date="1314. 6", sfx=SW(0), legend=LEG_F, scale=AS, src=[1])
sc(2, BRIT([ZSC(), ZEN(), red_a(HEREFORD, on="돌려주는", w=1.0), badge("eng_c", "헤리퍼드 백작", ENG_C, on="헤리퍼드", dy=60)]), legend=LEG, scale="200 km", src=[1])
sc(2, BRIT([ZSC(), ZEN(), blue_a(FAMILY_BACK, on="엘리자베스와", w=1.1), badge("scot_c", "8년 만의 귀환", SCO_C, on="팔 년", dy=-60)]), legend=LEG, scale="200 km", src=[1])
sc(2, m("britain", "field", BASE() + SCH3() + [ENX(ENG_CAV), LOCK("carse", 0.2, "개울과 늪 사이")], flight=["britain", "area", "field"], flightDur=3.0, tilt=14), legend=LEG_F, scale=FS, src=[1, 2])
sc(1, text("답은 세 가지", "yellow"))
sc(3, FIELD(PITS() + [RD(glow=True), BRN(glow=True), CARSE_Z(op=0.6), ring("newpark", 0.25, "땅을 골랐다", "#ffd400", on="골랐습니다"), LOCK("eng_camp", on="진을", text="스스로 늪 속에")]), legend=LEG_F, scale=FS)
sc(2, FIELD(SCH3(run=40, runOn="밀어붙였거든요") + [ENX(ENG_CAV), badge("sco_line", "걸어 나간 쉴트론", SCO_C, on="걸어", dy=-60)]), legend=LEG_F, scale=FS, src=[1])
sc(1, CARSE(SCH3() + [unit("archers", "장궁수", "red", 0), blue_a(KEITH, on="궁수부터", w=1.1)]), legend=LEG_F, scale=CS, src=[1, 2])
sc(2, CARSE(SCH3() + [ENX(ENG_CAV), mark("gloucester", "red", text="글로스터", on="글로스터가"), badge("eng_cav", "갈라진 지휘부", ENG_C, on="하나가", dy=-50)]), legend=LEG_F, scale=CS)
sc(1, punch("늪의 문을 닫았다"))
sc(2, globe([3.3, 50.8], [-3.93, 56.09], [[3.27, 50.83], [0.5, 53.5], [-3.93, 56.09]],
            [{"ll": [3.27, 50.83], "text": "쿠르트레 · 1302"}, {"ll": [-3.93, 56.09], "text": "배넉번 · 1314", "on": "증명된"}], on="쿠르트레에서도", dur=3.6, zoom={"to": 2.4, "at": 0.1, "dur": 1.6}), src=[1])
sc(2, BRIT([ZSC(), ZEN(), badge("eng_c", "왕으로 인정하지 않음", ENG_C, on="인정하지", dy=60)]), legend=LEG, scale="200 km")
sc(1, ph("abbey", pos="50% 50%", marks=[mk("교황에게 보낸 편지", 0.5, 0.12, "편지를")]), label=plabel("abbey"), date="1320", src=[14])
sc(1, ph("arbroath", pos="50% 30%", marks=[mk("잉글랜드 왕의 지배를 받지 않겠다", 0.5, 0.12, "선언이었죠")]), label=plabel("arbroath"), src=[14])
sc(1, BRIT([ZSC(text="독립 인정", on="독립과"), ZEN()]), date="1328", legend=LEG, scale="200 km", src=[1])
sc(1, SCOT([ZSC(), badge("scot_c", "로버트 1세 · 1329년 세상을 떠남", SCO_C, on="떠났습니다", dy=60)]), date="1329", legend=LEG, scale="100 km", src=[5])
sc(2, ph("statue", pos="50% 45%", kb="out", marks=[mk("1964년 · 필킹턴 잭슨 작", 0.5, 0.12, "천구백")]), label=plabel("statue"), date="오늘날", src=[15])
sc(1, ph("plaque", pos="50% 50%", marks=[mk("700주년 · 2014년 새 방문자 센터", 0.5, 0.12, "칠백")]), label=plabel("plaque"), src=[1])
sc(1, AREA([LOCK("newpark", 0.2, "배넉번 유적지"), ring("newpark", 0.5, None, "#ffd400", 0.4)]), legend=LEG_F, scale=AS, src=[1])
sc(1, globe([-3.93, 56.09], [8.64, 47.11], [[-3.93, 56.09], [2.5, 51.0], [8.64, 47.11]],
            [{"ll": [-3.93, 56.09], "text": "배넉번 · 1314"}, {"ll": [8.64, 47.11], "text": "모르가르텐 · 1315", "on": "알프스"}], on="알프스", dur=3.6, zoom={"to": 2.4, "at": 0.1, "dur": 1.6}))
sc(1, {"type": "endcard", "title": "배넉번에 쓰러진 모든 이들을 기억하며", "q": pin("statue2")}, tail=1.0)
assert CUR["i"] == len(ACTS[6]), (CUR, len(ACTS[6]))


# ===== 재연 그림 — 실사풍 시네마틱 재연 (지도사 표준 4-5항 · Cloudflare FLUX 무료 엔진) =====
RE = "Cinematic photorealistic historical reenactment, 1314 AD central Scotland, green wooded hills, a burn with steep banks and flat boggy carse meadows by a wide river, a castle on a high rock in the distance, summer light, natural film color, 35mm documentary still, "
ENS = "early 14th century English knights in mail hauberks and surcoats with great helms and heater shields on heavy barded warhorses, plain red pennants"
SCS = "early 14th century Scottish foot soldiers in padded jackets and iron caps holding very long spears in a tight bristling oval formation, plain blue banners"
END = ", people seen from behind or at a distance, faces not identifiable, no blood, no gore, no modern national flags, no text, no letters, no captions, no logos, no readable symbols, no religious figures depicted."
AI = {
    "kneel_prayer": RE + "early morning, three dense formations of " + SCS + " kneeling together in the grass at the edge of a wood, spears upright, a large mounted English army waiting across the boggy meadow, seen from far behind the Scots" + END,
    "falkirk_archers": RE + "1298, a dense oval formation of Scottish spearmen standing still in a field under a sky full of arrows shot by distant English longbowmen, seen from a high distance" + END,
    "comyn_church": RE + "1306 February, the exterior of a small stone medieval friary church in a Scottish town at dusk, two cloaked noblemen with retainers walking toward the door, seen from far behind" + END,
    "scone_crown": RE + "1306 March, a simple solemn coronation in a stone abbey, a nobleman in a blue mantle seen from behind receiving a plain gold circlet before a few bishops and earls, cold light" + END,
    "fugitive_hills": RE + "1306 summer, a small band of tired men in mail and cloaks leading horses along a misty Highland glen by a loch, seen from far behind" + END,
    "edward2_court": RE + "1307, a young English king in rich red and gold robes seen from behind in a candlelit palace hall surrounded by elegantly dressed courtiers and musicians" + END,
    "linlithgow_cart": RE + "a large hay cart stopped under the raised portcullis of a stone castle gate, armed men rushing in past it, seen from far behind" + END,
    "english_host": RE + "a huge English army on the march along a road through green countryside, columns of " + ENS + ", foot soldiers with spears and longbowmen, endless supply wagons, seen from a high distance" + END,
    "schiltron_drill": RE + "a forest clearing, " + SCS + " practicing marching forward together in step, spears lowered, seen from a distance" + END,
    "pits_dig": RE + "Scottish men with spades digging rows of small round pits beside an old road at the edge of a wood and covering them with branches and grass, seen from behind" + END,
    "vanguard_march": RE + "afternoon, the English vanguard of " + ENS + " riding confidently across a burn toward a dark wood, seen from far behind" + END,
    "bohun_charge": RE + "a lone heavily armored English knight with a lowered lance charging on a huge warhorse toward a lightly armed rider on a small grey pony holding a battle axe at the edge of a wood, Scottish spearmen watching behind, seen from a distance from the side" + END,
    "randolph_schiltron": RE + "a tight bristling oval formation of " + SCS + " in an open field surrounded by circling English knights on warhorses, a stone castle on a rock in the distance, dust, seen from a high distance" + END,
    "carse_night": RE + "night, an English army camp crammed onto a wet flat boggy meadow between two small streams, campfires, tired soldiers in armour sitting in the mud by tethered horses, seen from a distance" + END,
    "gloucester_charge": RE + "morning, a small group of English knights without heraldic surcoats charging on warhorses straight into a dense wall of long Scottish spears, seen from far behind the knights" + END,
    "keith_charge": RE + "Scottish light horsemen on small ponies charging from the side into a scattered line of English longbowmen on a boggy meadow, seen from a high distance" + END,
    "smallfolk_charge": RE + "a crowd of Scottish servants and carters waving cloths tied to long poles like banners running down a green hillside toward a battle on the meadow below, seen from far behind" + END,
    # 썸네일 배경: 2026-11-28 사용자 지시 — 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright daylight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: battle of Bannockburn 1314. Seen from a high aerial angle: three huge bristling oval formations of Scottish spearmen with long spears and blue banners advancing down from a green wooded slope, pushing a crowded mass of English knights in shining armour with red pennants back into a muddy boggy meadow and a winding stream, a castle on a high rock far in the distance. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags.",
    "thumb_bg2": "Epic historical war illustration, bright daylight, clear blue sky, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: English knights in shining armour with red pennants and their warhorses stuck in a muddy stream and bog, in front of a bristling wall of long Scottish spears with blue banners. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags.",
    "thumb_bg3": "Epic historical war illustration, bright daylight, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a lone armored English knight on a huge warhorse with a lowered lance charging at a king on a small grey pony raising a battle axe, green meadow and wood, a Scottish army watching in the background. No blood, no text, no letters, no logos, no watermark, no frame, no borders, no modern national flags.",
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
# target_sec: 승현 eleven_v3 실측(EP13 7,479자 = 18:36 → 초당 약 6.7자) → 미리보기 실측으로 갱신
board = {"title": "늪으로 걸어 들어간 대군: 배넉번 전투", "subtitle": "두 배가 넘는 잉글랜드군이 개울과 늪 사이에 갇힌 날 · 1314년",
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
