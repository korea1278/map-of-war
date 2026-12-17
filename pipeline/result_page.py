"""완성 결과를 저장소 페이지 한 장(RESULT.md)에 모은다 (2026-12-17 사용자 지시 "결과값이 항상 안 나온다").

python3 result_page.py <ep>  → results/<ep>.md, 그리고 가장 최근 완성 편이면 RESULT.md 도 같은 내용으로 쓴다

영상·자막 받기 링크 + 썸네일 + upload_ko.md(제목·설명글·태그) + 광고 위치 + 확인 안 된 사실.
upload_ko.md의 {{목차}} 자리는 logs/midroll_<ep>.txt의 실제 시각으로 채운다.
릴리스는 읽기만 한다 (수정하지 않음). Actions가 자동 실행하므로 Claude가 확인하지 못해도 사용자는 이 페이지를 보면 된다.
"""
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
REPO = os.environ.get("GITHUB_REPOSITORY", "korea1278/map-of-war")


def read(p):
    p = os.path.join(ROOT, p)
    return open(p, encoding="utf-8").read().strip() if os.path.exists(p) else ""


def thumbs(ep):
    """유튜브 한도(2MB)에 맞는 파일만: JPG가 있으면 JPG, 없으면 PNG"""
    out = []
    for png in sorted(glob.glob(os.path.join(ROOT, f"thumbnails/{ep}_ko_A*.png"))):
        jpg = png[:-4] + ".jpg"
        out.append(jpg if os.path.exists(jpg) else png)
    return out


def notes(ep, tag):
    mid = read(f"logs/midroll_{ep}.txt")
    m = re.search(r"\[목차[^\]]*\]\n(.*?)(?:\n\n|\Z)", mid, re.S)
    chapters = m.group(1).strip() if m else ""
    ads = mid.split("[미드롤", 1)[1].split("\n", 1)[1].strip() if "[미드롤" in mid else ""
    run = re.search(r"러닝타임 ([\d:]+)", mid)
    up = read(f"episodes/{ep}/upload_ko.md").replace("{{목차}}", chapters)
    dl = f"https://github.com/{REPO}/releases/download/{tag}/{ep}"
    day = f"{tag[-13:-9]}-{tag[-9:-7]}-{tag[-7:-5]}"
    o = [f"# {ep} 완성됐습니다 ({day})", f"## 받기\n- [영상 받기 (MP4)]({dl}.mp4)\n- [자막 받기 (SRT)]({dl}.srt)\n- [릴리스 페이지](https://github.com/{REPO}/releases/tag/{tag})"]
    if run:
        o.append(f"영상 길이 {run.group(1)}")
    th = thumbs(ep)
    if th:
        o.append("## 썸네일\n그림을 오른쪽 클릭해 저장하시면 됩니다.")
        o += [f"![썸네일 {i + 1}](https://raw.githubusercontent.com/{REPO}/main/thumbnails/{os.path.basename(p)})" for i, p in enumerate(th)]
    else:
        o.append("썸네일은 만드는 중입니다. 다 되면 이 페이지에 자동으로 붙습니다.")
    o.append(up if up else "## 목차\n" + (chapters or "(목차 없음)") + "\n\n제목·설명글은 아직 없습니다.")
    if ads and "미드롤" not in up:
        o.append("## 중간 광고 위치\n" + ads)
    facts = read(f"episodes/{ep}/unverified_facts.md")
    if facts:
        o.append("## 확인 안 된 사실\n" + re.sub(r"^# .*\n+", "", facts))
    return "\n\n".join(o) + "\n"


def gh(*a):
    return subprocess.run(["gh", *a], check=True, capture_output=True, text=True).stdout


def main():
    ep = sys.argv[1]
    tags = gh("api", f"repos/{REPO}/releases?per_page=50", "-q", ".[].tag_name").split()
    # 편 이름 뒤가 정확히 날짜-시각인 것만 · 이름이 시각순이라 max가 최신
    mine = [t for t in tags if re.fullmatch(re.escape(ep) + r"-\d{8}-\d{4}", t)]
    if not mine:
        print("이 편의 릴리스가 아직 없음 — 건너뜀")
        return
    tag = max(mine)
    text = notes(ep, tag)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    out = [f"results/{ep}.md"]
    if tag[-13:] == max(t[-13:] for t in tags if re.search(r"-\d{8}-\d{4}$", t)):
        out.append("RESULT.md")  # 예전 편 썸네일만 다시 만들 때는 최신 편 페이지를 덮어쓰지 않음
    for p in out:
        open(os.path.join(ROOT, p), "w", encoding="utf-8").write(text)
    print(" ".join(out), tag)


main()
