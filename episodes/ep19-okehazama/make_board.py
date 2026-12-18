# EP19 (한국어 《격전의 세계사》) 오케하자마 전투 (1560) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 표준: 지도사 방식 + DocuKit + 승현 eleven_v3 · 롱폼·후킹·말투 표준 · 자막 영구 규칙(sub_max 18 · sub_ideal 14)
# 막 번호: Act 1 = 콜드 오프닝, Act 2~7 = 본편
# 전장: 오와리 동남쪽 나루미·오다카 일대의 낮은 언덕 — 요새·성·본진·진군로 위치는 개략(전장 자체가 도요아케·나고야 두 설로 갈림), 해안선은 오늘날 지형 기준
# 색: 오다군 파랑 · 이마가와군 빨강 · 마쓰다이라(모토야스) 주황

SUBS_EP = [
    ("천오백육십년 음력 오월 십구일", "1560년 음력 5월 19일"), ("천오백육십년 음력 오월 십이일", "1560년 음력 5월 12일"), ("오월 십팔일", "5월 18일"),
    ("천팔백구십구년", "1899년"), ("천구백팔십년대", "1980년대"), ("십육세기", "16세기"),
    ("오후 한 시", "오후 1시"), ("오후 두 시", "오후 2시"), ("아침 여덟 시", "아침 8시"), ("오전 열 시", "오전 10시"),
    ("사만 오천", "4만 5천"), ("이만 오천", "2만 5천"), ("이만 명", "2만 명"), ("이천에서 삼천", "2천에서 3천"), ("오천에서 육천", "5천에서 6천"), ("이천 명", "2천 명"), ("이백 명", "200명"), ("오십 명", "50명"), ("다섯 명", "5명"),
    ("삼백 기", "300기"), ("오십 기", "50기"), ("삼천이", "3천이"), ("백이십 킬로미터", "120km"), ("십이 킬로미터", "12km"),
    ("스물여섯 살", "26살"), ("열아홉 살", "19살"), ("여섯 살", "6살"), ("인간 오십 년", "인간 50년"),
    ("열 배", "10배"), ("두 배", "2배"), ("네다섯 번", "4~5번"), ("이십 분", "20분"), ("한 시간", "1시간"), ("세 가지", "3가지"), ("이 년 뒤", "2년 뒤"), ("이십 년", "20년"), ("두 시간", "2시간"),
    ("열세 척", "13척"), ("백 척", "100척"),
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




# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-17)
PH = {
    "dugovics": ("File:Dugovics.jpg", "두고비치 티투스의 희생 · 바그네르 샨도르 · 1859년", ("바그네르 샨도르 그림", "1859년 · 후대 그림")),
    "mehmed": ("File:Bellini, Gentile - Sultan Mehmet II.jpg", "메흐메트 2세 · 젠틸레 벨리니 · 1480년", ("메흐메트 2세", "1480년 초상")),
    "hunyadi": ("File:Tucrcoczy Janos Iancu de Hunedoara Brunnner Ausgabe.jpg", "후녀디 야노시 · 투로치 『헝가리 연대기』 목판화 · 1488년", ("후녀디 야노시", "1488년 목판화")),
    "capistrano": ("File:San Giovanni da Capistrano.jpg", "카피스트라노의 요한 · 제단화 · 1480년대 · 라퀼라 국립미술관", ("카피스트라노", "1480년대 제단화")),
    "cap_battle": ("File:San Giovanni da Capistrano in battle.jpg", "싸움터의 카피스트라노 · 제단화 부분 · 1480년대", ("싸움터의 카피스트라노", "1480년대 제단화 부분")),
    "constant": ("File:Siege of Constantinople BnF MS Fr 9087.jpg", "콘스탄티노플 포위 · 15세기 사본 삽화 · 프랑스 국립도서관", ("콘스탄티노플 포위", "15세기 사본 삽화")),
    "fortress": ("File:Fortress Belgrade.jpg", "베오그라드 · 1521년 함락을 새긴 옛 판화", ("베오그라드 옛 판화", "1521년 함락 장면")),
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
unit = lambda p, t, color="red", at=0.1, pulse=False, on=None: dict({"k": "unit", "p": p, "text": t, "color": color}, **({"on": on} if on else {"at": at}), **({"pulse": True} if pulse else {}))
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
# 사진: 위키미디어 공용 파일명을 웹 검색으로 확인한 것만 (2026-12-18)
PH = {
    "nobunaga": ("File:Oda-Nobunaga.jpg", "오다 노부나가 · 가노 소슈 그림 · 1583년 · 조코지", ("오다 노부나가", "1583년 초상")),
    "yoshimoto": ("File:Imagawa-Yoshimoto-Ukiyo-e.jpg", "이마가와 요시모토 · 후대 우키요에", ("이마가와 요시모토", "후대 우키요에")),
    "ieyasu": ("File:Tokugawa Ieyasu2.JPG", "도쿠가와 이에야스 · 가노 단유 그림 · 17세기", ("도쿠가와 이에야스", "17세기 초상")),
    "ukiyo": ("File:Bishū Okehazama-gassen.jpg", "우타가와 도요노부 『비슈 오케하자마 합전』 · 1883년", ("오케하자마 합전", "1883년 우키요에")),
    "ukiyo2": ("File:Bunka 00.jpg", "미기타 도시히데 「이마가와 요시모토 오케하자마 대합전도」 · 메이지 시대", ("오케하자마 대합전도", "메이지 시대 우키요에")),
}

# ===== 좌표 (경도, 위도) — 요새·본진은 개략 =====
P = {
    "kiyosu": [136.844, 35.215, "기요스성"], "atsuta": [136.908, 35.128, "아쓰타 신궁"], "zenshoji": [136.9578, 35.0866, "젠쇼지 요새"], "nakajima": [136.9608, 35.0798, "나카지마 요새"],
    "narumi": [136.9508, 35.0832, "나루미성"], "washizu": [136.9385, 35.0598, "와시즈 요새"], "marune": [136.9460, 35.0587, "마루네 요새"], "odaka": [136.9300, 35.0617, "오다카성"],
    "kutsukake": [137.0275, 35.0625, "구쓰카케성"], "camp": [137.0000, 35.0410, "오케하자마 산"], "toyoake": [137.0044, 35.0442, "도요아케 옛 싸움터"], "nagoya_ok": [136.9990, 35.0395, "나고야 오케하자마"],
    "sunpu": [138.383, 34.977, "슨푸"], "okazaki": [137.159, 34.956, "오카자키"], "kyoto": [135.768, 35.011, "교토"], "kofu": [138.568, 35.662, "다케다 · 가이"], "odawara": [139.153, 35.250, "호조 · 오다와라"],
    "owari": [136.88, 35.20, "오와리"], "mikawa": [137.35, 34.92, "미카와"], "totomi": [137.85, 34.80, "도토미"], "suruga": [138.35, 35.10, "스루가"],
}
V = {
    "japan": {"center": [137.0, 35.4], "span": 8.0}, "tokai": {"center": [137.6, 35.08], "span": 3.4}, "owari": {"center": [136.94, 35.13], "span": 0.62},
    "front": {"center": [136.972, 35.064], "span": 0.17}, "field": {"center": [136.982, 35.055], "span": 0.11}, "camp": {"center": [136.998, 35.046], "span": 0.06},
}
LAND = {"home": ["392"], "foreign": []}

ODA_C = "#1f5fbf"
IMA_C = "#c9242c"
MAT_C = "#e07b1a"
FORT_C = "#4a4038"

NOBU1 = [[136.844, 35.215], [136.872, 35.172], [136.908, 35.128]]
NOBU2 = [[136.908, 35.128], [136.928, 35.112], [136.945, 35.098], [136.9578, 35.0866]]
NOBU3 = [[136.9578, 35.0866], [136.9595, 35.0832], [136.9608, 35.0798]]
NOBU4 = [[136.9608, 35.0798], [136.972, 35.0700], [136.985, 35.0575], [136.996, 35.0445]]
DETOUR = [[136.9578, 35.0866], [136.976, 35.0955], [137.004, 35.0890], [137.019, 35.0690], [137.004, 35.0460]]
DETOUR2 = [[136.9640, 35.0790], [136.985, 35.0800], [137.006, 35.0640], [137.002, 35.0470]]
IMA_MARCH = [[138.383, 34.977], [138.10, 34.80], [137.75, 34.70], [137.40, 34.76], [137.159, 34.956], [137.03, 35.06]]
IMA_CAMP = [[137.0275, 35.0625], [137.015, 35.0520], [137.001, 35.0420]]
MOTO = [[137.005, 35.0500], [136.968, 35.0540], [136.933, 35.0610]]
TO_KYOTO = [[136.95, 35.10], [136.40, 35.05], [135.80, 35.01]]
RETREAT = [[136.998, 35.0430], [137.014, 35.0470], [137.030, 35.0600]]
WIND = [[136.955, 35.0620], [136.972, 35.0560], [136.990, 35.0500]]
SASA = [[136.9608, 35.0798], [136.968, 35.0730], [136.973, 35.0690]]
IMA_DOM = [[137.0, 35.15], [137.45, 35.25], [138.0, 35.40], [138.75, 35.45], [138.95, 35.05], [138.45, 34.65], [137.6, 34.62], [137.0, 34.70]]

FORTS = lambda at=0: [dict({"k": "obj", "p": p, "text": "", "color": ODA_C}, at=at) for p in (P["zenshoji"][:2], P["nakajima"][:2], P["washizu"][:2], P["marune"][:2])]
CASTLES = lambda at=0: [dict({"k": "obj", "p": p, "text": "", "color": IMA_C}, at=at) for p in (P["narumi"][:2], P["odaka"][:2])]
PHX = lambda path, color, face, d, on=None, at=0, px=5, **kw: dict({"k": "phalanx", "path": path, "depth": list(d), "face": face, "px": px, "color": color}, **({"on": on} if on else {"at": at}), **kw)
CAMPZ = lambda at=0, on=None, text=None: dict(zone([[136.9935, 35.0375], [136.9990, 35.0360], [137.0055, 35.0390], [137.0060, 35.0445], [137.0010, 35.0465], [136.9950, 35.0440]], text, at, on, IMA_C), op=0.45)
MAIN = lambda at=0, on=None: [PHX([[136.9930, 35.0425], [137.0040, 35.0450]], IMA_C, -1, (4, 4, 4), on, at, px=6)]
ODA = lambda p0=None, at=0, on=None, **kw: [PHX(p0 or [[136.9650, 35.0700], [136.9720, 35.0640]], ODA_C, 1, (3, 3), on, at, px=6, **kw)]

LEG = [{"icon": "ally", "text": "오다군", "color": ODA_C}, {"icon": "enemy", "text": "이마가와군", "color": IMA_C}]
LEG_F = LEG + [{"icon": "line", "text": "마쓰다이라 모토야스", "color": MAT_C}, {"icon": "line", "text": "요새 · 본진 위치는 개략", "color": FORT_C}]


def mv(view, base, leg, scale, dem=False, tilt=0):
    def f(n, items, flight=None, vil=True, **kw):
        vis = {k: kw.pop(k) for k in ("counters", "tone", "stamp", "hud", "flightDur") if k in kw}
        if flight:
            vis["flight"] = flight
        sc(n, m(flight[0] if flight else view, view, (base() if vil else []) + items, tilt=tilt, **({"demSea": True} if dem else {}), **vis), legend=leg, scale=scale, **kw)
    return f


JAPAN = mv("japan", lambda: [], LEG, "200 km")
TOKAI = mv("tokai", lambda: [], LEG, "50 km")
OWARI = mv("owari", lambda: [], LEG, "5 km", True)
FRONT = mv("front", lambda: FORTS() + CASTLES(), LEG_F, "2 km", True, 6)
FIELD = mv("field", lambda: CASTLES(), LEG_F, "1 km", True, 8)
CAMP = mv("camp", lambda: [], LEG_F, "500 m", True, 8)
A = lambda n, img, title, sub=None, date=None, vis=None, **kw: sc(n, ai(img, lower={**({"date": date} if date else {}), "title": title, **({"sub": sub} if sub else {})}, **(vis or {})), label="재연 일러스트", **kw)
PHO = lambda n, key, text=None, on=None, pos="50% 40%", vis=None, my=0.12, **kw: sc(n, ph(key, pos=pos, marks=[mk(text, 0.5, my, on)] if text else None, **(vis or {})), label=plabel(key), **kw)
QUESTION = "열 배의 적 앞에서\n노부나가는 왜 성을 버리고\n폭풍 속으로 달렸을까"
MID = []

# ===== 제1막 · 콜드 오프닝 =====
FIELD(2, ODA(on="언덕") + MAIN(0.6) + [CAMPZ(0.4)], flight=["japan", "owari", "front", "field"], flightDur=5.0, hud=True, tone="night", date="1560. 5. 19 (음력)", clock="오후 1시",
      hook={"hud": [HUD("1560년 음력 5월 19일", "오와리 · 오케하자마", "오후 1시", on="오와리")]}, sfx=SW(0) + PING(2.6), src=[1, 2])
A(1, "storm_hail", "하늘이 무너지다", "장대비와 우박", src=[2])
FRONT(2, ODA([[136.9620, 35.0760], [136.9680, 35.0710]], on="빗속을") + MAIN(0) + [CAMPZ(0), unit([136.9650, 35.0735], "오다군 2천 미만", ODA_C, 0.3), badge("camp", "이마가와군 2만+", IMA_C, on="이만", dy=-70)], tone="night",
      hook={"hud": [HUD("2천 vs 2만+", "열 배 넘는 적", on="이만")]}, src=[1, 2])
PHO(2, "nobunaga", "성에서 버텨라?", "틀어박혀", pos="50% 6%", my=0.74, src=[2])
FRONT(1, [mark("washizu", "red", on="요새"), mark("marune", "red", on="요새"), badge([136.9420, 35.0592], "새벽에 함락", IMA_C, on="무너졌죠", dy=80)], tone="night", hook={"hud": [HUD("요새 둘 함락", "새벽", on="무너졌죠")]}, src=[2])
sc(2, black("뒤로 돌아간 기습?", "쓰러진 건 대군의 대장"), hook={"neg": {"text": "적의 뒤로 돌아간 기습", "on": "몰래", "xOn": "쓰러진"}}, src=[2, 4])
OWARI(1, [LOCK("kiyosu", 0), LOCK("camp", 0)], hook={"question": {"text": QUESTION, "at": 0.02}})
sc(1, {"type": "titlecard", "title": "폭우 속으로 달린 이천 명", "sub": "오케하자마 전투 · 1560년", "at": 0, "q": pin("ukiyo")}, flash=True)
next_act()

# ===== 제2막 · 바다 길의 제일 활잡이 =====
JAPAN(1, [], pauseBefore=0.5, chapter={"num": "제2막", "title": "바다 길의 제일 활잡이"}, date="16세기", clock="", sfx=SW(0))
JAPAN(2, [badge([136.2, 36.6], "전국 시대", "#111", on="전국", dy=0), LOCK("kyoto", on="나라")], src=[3])
TOKAI(2, [dict(zone(IMA_DOM, None, 0, "이마가와", IMA_C), op=0.35), LOCK("sunpu", on="이마가와")], src=[3])
PHO(1, "yoshimoto", "이마가와 요시모토", "요시모토였는데요", pos="50% 10%", my=0.74, src=[3])
TOKAI(2, [dict(zone(IMA_DOM, None, 0, None, IMA_C), op=0.35), badge("suruga", "스루가", IMA_C, on="스루가와", dy=0), badge("totomi", "도토미", IMA_C, on="도토미", dy=0), badge("mikawa", "미카와", IMA_C, on="미카와까지", dy=0)], src=[2, 3])
A(2, "yoshimoto_court", "바다 길의 제일 활잡이", "이마가와 요시모토")
JAPAN(3, [LOCK("sunpu", 0), LOCK("kofu", on="다케다와"), LOCK("odawara", on="호조입니다"), dash_b([[138.40, 35.02], [138.55, 35.60]], on="다케다와"), dash_b([[138.45, 35.00], [139.10, 35.22]], on="호조입니다")], src=[3])
JAPAN(2, [LOCK("sunpu", 0), red_a([[138.3, 35.0], [137.4, 35.0], [136.95, 35.15]], on="서쪽이죠", w=1.2)])
TOKAI(2, [dict(zone(IMA_DOM, None, 0, None, IMA_C), op=0.3), LOCK("kiyosu", on="오와리라는"), badge("owari", "오와리", ODA_C, on="오와리라는", dy=-60)])
PHO(2, "nobunaga", "오다 노부나가 · 26살", "스물여섯", pos="50% 6%", my=0.74, src=[2])
A(1, "owari_market", "작지만 부유한 나라", "오와리의 항구와 시장")
A(2, "young_lord", "바보 영주라 불린 젊은이", src=[2])
OWARI(1, [LOCK("kiyosu", 0.1)], date="1559", src=[3])
OWARI(3, [LOCK("kiyosu", 0), LOCK("narumi", on="나루미성과"), LOCK("odaka", on="오다카성이"), dict(zone([[136.92, 35.07], [136.96, 35.095], [137.04, 35.075], [137.03, 35.05], [136.93, 35.05]], "이마가와 쪽", 0, "넘어갔거든요", IMA_C), op=0.3)], src=[3])
sc(1, punch("안방 문 앞의 남의 창고"))
FRONT(2, [], src=[2])
FRONT(2, [badge("zenshoji", "젠쇼지", ODA_C, on="젠쇼지와", dy=-60), badge("nakajima", "나카지마", ODA_C, on="나카지마", dy=60), badge("washizu", "와시즈", ODA_C, on="와시즈와", dy=60), badge("marune", "마루네", ODA_C, on="마루네", dy=-60)], src=[2])
FRONT(1, [ring("narumi", 0.9, None, ODA_C, on="식량"), ring("odaka", 0.9, None, ODA_C, on="식량")])
TOKAI(2, [dict(zone(IMA_DOM, None, 0, None, IMA_C), op=0.3), LOCK("mikawa", on="미카와까지")])
A(2, "yoshimoto_resolve", "요시모토의 결심", "오와리를 누르자")
JAPAN(2, [LOCK("kyoto", on="교토로"), dash_r(TO_KYOTO, on="교토로"), badge("kyoto", "상경설?", "#111", on="퍼져", dy=-70), badge([137.2, 35.0], "국경 정리설", IMA_C, on="학자들은", dy=80)], src=[2, 3])
OWARI(1, [LOCK("kiyosu", 0), LOCK("narumi", 0), LOCK("odaka", 0)])
next_act()

# ===== 제3막 · 아무 말 없는 밤 =====
TOKAI(1, [LOCK("sunpu", 0.1)], pauseBefore=0.5, chapter={"num": "제3막", "title": "아무 말 없는 밤"}, date="1560. 5. 12", sfx=SW(0), src=[5])
sc(3, cmp("신장공기", "4만 5천", "메이지 육군 연구", "2만 5천", "red", "red"), src=[2])
TOKAI(3, [LOCK("sunpu", 0), badge("owari", "약 10배", "#111", on="열 배", dy=-70)], counters=[cnt(25000, "명", "이마가와군 · 흔히 드는 수", on="이만 오천도"), cnt(2000, "명", "오다군 · 약", on="열 배")], src=[2])
TOKAI(2, [red_a(IMA_MARCH, on="바닷가", w=1.2)], counters=[cnt(120, "km", "슨푸~국경 · 직선 넘게", on="백이십")], src=[5])
OWARI(1, [LOCK("kutsukake", on="구쓰카케성에"), red_a([[137.12, 35.00], [137.0275, 35.0625]], at=0.1)], date="1560. 5. 18", src=[2, 5])
PHO(2, "ieyasu", "마쓰다이라 모토야스", "모토야스였죠", pos="50% 8%", my=0.74, src=[2])
TOKAI(2, [LOCK("okazaki", 0.1, "미카와 · 오카자키"), badge("okazaki", "훗날 도쿠가와 이에야스", MAT_C, on="도쿠가와", dy=80)])
A(3, "hostage_boy", "인질로 자란 소년", "마쓰다이라 모토야스")
FRONT(3, [LOCK("odaka", on="오다카성에"), arr(MOTO, MAT_C, w=1.1, on="식량을")], src=[2])
FRONT(2, [arr(MOTO, MAT_C, 0, 1.1), badge("odaka", "인질 신세를 벗을 기회?", MAT_C, on="인질", dy=-80)])
FRONT(1, [red_a([[136.9300, 35.0617], [136.9375, 35.0598]], on="칼끝은", w=0.9), red_a([[136.9600, 35.0520], [136.9475, 35.0580]], on="칼끝은", w=0.9)])
OWARI(2, [LOCK("kiyosu", on="기요스성에"), badge("kiyosu", "내일 새벽 공격", IMA_C, on="내일", dy=-75)], tone="night", clock="밤")
A(3, "council", "기요스성의 밤", "성에서 버티자", vis={"kb": "left"})
OWARI(1, [LOCK("kiyosu", 0), LOCK("kutsukake", 0), badge("kutsukake", "열 배의 적", IMA_C, on="열 배의", dy=-70)], tone="night")
A(3, "small_talk", "싸움 이야기는 없었다", "잡담만 늘어놓은 밤", src=[2])
sc(3, doc("가신들의 탄식", ["운이 다하면", "지혜의 거울도 흐려진다"], "탄식", "『신장공기』 요지 · 재구성"), src=[2])
OWARI(1, [LOCK("kiyosu", 0), badge("kiyosu", "겁을 먹었나?", "#111", on="겁을", dy=-75)], tone="night")
FRONT(2, [red_a([[136.9300, 35.0617], [136.9375, 35.0598]], 0.1, 0.9), red_a([[136.9600, 35.0520], [136.9475, 35.0580]], 0.1, 0.9), clash("washizu", on="와시즈와", size=0.8), clash("marune", on="와시즈와", size=0.8)], tone="night", date="1560. 5. 19", clock="새벽", sfx=FAR(0.3), src=[2])
A(2, "atsumori_dance", "새벽의 춤", "아쓰모리", src=[1, 2])
sc(2, text("인간 오십 년", "yellow", "꿈이요 허깨비로다"), src=[1])
A(2, "armor_up", "서서 먹은 아침", "출진", src=[2])
OWARI(3, [LOCK("kiyosu", 0), dash_b(NOBU1, on="달려")], counters=[cnt(6, "기", "기요스를 나선 말 탄 사람", on="여섯이")], tone="night", clock="새벽 4시쯤", src=[2, 5])
next_act()

# ===== 제4막 · 연기가 오르는 아침 =====
MID.append(nid())
OWARI(1, [LOCK("kiyosu", 0), blue_a(NOBU1, 0.2, 1.1), LOCK("atsuta", on="아쓰타")], counters=[cnt(12, "km", "기요스~아쓰타 · 약", on="십이")], pauseBefore=0.5, chapter={"num": "제4막", "title": "연기가 오르는 아침"}, clock="아침", sfx=SW(0), src=[2])
A(2, "atsuta_shore", "바다에 닿은 신궁", "그 시절의 아쓰타")
OWARI(3, [blue_a(NOBU1, 0, 1.1), LOCK("atsuta", 0)], counters=[cnt(200, "명", "따라붙은 병사 · 남짓", on="이백")], clock="아침 8시쯤", src=[2, 5])
A(2, "shrine_prayer", "승리를 빌다", "아쓰타 신궁")
FRONT(2, [clash("washizu", 0.1, 1.0), clash("marune", 0.1, 1.0), badge([136.9420, 35.0592], "검은 연기", "#111", on="연기가", dy=80)], src=[2])
FRONT(2, [badge("marune", "사쿠마 모리시게 전사", ODA_C, on="사쿠마", dy=-70), arr([[136.9600, 35.0530], [136.9480, 35.0585]], MAT_C, w=1.0, on="모토야스의")], src=[2])
OWARI(2, [LOCK("atsuta", 0), LOCK("kiyosu", 0), badge("atsuta", "돌아가지 않는다", ODA_C, on="돌아가지", dy=-75)])
OWARI(2, [blue_a(NOBU2, on="안쪽", w=1.1), badge([136.915, 35.085], "밀물에 잠기는 길", "#2f7ab8", on="밀물이", dy=0)])
FRONT(4, [LOCK("zenshoji", on="젠쇼지"), PHX([[136.9550, 35.0885], [136.9610, 35.0880]], ODA_C, 1, (3, 3), on="병력이", px=6)], counters=[cnt(2000, "명", "오다군 · 적게 보면", on="이천에서"), cnt(3000, "명", "오다군 · 많게 보면", on="삼천")], clock="오전 10시쯤", src=[1, 2])
FRONT(3, [blue_a(SASA, on="달려든", w=0.9), badge("nakajima", "사사 · 센슈", ODA_C, on="사사", dy=70)], clock="정오쯤", src=[2])
A(2, "sasa_charge", "먼저 달려든 두 장수")
FRONT(1, [mark([136.9700, 35.0715], "red", on="목숨을"), mark([136.9720, 35.0695], "red", on="목숨을")], counters=[cnt(50, "명", "전사 · 가까이", on="오십")], src=[2])
FRONT(2, [dash_r([[136.972, 35.070], [136.985, 35.055], [136.997, 35.044]], on="요시모토에게"), LOCK("camp", on="요시모토에게")])
FIELD(3, MAIN(0) + [CAMPZ(0), LOCK("camp", 0)], clip=CLIP("요시모토의 말 · 『신장공기』 · 재구성", "내 창끝에는\n[[하늘의 마귀]]도 당하지 못한다", on="하늘의", pos="right"), src=[2])
OWARI(2, [LOCK("camp", on="오케하자마"), badge("camp", "오늘날 나고야 남동쪽 끝", "#111", on="남동쪽", dy=80)], src=[1, 2])
A(3, "yoshimoto_camp", "언덕 위 본진", "이마가와 요시모토")
FRONT(1, [], sfx=PING(0.3))
FRONT(2, [unit([136.9300, 35.0560], "오다카 수비", IMA_C, on="오다카성과"), unit([136.9508, 35.0780], "나루미 수비", IMA_C, on="나루미성에도"), unit([136.9440, 35.0520], "요새 공격 부대", MAT_C, on="요새를"), CAMPZ(0.1)], src=[2])
FRONT(2, [CAMPZ(0), ring("camp", 0.9, "본진", IMA_C, on="본진에")], counters=[cnt(5000, "명", "본진 · 적게 보면", on="오천에서"), cnt(6000, "명", "본진 · 많게 보면", on="육천쯤")], src=[2])
next_act()

# ===== 제5막 · 한 줄로 걸은 길 =====
MID.append(nid())
FRONT(2, [blue_a(NOBU3, on="나카지마", w=0.9), badge([136.9640, 35.0835], "논 사이 둑길", "#8a5a2b", on="둑길이었거든요", dy=0)], pauseBefore=0.5, chapter={"num": "제5막", "title": "한 줄로 걸은 길"}, clock="정오 넘어", sfx=SW(0), src=[2, 4])
FRONT(2, [line(NOBU3, 0, "#ffd400"), dash_r([[136.996, 35.0445], [136.9608, 35.0798]], on="훤히")], clip=CLIP("『신장공기』 · 재구성", "말 [[한 필씩]]밖에\n지나갈 수 없는 길", on="한 필씩", pos="right"), src=[2, 4])
A(3, "retainers_bridle", "말고삐를 붙잡은 가신들")
FRONT(2, [blue_a(NOBU3, on="뿌리치고", w=1.0), LOCK("nakajima", on="나카지마로")], counters=[cnt(2000, "명", "나카지마의 오다군 · 미만", on="이천 명이")], src=[2, 4])
FRONT(2, [LOCK("nakajima", 0), dash_b(NOBU4[:2], on="앞으로")])
A(1, "speech", "병사들 앞에 선 노부나가")
sc(4, doc("노부나가의 말", ["저 적은 밤새 걷고 지쳤다", "우리는 새 힘이다", "운은 하늘에 달렸다"], "출진", "『신장공기』 요지 · 재구성"), src=[2])
FRONT(1, [LOCK("nakajima", 0)])
sc(2, punch("목을 베지 마라", "이기기만 하면 된다"), src=[2])
FRONT(3, [LOCK("nakajima", 0), badge("nakajima", "공 = 벤 목의 수", "#111", on="셈했거든요", dy=-70)])
FRONT(2, [blue_a(NOBU4, on="멈춥니다", w=1.2), LOCK("camp", on="하나만", text="목표 · 요시모토")])
sc(2, black("이 연설은 틀렸다", "눈앞의 적은 쉬고 있었다"))
FRONT(2, [unit([136.9460, 35.0560], "밤새 싸운 부대", MAT_C, on="모토야스"), CAMPZ(0), ring("camp", 0.9, "푹 쉰 본진", IMA_C, on="푹")], src=[2])
FRONT(2, ODA([[136.9640, 35.0760], [136.9700, 35.0710]], on="나아갔죠") + [dash_b(NOBU4[1:], on="나아갔죠")])
FIELD(2, ODA([[136.9720, 35.0640], [136.9780, 35.0600]], 0) + MAIN(0) + [CAMPZ(0)], tone="night", clock="오후 1시쯤", sfx=[{"id": "wind", "at": 0.3, "db": -30}], src=[2])
A(2, "hail_storm", "돌과 얼음을 던지는 듯한 비", src=[2])
FIELD(1, ODA([[136.9720, 35.0640], [136.9780, 35.0600]], 0) + MAIN(0) + [CAMPZ(0)], tone="night")
FIELD(3, ODA([[136.9720, 35.0640], [136.9780, 35.0600]], 0) + MAIN(0) + [CAMPZ(0), line(WIND, 0, "#9fd0ff", on="바람은"), badge([136.9600, 35.0600], "서풍 →", "#2f7ab8", on="바람은", dy=0), badge("camp", "얼굴을 때리는 비", IMA_C, on="얼굴을", dy=-70)], tone="night", src=[2])
A(1, "camphor_tree", "쓰러진 녹나무", src=[2])
A(3, "imagawa_shelter", "비를 피한 병사들")
FIELD(2, ODA([[136.9790, 35.0590], [136.9850, 35.0550]], on="발소리도") + MAIN(0) + [CAMPZ(0)], tone="night")
A(2, "wet_guns", "불붙지 않는 화승총")
FIELD(1, ODA([[136.9850, 35.0530], [136.9910, 35.0495]], on="다가갔죠") + MAIN(0) + [CAMPZ(0)], tone="night")
next_act()

# ===== 제6막 · 걸려라 =====
MID.append(nid())
FIELD(2, ODA([[136.9850, 35.0530], [136.9910, 35.0495]], 0) + MAIN(0) + [CAMPZ(0)], pauseBefore=0.5, chapter={"num": "제6막", "title": "걸려라"}, clock="오후 2시 전", sfx=SW(0), src=[2])
sc(2, punch("걸려라!", "그날의 돌격 명령"), src=[2])
FIELD(1, ODA([[136.9850, 35.0530], [136.9910, 35.0495]], 0, run=110, runOn="내달립니다") + MAIN(0) + [CAMPZ(0), swarm([[136.988, 35.052], [136.994, 35.047], [136.999, 35.043]], ODA_C, 120, 1.6, on="내달립니다")], sfx=FAR(0.3))
A(2, "charge_uphill", "언덕을 향한 돌격")
FIELD(2, MAIN(0) + [CAMPZ(0), dash_r(RETREAT, on="무너졌다고"), dash_r([[136.995, 35.0420], [137.010, 35.0360]], on="무너졌다고")], src=[2])
A(1, "abandoned_palanquin", "버려진 가마")
CAMP(3, [LOCK("camp", 0)], counters=[cnt(300, "기", "요시모토 곁 · 처음", on="삼백"), cnt(50, "기", "남은 호위", on="오십")], src=[2])
A(3, "nobunaga_spear", "말에서 내린 대장", "오다 노부나가")
FRONT(4, [LOCK("toyoake", on="덴가쿠하자마라는"), LOCK("nagoya_ok", on="나고야시"), badge("camp", "오케하자마 산은 어디?", "#111", on="오케하자마 산이라고만", dy=-80)], src=[1, 2])
CAMP(3, [LOCK("toyoake", 0), LOCK("nagoya_ok", 0), line([P["toyoake"][:2], P["nagoya_ok"][:2]], 0, "#ffd400", on="걸어서")], counters=[cnt(20, "분", "걸어서 · 남짓", on="이십")])
A(3, "final_clash", "마지막 순간", src=[2])
PHO(3, "ukiyo2", "후대에 그린 마지막 싸움", "모리", pos="50% 40%", src=[2])
PHO(3, "yoshimoto", "바다 길의 제일 활잡이", "마흔을", pos="50% 10%", my=0.74, date="1560. 5. 19", clock="오후 2시쯤", src=[2])
FRONT(2, [dash_r(RETREAT + [[137.06, 35.07]], on="흩어져"), LOCK("kutsukake", 0.2)])
FRONT(2, [LOCK("camp", 0)], counters=[cnt(3000, "명", "신장공기의 적 목 · 넘게", on="삼천이")], src=[2])
FRONT(1, [arr([[136.9300, 35.0617], [136.990, 35.030], [137.10, 34.98]], MAT_C, w=1.0, on="버렸습니다")], src=[2])
FRONT(2, [LOCK("narumi", on="나루미성만은", text="나루미성 · 오카베 모토노부")], src=[2])
A(2, "okabe_gate", "열리지 않은 성문", "나루미성", src=[2])
A(3, "sword", "요시모토의 칼")
next_act()

# ===== 제7막 · 뒤로 돌아간 기습은 없었다 =====
FRONT(1, [], pauseBefore=0.5, chapter={"num": "제7막", "title": "뒤로 돌아간 기습은 없었다"}, date="", clock="", sfx=SW(0))
FRONT(3, [dash_b(DETOUR, on="크게"), badge([137.012, 35.094], "옛 정설 · 우회 기습", "#111", on="본보기였죠", dy=0)], src=[2, 4])
PHO(1, "ukiyo", "후대의 오케하자마", "어디서", src=[1])
sc(2, doc("오제 호안의 신장기", ["에도 시대 초에 나온 책", "노부나가를 영웅으로 그림", "신장공기를 크게 부풀림"], "각색", "연구 요지"), src=[2])
FRONT(2, [dash_b(DETOUR, 0.1), badge([137.012, 35.094], "참모본부 공인", "#111", on="공식으로", dy=0)], date="1899", src=[4])
FRONT(3, [blue_a(NOBU3, on="나카지마로", w=1.0), blue_a(NOBU4, on="곧장", w=1.2)], date="", src=[2, 4])
FRONT(2, [blue_a(NOBU3, 0, 1.0), blue_a(NOBU4, 0, 1.2), badge("nakajima", "정면 공격설", ODA_C, on="정면으로", dy=70)], date="1980년대", src=[2])
FRONT(2, [blue_a(NOBU4, 0, 1.2), arr(DETOUR2, MAT_C, w=0.8, on="따로"), badge([137.008, 35.078], "별동대설?", MAT_C, on="따로", dy=0)], date="", src=[2])
sc(2, text("어떻게 이겼을까?", "yellow", "답은 세 가지"))
FRONT(2, [unit([136.9300, 35.0560], "오다카", IMA_C, 0), unit([136.9508, 35.0780], "나루미", IMA_C, 0), CAMPZ(0), badge("camp", "① 흩어진 적", IMA_C, on="흩어져", dy=-75)], src=[2])
FIELD(2, ODA([[136.9720, 35.0640], [136.9780, 35.0600]], 0) + MAIN(0) + [CAMPZ(0), line(WIND, 0, "#9fd0ff"), badge([136.9600, 35.0600], "② 하늘", "#2f7ab8", on="하늘이었습니다", dy=0)], tone="night", src=[2])
sc(2, punch("③ 목을 베지 마라", "단 한 가지 목표"))
FIELD(1, ODA([[136.9850, 35.0530], [136.9910, 35.0495]], 0) + MAIN(0) + [CAMPZ(0), blue_a(NOBU4[2:], on="앞으로만", w=1.2)])
OWARI(3, [LOCK("kiyosu", 0), badge("kiyosu", "농성하면 말라 죽는다", "#111", on="말라", dy=-75)])
OWARI(2, [LOCK("kiyosu", 0), LOCK("camp", on="국경에"), ring("camp", 1.2, "목표는 한 사람", "#ffd400", on="한 사람을")])
FRONT(2, [badge("zenshoji", "미끼였나?", "#111", on="미끼였다고", dy=-70)])
A(2, "rain_hill", "비가 지나간 언덕")
PHO(2, "nobunaga", "다시는 하지 않은 도박", "도박", pos="50% 6%", my=0.74)
TOKAI(2, [LOCK("okazaki", 0.1), arr([[136.93, 35.06], [137.05, 35.00], [137.159, 34.956]], MAT_C, w=1.1, on="오카자키로")], src=[3])
PHO(2, "ieyasu", "훗날의 도쿠가와 이에야스", "이에야스와", pos="50% 8%", my=0.74, counters=[cnt(20, "년", "두 사람의 동맹 · 넘게", on="이십")], date="1562", src=[3])
JAPAN(1, [LOCK("kiyosu", 0.1, "오와리"), LOCK("sunpu", 0.1)], date="")
A(3, "storm_end", "폭우 속의 두 시간")
sc(3, {"type": "endcard", "title": "폭우 속에 쓰러진 모든 이들을 기억하며", "q": pin("ukiyo")}, tail=1.0)
assert CUR["i"] == len(ACTS[CUR["act"]]) and CUR["act"] == len(ACTS) - 1, CUR

# ===== 그림 프롬프트 =====
RE = "Cinematic photorealistic historical reenactment, early summer 1560 in Owari province in central Japan, natural film color, 35mm documentary still, "
SAM = "sixteenth century Japanese foot soldiers in simple dark lacquered armour and conical hats"
END = ", people seen from behind or at a distance, calm restrained scene, bare poles without banners, plain unmarked cloth, clean image without any writing or symbols."
AI = {
    "storm_hail": RE + "a sudden violent thunderstorm with heavy rain and white hailstones over low green wooded hills and rice paddies, dark sky, a long column of " + SAM + " walking through the rain seen from behind" + END,
    "yoshimoto_court": RE + "a powerful middle-aged Japanese lord in rich court robes and a tall black cap seated in a wooden hall with sliding doors, retainers kneeling in rows, seen from the back of the hall" + END,
    "owari_market": RE + "a busy riverside port town with wooden warehouses, small cargo boats and a crowded market street, bright morning" + END,
    "young_lord": RE + "a young Japanese warlord in a loose untied kimono with a straw rope belt and messy topknot riding a horse along a dirt road, villagers watching, seen from behind" + END,
    "yoshimoto_resolve": RE + "a middle-aged Japanese lord in fine armour standing on a castle veranda looking west over a wide plain at dusk, seen from behind" + END,
    "hostage_boy": RE + "a small Japanese boy in a plain kimono sitting alone on the veranda of a large wooden mansion garden, guards standing far away, seen from behind" + END,
    "council": RE + "night, a group of worried samurai retainers sitting on a wooden floor in a dim castle hall lit by oil lamps, one young lord at the far end, seen from the back" + END,
    "small_talk": RE + "night, a relaxed young Japanese lord leaning on an armrest chatting casually while serious retainers sit stiffly, oil lamp light, seen from the side at a distance" + END,
    "atsumori_dance": RE + "pre-dawn, a young Japanese lord performing a slow traditional dance with a folding fan in a dim wooden hall lit by a single lamp, seen from behind" + END,
    "armor_up": RE + "dawn, a young samurai lord eating rice standing up while attendants tie his armour in a castle courtyard, horses waiting, seen from the side at a distance" + END,
    "atsuta_shore": RE + "morning, a large wooden Shinto shrine in a forest of tall camphor trees right beside a muddy tidal shore and the sea, a small group of mounted samurai arriving" + END,
    "shrine_prayer": RE + "morning, a samurai lord in armour standing in front of a wooden shrine gate among tall trees, a few hundred soldiers waiting behind him, seen from behind" + END,
    "sasa_charge": RE + "noon, a small band of " + SAM + " running forward across rice paddy dikes toward low wooded hills, seen from behind" + END,
    "yoshimoto_camp": RE + "a large military camp on a low wooded hill with curtains of plain white cloth stretched between poles, soldiers resting and eating, an older lord seated on a camp stool in the centre, seen from a distance" + END,
    "retainers_bridle": RE + "retainers in armour grabbing the bridle of a young lord's horse on a narrow raised path between flooded rice paddies, seen from the side at a distance" + END,
    "speech": RE + "a young samurai lord on horseback raising a spear in front of a column of " + SAM + " on a narrow path at the foot of a wooded hill, seen from behind" + END,
    "hail_storm": RE + "extreme close view of heavy rain and white hailstones bouncing off a muddy path and armour plates, dark stormy light" + END,
    "camphor_tree": RE + "a huge old camphor tree being blown over by a violent storm wind on a hill pass, rain lashing, no people" + END,
    "imagawa_shelter": RE + "soldiers in armour crouching under trees and white camp curtains to escape a heavy downpour on a wooded hill, seen from a distance" + END,
    "wet_guns": RE + "close view of an old matchlock gun lying on wet grass in heavy rain, the slow match soaked and dark, no people" + END,
    "charge_uphill": RE + "just after a storm, " + SAM + " with long spears charging up a muddy wooded slope toward white camp curtains, steam rising, seen from behind" + END,
    "abandoned_palanquin": RE + "an ornate black lacquered palanquin abandoned in mud among fallen white camp curtains and dropped spears on a wooded hillside after rain, no people" + END,
    "nobunaga_spear": RE + "a young samurai lord on foot holding a long spear among his soldiers in a chaotic melee on a muddy slope, seen from behind at a distance" + END,
    "final_clash": RE + "a few armoured samurai fighting with spears and swords in a narrow muddy hollow among trees, motion blur, seen from a distance" + END,
    "okabe_gate": RE + "a closed heavy wooden castle gate on a small hill castle with earthen walls, a few defenders on top, grey afternoon, seen from outside at a distance" + END,
    "sword": "Cinematic photorealistic still, an old Japanese sword with a plain blade lying on dark silk on a wooden table in a quiet shrine room, soft window light, clean image without any writing or symbols.",
    "rain_hill": RE + "late afternoon, sunlight breaking through clouds over a quiet low wooded hill with wet grass and puddles, an empty peaceful scene" + END,
    "storm_end": RE + "evening, a long line of tired " + SAM + " walking home along a road between rice paddies under a clearing sky after rain, seen from behind" + END,
    # 썸네일 배경: 밝은 낮·선명한 색·무슨 장면인지 한눈에 · 후보 3장
    "thumb_bg": "Epic historical war illustration, bright dramatic light breaking through storm clouds, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: Battle of Okehazama 1560. High aerial angle: a small army of Japanese samurai with long spears charging up a green wooded hill through heavy rain toward a huge camp of white curtains and thousands of soldiers. Bare poles, plain unmarked cloth, no writing.",
    "thumb_bg2": "Epic historical war illustration, bright daylight after rain, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a young Japanese samurai lord in black armour on a black horse raising a long spear at the front of his charging soldiers on a muddy green hillside, white camp curtains and fleeing enemy soldiers ahead, seen from behind. Bare poles, plain unmarked cloth, no writing.",
    "thumb_bg3": "Epic historical war illustration, vivid saturated natural colors, crisp sharp detail, high contrast, cinematic 16:9 wide shot. Scene: a violent thunderstorm with lightning and white hail over a green wooded hill, a long column of Japanese samurai with spears advancing in the rain at the foot of the hill, a large enemy camp of white curtains on top, blue sky breaking at the edge. Bare poles, plain unmarked cloth, no writing.",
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
# target_sec: 승현 eleven_v3 실측(EP17 7,835자 = 19:36 → 초당 약 6.66자) → 미리보기 실측으로 갱신
board = {"title": "폭우 속으로 달린 이천 명: 오케하자마 전투", "subtitle": "열 배의 적 앞에서 노부나가가 성을 버리고 폭풍 속으로 달린 이유 · 1560년",
         "lang": "ko", "sub_max": 18, "sub_ideal": 14, "voice": "0mlAtfsvMzFpppUuNWkV", "tts_model": "eleven_v3", "tempo": 1.0, "max_pause": 0.65,
         "look": "archive", "sub_style": "dark", "map_tone": "day", "card_max": 0.25,
         "tts_mode": "act", "style": 2, "sfx_policy": "doc", "bgm_rel_db": -24, "sync_limit": 0.5,
         "target_sec": round(chars / 6.66), "midrolls": MID, "land": LAND, "places": P, "views": V, "music": music, "ai_images": AI, "scenes": S}
(HERE / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
types = collections.Counter(s["visual"]["type"] for s in S)
CARD = {"text", "black", "document", "compare", "bars", "checklist", "reasons", "punch", "quotes"}
print("scenes", len(S), "chars", chars, "target", board["target_sec"], "mid", MID, "chap", [sid(i) for i in chap],
      "ai", len(AI), "pins", len(PINS), dict(types))
print("map %.0f%% · card %.0f%%" % (100 * types["map"] / len(S), 100 * sum(types[k] for k in CARD) / len(S)))
