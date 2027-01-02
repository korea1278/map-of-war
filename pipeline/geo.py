"""지도 데이터 생성: SRTM 기반 음영기복(hillshade) 래스터 + OSM 하천·호수.

python pipeline/geo.py
결과: public/geo/rasters.json, public/geo/*.webp, public/geo/water.json
한 번 만들면 저장소에 커밋되어 재사용됩니다(한반도 중부 기준).
"""
import io
import math
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

from common import ROOT, retry, session, write_json

sys.setrecursionlimit(1000000)
OUT = ROOT / "public" / "geo"
TILE = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"

# (이름, [서, 남, 동, 북], 줌, 과장계수, 가장자리 페더)
RASTERS = [
    # map-of-war EP03: 가장 넓은 근동 전역은 맨 아래에 깔리도록 목록 맨 앞 (더 촘촘한 aegean_sea 등이 위에 그려짐)
    ("neareast_sea", [17.0, 22.0, 64.0, 45.0], 6, 2.6, 0, {"sea": True, "seeds": [[33.5, 34.0], [20.0, 35.0], [25.0, 38.5], [28.0, 33.5], [34.0, 43.0], [51.0, 41.0], [51.0, 27.0], [37.5, 23.0]]}),
    # map-of-war EP04 칸나이 (2026-11-24): 에스파냐~이탈리아~카르타고 서지중해 전역 z6 (지중해·대서양 씨앗) — neareast_sea처럼 넓은 판이라 목록 앞쪽(아래층)
    ("westmed_sea", [-10.5, 29.5, 20.0, 48.0], 6, 2.6, 0, {"sea": True, "seeds": [[5.0, 38.5], [-10.0, 38.0], [-3.0, 36.2], [12.0, 39.5], [16.5, 42.8], [15.0, 35.0], [3.0, 41.5], [-6.0, 45.5]]}),
    # map-of-war EP18 베오그라드 (2026-12-17): 빈·부다·발칸·에디르네·콘스탄티노플 넓은 판 (아드리아해·에게해·흑해·마르마라해 씨앗)
    # map-of-war EP22 나르바 (2026-12-24): 발트해~모스크바·우크라이나 북부 넓은 판 (발트해·핀란드만·리가만·카테가트·보트니아만·북해 씨앗)
    ("baltic_sea", [8.6, 48.6, 41.0, 62.0], 7, 2.2, 32, {"sea": True, "seeds": [[19.5, 57.3], [26.0, 59.8], [23.4, 57.8], [11.6, 57.0], [19.0, 61.4], [14.5, 55.0], [11.0, 54.4], [8.7, 57.4], [12.72, 55.95]]}),
    ("danube_sea", [11.5, 38.5, 32.0, 49.5], 7, 2.2, 32, {"sea": True, "seeds": [[15.5, 43.0], [18.0, 42.0], [25.0, 38.8], [24.5, 40.5], [30.5, 43.0], [28.2, 40.75], [31.0, 42.0]]}),
    ("korea", [122.5, 32.0, 132.5, 44.0], 8, 3.2, 0),
    ("central", [125.9, 36.9, 129.2, 39.0], 11, 1.7, 48),
    ("detail", [127.2, 37.38, 128.2, 38.32], 12, 1.35, 64),
    # EP02 낙동강·대구 권역
    ("south", [127.6, 34.9, 129.7, 36.8], 11, 1.7, 48),
    ("south_detail", [128.2, 35.82, 128.9, 36.3], 12, 1.35, 64),
    ("dabu_zoom", [128.42, 35.97, 128.72, 36.16], 13, 1.15, 64),
    # EP03 철원·백마고지 권역
    ("cheorwon", [126.95, 38.08, 127.62, 38.5], 12, 1.35, 64),
    ("baengma_zoom", [127.11, 38.235, 127.3, 38.36], 13, 1.15, 64),
    # EP04 양평 지평리 권역
    ("jipyeong", [127.38, 37.24, 127.92, 37.6], 12, 1.35, 64),
    ("jipyeong_zoom", [127.57, 37.43, 127.7, 37.52], 13, 1.15, 64),
    # EP05 춘천 분지
    ("chuncheon_zoom", [127.62, 37.83, 127.84, 37.98], 13, 1.15, 64),
    # EP06 장진호·개마고원 (북한)
    ("chosin", [126.85, 39.7, 127.85, 40.65], 11, 1.5, 48),
    ("chosin_zoom", [127.03, 40.15, 127.45, 40.53], 12, 1.25, 64),
    # EP07 연천 임진강·베티고지
    ("imjin", [126.7, 37.95, 127.25, 38.3], 12, 1.35, 64),
    ("betty_zoom", [126.89, 38.09, 127.03, 38.2], 13, 1.15, 64),
    # EP08 영천·금호강·보현산 권역
    ("yeongcheon", [128.62, 35.78, 129.3, 36.42], 12, 1.35, 64),
    ("yeongcheon_zoom", [128.8, 35.88, 129.12, 36.2], 13, 1.15, 64),
    # EP09 양구 북방·피의 능선(983-940-773고지)·펀치볼 권역
    ("yanggu", [127.7, 37.95, 128.45, 38.5], 12, 1.35, 64),
    ("bloody_zoom", [127.93, 38.17, 128.16, 38.33], 13, 1.15, 64),
    # EP10 화천 북방·금성 돌출부·금성천·백암산–적근산 권역
    ("kumsong", [127.2, 38.08, 127.95, 38.62], 12, 1.35, 64),
    ("kumsong_zoom", [127.38, 38.22, 127.86, 38.5], 13, 1.15, 64),
    # EP11 경기만·인천·경인 축선·서울 (해안 근접은 z14)
    # *_sea: 해안선을 Natural Earth(1:10m, 월미도·섬 누락) 대신 DEM 높이로 칠함 — 바다(진회색)·갯벌(갈회색)
    ("incheon_sea", [126.0, 37.05, 127.15, 37.75], 12, 1.35, 64, {"sea": True}),
    ("incheon_zoom_sea", [126.54, 37.42, 126.69, 37.51], 14, 1.15, 64, {"sea": True}),
    ("seoul_zoom", [126.8, 37.49, 127.06, 37.61], 14, 1.15, 64),
    # EP12 단장의 능선(894-931-851고지)·문등리·사태리 계곡 근접
    ("heartbreak_zoom", [127.92, 38.22, 128.12, 38.37], 13, 1.15, 64),
    # EP13 파로호(화천 저수지)·화천댐·매봉·용화산–병풍산 협곡 근접 (북한강 상류 수계)
    ("paroho_zoom", [127.62, 37.96, 128.02, 38.24], 13, 1.15, 64),
    # EP15 흥남 철수 — 함흥·흥남·연포 해안(DEM 바다) + 흥남항 부두 근접(z14)
    # (첫 버전 hungnam_sea는 바다가 갈색 갯벌·얼룩으로 칠해져 폐기 → 바다 씨앗 flood fill 버전으로 교체)
    ("hungnam2_sea", [127.1, 39.5, 128.2, 40.2], 12, 1.35, 64, {"sea": True, "seeds": [[128.1, 39.55], [127.9, 39.65], [127.7, 39.75]]}),
    ("hungnam2_zoom_sea", [127.52, 39.75, 127.74, 39.9], 14, 1.15, 64, {"sea": True, "seeds": [[127.7, 39.77], [127.6, 39.76], [127.68, 39.8]]}),
    # EP16 낙동강 방어선 총력전 — 창녕·영산 낙동강 돌출부, 마산 서북산·진동리, 왜관철교 근접
    ("naktong_bulge", [128.32, 35.36, 128.62, 35.58], 13, 1.15, 64),
    ("masan_zoom", [128.2, 35.03, 128.62, 35.33], 13, 1.15, 64),
    ("waegwan_zoom", [128.3, 35.92, 128.5, 36.08], 13, 1.15, 64),
    # EP16 도솔산 (1951): 대암산~도솔산 칼날 능선 근접 (z14) — 넓은 범위는 yanggu · bloody_zoom 재사용
    ("dosol_zoom", [128.03, 38.15, 128.24, 38.3], 14, 1.15, 64),
    # EP18 군우리 전투·청천강 철수전 (1950): 청천강 유역(평안남북도) 넓은 범위 z11, 군우리–순천 권역 z12, 인디언 태형 협곡 근접 z14
    ("chongchon", [125.2, 39.2, 126.85, 40.4], 11, 1.5, 48),
    ("kunuri", [125.55, 39.35, 126.25, 39.9], 12, 1.35, 64),
    ("gauntlet_zoom", [125.83, 39.5, 126.0, 39.72], 14, 1.15, 64),
    # EP19 저격능선·삼각고지 (1952): 김화 북방 오성산 남쪽 두 고지 근접 (z15) — 넓은 범위는 kumsong · kumsong_zoom · cheorwon 재사용
    ("sniper_zoom", [127.44, 38.3, 127.51, 38.35], 15, 1.1, 64),
    # EP20 임진강(설마리) 전투 (1951): 적성–감악산–설마리 권역 z12, 글로스터 여울·성채 고지·235고지·설마리 계곡 근접 z14
    ("imjin_w", [126.75, 37.84, 127.1, 38.1], 12, 1.35, 64),
    ("gloster_zoom", [126.89, 37.89, 127.0, 38.0], 14, 1.15, 64),
    # EP21 가평 전투 (1951): 677고지·가평천·504고지 근접 (z14, 뷰 span 0.1 이상) — 넓은 범위는 detail · central 재사용
    ("gapyeong_zoom", [127.44, 37.82, 127.61, 37.94], 14, 1.15, 64),
    # EP22 포크찹 고지 전투 (1953): 255고지·올드 발디·티본 고지·강뉴 대대 전초 근접 (z14, 뷰 span 0.1 이상) — 넓은 범위는 imjin · cheorwon · central 재사용
    ("porkchop_zoom", [126.9, 38.19, 127.08, 38.3], 14, 1.15, 64),
    ("jangsa_sea", [129.15, 36.05, 129.62, 36.47], 12, 1.35, 64, {"sea": True, "seeds": [[129.58, 36.1], [129.58, 36.3], [129.58, 36.45]]}),
    ("jangsa_zoom_sea", [129.29, 36.225, 129.47, 36.335], 14, 1.15, 64, {"sea": True, "seeds": [[129.46, 36.24], [129.46, 36.28], [129.46, 36.33]]}),
    # EP24 현리 전투 (1951): 인제·현리 분지~하진부리 권역 z12, 현리·오마치고개·방태산 근접 z14 (뷰 span 0.1 이상)
    ("hyeonri", [127.85, 37.5, 128.75, 38.25], 12, 1.35, 64),
    ("hyeonri_zoom", [128.18, 37.84, 128.42, 38.01], 14, 1.15, 64),
    # EP25 수도고지·지형능선 전투 (1952): 수도고지(CT 905493)·지형능선(CT 878498)·금성천–북한강 합류부 근접 z14 (뷰 span 0.1 이상) — 넓은 범위는 kumsong · kumsong_zoom 재사용
    ("capital_zoom", [127.64, 38.33, 127.83, 38.44], 14, 1.15, 64),
    # EP08(영문 Map of War) 장진호 20분판 — 유담리~하갈우리~덕동 고개 근접, 황초령(수문교) 근접
    ("yudam_zoom", [127.06, 40.36, 127.32, 40.52], 13, 1.15, 64),
    ("funchilin_zoom", [127.28, 40.18, 127.42, 40.3], 14, 1.15, 64),
    # EP26 승호리 철교 — 평양 동쪽 대동강·남강 합류 일대 (z12), 철교 근접 계곡 (z14 · 뷰 span 0.1 이상)
    ("seungho", [125.55, 38.82, 126.3, 39.22], 12, 1.35, 64),
    ("seungho_zoom", [125.86, 38.95, 126.05, 39.07], 14, 1.15, 64),
    # EP27 통영상륙작전 (1950): 고성·통영반도·거제·진해만 권역 z12 (바다 씨앗), 장평리·원문고개·망일봉·통영항 근접 z14 (뷰 span 0.1 이상) — 좌표 개략
    ("tongyeong_sea", [128.15, 34.7, 128.85, 35.3], 12, 1.35, 64, {"sea": True, "seeds": [[128.8, 34.75], [128.3, 34.75], [128.58, 35.08], [128.2, 34.72], [128.82, 35.0]]}),
    ("tongyeong_zoom_sea", [128.36, 34.8, 128.52, 34.93], 14, 1.15, 64, {"sea": True, "seeds": [[128.5, 34.81], [128.48, 34.86], [128.45, 34.83], [128.47, 34.92], [128.3632, 34.8558], [128.354, 34.8049], [128.536, 34.929], [128.3455, 34.9138], [128.352, 34.8709], [128.5315, 34.826]]}),
    # EP28 포항 안강·기계 전투 & 형산강 (1950): 영덕–포항–경주 동해안 권역 z12 (바다 씨앗), 포항 시가지·형산강 하구·영일 비행장 근접 z14, 기계–안강–곤제봉 회랑 근접 z14 — 좌표 개략
    ("pohang_sea", [128.95, 35.75, 129.62, 36.48], 12, 1.35, 64, {"sea": True, "seeds": [[129.6, 36.0], [129.6, 36.3], [129.47, 36.06], [129.6, 35.8], [129.58, 36.45]]}),
    ("pohang_zoom_sea", [129.3, 35.96, 129.46, 36.08], 14, 1.15, 64, {"sea": True, "seeds": [[129.45, 36.06], [129.44, 36.045], [129.455, 36.075]]}),
    ("angang_zoom", [129.12, 35.92, 129.32, 36.1], 14, 1.15, 64),
    # ===== map-of-war (영문) — 한반도 밖 전장 =====
    # EP01 마라톤 (기원전 490): 에게해 전역 z8 · 아티카–에우보이아 z11 · 마라톤 평원·스히니아스 해안 근접 z14 (바다 씨앗, 좌표 개략)
    ("aegean_sea", [19.5, 34.6, 30.5, 41.6], 8, 2.6, 0, {"sea": True, "seeds": [[25.0, 38.6], [24.6, 35.8], [20.3, 37.6], [27.8, 40.7], [23.9, 37.6]]}),
    ("attica_sea", [22.9, 37.55, 24.6, 38.6], 11, 1.6, 48, {"sea": True, "seeds": [[23.45, 37.8], [24.3, 37.75], [24.12, 38.25], [23.75, 38.45], [24.45, 38.05]]}),
    ("marathon_zoom_sea", [23.89, 38.05, 24.11, 38.19], 14, 1.15, 64, {"sea": True, "seeds": [[24.06, 38.1], [24.09, 38.08], [24.1, 38.12], [24.03, 38.07]]}),
    # map-of-war EP02 살라미스 해협 (2026-11-19) — 해협·프시탈레이아·엘레우시스만 포함, 씨앗은 해협 밖 바다·만 한가운데
    ("salamis_zoom_sea", [23.38, 37.87, 23.7, 38.04], 13, 1.15, 64, {"sea": True, "seeds": [[23.66, 37.885], [23.6, 37.92], [23.5, 38.012], [23.69, 37.9]]}),
    # map-of-war EP03 가우가멜라 (2026-11-23) — 그리스~이란 전역 z6(지중해·흑해·카스피해·페르시아만 씨앗), 메소포타미아 z8, 니네베~아르벨라 z11, 전장(텔 고멜 남쪽 평원 · 모식) z14
    ("mesopotamia", [36.0, 31.0, 48.5, 38.8], 8, 1.8, 48),
    ("nineveh", [42.7, 35.9, 44.5, 36.85], 11, 1.5, 48),
    ("gaugamela_zoom", [43.36, 36.43, 43.58, 36.61], 14, 1.15, 64),
    # map-of-war EP04 칸나이 (2026-11-24) — 이탈리아 반도 z8(티레니아해·아드리아해·이오니아해 씨앗), 아풀리아 z11(아드리아해·만프레도니아만), 전장(오판토강 옆 들판 · 모식) z14
    ("italy_sea", [6.0, 36.5, 19.0, 47.0], 8, 1.8, 48, {"sea": True, "seeds": [[16.5, 43.0], [12.0, 39.5], [9.5, 43.5], [18.0, 40.0], [15.0, 37.0], [8.0, 38.0]]}),
    ("apulia_sea", [14.6, 40.5, 17.3, 42.0], 11, 1.5, 48, {"sea": True, "seeds": [[16.6, 41.6], [16.05, 41.68], [17.2, 41.25], [15.6, 42.0]]}),
    ("cannae_zoom", [16.05, 41.235, 16.215, 41.33], 14, 1.15, 64),
    # map-of-war EP05 알레시아 (2026-11-26) — 갈리아 전역 z7(대서양·영불해협·북해·지중해 씨앗), 오수아 고원 z11, 몽 오수아·두 겹 포위선 근접 z14 (좌표 개략)
    ("gaul_sea", [-5.5, 41.5, 10.5, 52.0], 7, 2.2, 32, {"sea": True, "seeds": [[-4.5, 46.0], [-3.0, 44.6], [-1.0, 50.2], [2.6, 51.6], [5.0, 42.6], [7.6, 43.1], [9.6, 42.0]]}),
    ("auxois", [4.1, 47.3, 4.9, 47.78], 11, 1.5, 48),
    ("alesia_zoom", [4.395, 47.485, 4.605, 47.605], 14, 1.15, 64),
    # map-of-war EP06 카레 (2026-11-30) — 메소포타미아 전역은 EP03 mesopotamia(z8) 재사용, 카레(하란)~발리크강 z11, 카레 남쪽 평원 전장(모식) z14
    ("osroene", [38.4, 36.25, 39.75, 37.25], 11, 1.5, 48),
    ("carrhae_zoom", [39.03, 36.575, 39.18, 36.665], 14, 1.15, 64),
    # map-of-war EP07 적벽 (2026-11-30) — 중국 전역 z6(황해·동중국해·남중국해·발해 씨앗), 형주~강동 장강 중류 z8, 적벽~오림~화용 z11, 적벽 ↔ 오림 장강 근접(모식) z13
    ("china_sea", [98.0, 18.0, 126.0, 42.0], 6, 2.6, 0, {"sea": True, "seeds": [[123.0, 30.0], [122.5, 35.5], [120.5, 38.8], [115.0, 20.0], [124.0, 25.0]]}),
    ("jingzhou", [110.5, 28.3, 117.5, 33.0], 8, 1.8, 48),
    ("chibi", [112.7, 29.5, 114.5, 30.5], 11, 1.5, 48),
    ("chibi_zoom", [113.5, 29.83, 113.7, 29.95], 13, 1.15, 64),
    # map-of-war EP08 비수 (2026-12-01) — 중국 전역은 EP07 china_sea 재사용, 회수 유역 z8, 수양~팔공산~낙간 z11, 비수 양안 근접(모식) z13
    ("huaihe", [111.0, 29.8, 120.5, 36.0], 8, 1.8, 48),
    ("shouyang", [116.45, 32.38, 117.35, 32.88], 11, 1.5, 48),
    ("feishui_zoom", [116.74, 32.525, 116.93, 32.665], 13, 1.15, 64),
    ("liaodong_sea", [119.0, 36.5, 127.8, 43.0], 7, 2.2, 32, {"sea": True, "seeds": [[120.5, 39.0], [123.5, 37.5], [124.2, 39.3], [122.5, 36.6]]}),  # EP09 살수 — 요하·요동·압록강·서해
    ("salsu_zoom", [125.53, 39.55, 125.8, 39.7], 13, 1.15, 64),  # EP09 살수(청천강) 안주 부근 나루 (모식 근접 지도)
    ("levant_sea", [29.5, 29.0, 38.5, 38.5], 7, 2.2, 32, {"sea": True, "seeds": [[33.5, 33.5], [32.0, 32.5], [34.0, 35.8], [30.5, 34.0]]}),  # EP10 야르무크 — 시리아·팔레스타인·지중해 동쪽 (동쪽은 mesopotamia z8)
    ("hauran", [35.2, 32.4, 36.7, 33.3], 11, 1.5, 48),  # EP10 하우란 고원 · 루카드 협곡 · 야르무크강 · 갈릴리 호수
    ("yarmouk_zoom", [35.7, 32.66, 36.16, 32.95], 13, 1.15, 64),  # EP10 야르무크 전장 (모식 근접 지도)
    ("anatolia_sea", [25.0, 35.0, 46.5, 43.0], 7, 2.2, 32, {"sea": True, "seeds": [[34.0, 42.6], [31.0, 42.3], [38.5, 41.8], [33.0, 35.5], [29.0, 35.6], [25.5, 38.5], [28.2, 40.75]]}),  # EP11 만지케르트 — 아나톨리아·흑해·에게해 (넓은 판)
    ("vanlake", [41.4, 38.2, 44.0, 39.8], 10, 1.5, 48),  # EP11 반 호수 북쪽 · 만지케르트 · 흘라트 (호수는 make_board zone으로 칠함)
    ("malazgirt_zoom", [42.38, 38.97, 42.72, 39.18], 13, 1.15, 64),  # EP11 만지케르트 남쪽 평원 (모식 근접 지도)
    ("britain_sea", [-8.5, 50.0, 2.5, 59.5], 7, 2.2, 32, {"sea": True, "seeds": [[1.5, 56.5], [-5.0, 54.0], [-8.2, 56.0], [-1.5, 50.3], [-1.0, 59.3], [2.0, 52.5]]}),  # EP12 스털링 — 브리튼섬·북해·아일랜드해 (넓은 판)
    ("forth_sea", [-4.6, 55.8, -2.4, 56.6], 10, 1.5, 48, {"sea": True, "seeds": [[-2.6, 56.1], [-3.1, 56.03], [-2.75, 56.42]]}),  # EP12 포스만·스털링·폴커크·테이강 어귀
    ("stirling_zoom", [-4.0, 56.108, -3.87, 56.152], 14, 1.15, 64),  # EP12 스털링 다리·애비 크레이그 (강줄기는 make_board 선으로 · 모식)
    # map-of-war EP13 쿠르트레 (2026-12-09) — 서유럽 넓은 판은 EP05 gaul_sea·EP12 britain_sea 재사용. 플랑드르는 해안 간척지가 해수면 아래라 바다 씨앗을 쓰면 땅이 바다로 칠해짐 → sea 없이(바다는 world-atlas 육지 마스크)
    ("lys", [2.3, 50.35, 4.3, 51.55], 10, 1.6, 48),  # EP13 플랑드르 — 브뤼헤·헨트·이프르·쿠르트레·릴
    ("courtrai_zoom", [3.23, 50.8, 3.32, 50.855], 14, 1.15, 64),  # EP13 쿠르트레·흐로닝어 들판·레이에강 (아주 평평 · 개울은 make_board 모식)
    # map-of-war EP14 배넉번 (2026-12-10) — 브리튼·스코틀랜드 넓은 판은 EP12 britain_sea·forth_sea 재사용
    ("bannock_zoom", [-4.0, 56.07, -3.86, 56.135], 14, 1.15, 64),  # EP14 뉴 파크·배넉번·카스 늪지·스털링 성 (개울은 make_board 모식)
    # map-of-war EP15 모르가르텐 (2026-12-13) — 알프스·중부 유럽 넓은 판 z7(리구리아해·아드리아해·북해 씨앗), 내슈비츠 z10, 에게리 호수·자텔 근접 z14
    # 호수는 해발 724m라 바다 판정에 안 걸림 → make_board zone으로 칠함(EP11 반 호수 방식)
    ("alps_sea", [3.0, 43.5, 18.5, 52.0], 7, 2.2, 32, {"sea": True, "seeds": [[8.8, 44.1], [13.2, 44.5], [3.5, 51.8]]}),  # EP15 알프스 · 중부 유럽
    ("innerschweiz", [7.4, 46.45, 9.5, 47.6], 10, 1.5, 48),  # EP15 추크·슈비츠·우리·운터발덴·루체른·아인지델른·브뤼니크
    ("morgarten_zoom", [8.53, 47.06, 8.71, 47.16], 14, 1.15, 64),  # EP15 에게리 호수·모르가르텐·셔르넨·자텔 (호수 윤곽·옛길은 make_board 모식)
    # map-of-war EP16 크레시 (2026-12-14) — 영불해협·노르망디 넓은 판은 EP05 gaul_sea·EP12 britain_sea 재사용
    # 솜강 하구 일대는 해수면에 가까운 습지라 바다 씨앗을 쓰면 땅이 바다로 칠해질 수 있음 → sea 없이(EP13 플랑드르 교훈)
    # map-of-war EP17 아쟁쿠르 (2026-12-15) — 넓은 판은 gaul_sea·britain_sea 재사용. 솜강 상류(페론·부아옌)~아쟁쿠르는 somme 판 동쪽 밖이라 추가, 센강 어귀·전장 근접도 추가 (sea 없이 — 바다는 world-atlas 육지 마스크)
    ("estuary", [-0.25, 49.25, 1.0, 49.85], 10, 1.5, 48),  # EP17 센강 어귀·아르플뢰르
    ("artois", [2.0, 49.55, 3.6, 50.65], 10, 1.5, 48),  # EP17 솜강 상류·페론·부아옌·아쟁쿠르
    ("somme", [1.3, 49.75, 2.6, 50.45], 10, 1.5, 48),  # EP16 아브빌·블랑슈타크·아미앵·크레시
    ("crecy_zoom", [1.84, 50.225, 1.95, 50.285], 14, 1.15, 64),  # EP16 크레시~와디쿠르 언덕·메강 골짜기 (양군·구덩이는 make_board 모식)
    ("agincourt_zoom", [2.07, 50.425, 2.21, 50.495], 14, 1.15, 64),  # EP17 아쟁쿠르·트람쿠르·메종셀 (두 숲·양군은 make_board 모식)
    ("belgrade_area", [19.5, 44.3, 21.7, 45.5], 10, 2.4, 48),  # EP18 다뉴브·사바·티서 합류 일대·스메데레보 (sea 없이)
    ("belgrade_zoom", [20.30, 44.74, 20.60, 44.90], 14, 1.6, 64),  # EP18 베오그라드 요새 언덕·제문·대전쟁섬 (강은 OSM 물 데이터)
    ("japan_sea", [131.5, 32.0, 142.0, 38.8], 7, 2.2, 32, {"sea": True, "seeds": [[137.5, 33.0], [135.5, 37.6], [133.0, 34.15], [139.8, 34.0], [131.8, 36.5], [141.5, 36.0]]}),  # EP19 일본 혼슈 중부 (오와리·교토·슨푸·가이·오다와라)
    ("tokai_sea", [135.6, 34.2, 139.6, 36.0], 8, 2.2, 40, {"sea": True, "seeds": [[137.5, 34.3], [136.75, 34.85], [137.15, 34.72], [138.55, 34.85], [139.3, 34.6]]}),  # EP19 도카이도 (슨푸~오와리)
    ("owari_land", [136.55, 34.85, 137.35, 35.40], 10, 2.4, 48),  # EP19 오와리 (sea 없이 — 노비 평야 해발 0m 이하 간척지가 바다처럼 검게 칠해져서 · 바다는 world 육지 마스크) (기요스·아쓰타·나루미·구쓰카케)
    ("okehazama_z13", [136.90, 35.00, 137.06, 35.11], 13, 1.5, 64),  # z14·exag 3.0은 시가지 잡음이 오돌토돌하게 보여 교체  # EP19 나루미·오다카·오케하자마 낮은 언덕 (요새·본진은 make_board 개략)
    ("namhae_sea", [125.7, 33.95, 129.3, 35.6], 9, 2.0, 32, {"sea": True, "seeds": [[127.5, 34.0], [125.8, 34.6], [128.9, 34.55], [126.6, 33.98], [129.25, 35.0], [125.8, 35.5]]}),  # EP20 명량 — 남해안 전역 (거제 칠천량~회령포~진도)
    ("jindo_sea", [125.95, 34.2, 127.0, 34.9], 11, 1.6, 48, {"sea": True, "seeds": [[126.2, 34.22], [125.97, 34.5], [126.9, 34.22], [125.98, 34.85]]}),  # EP20 진도·해남·어란포·벽파진·우수영·회령포
    ("uldol_zoom_sea", [126.255, 34.535, 126.365, 34.605], 14, 1.15, 64, {"sea": True, "seeds": [[126.3085, 34.5705], [126.262, 34.598], [126.36, 34.54], [126.30, 34.578], [126.32, 34.562]]}),  # EP20 울돌목(명량수도) 근접
    # map-of-war EP21 빈 전투 (2026-12-21) — 넓은 판은 EP18 danube_sea 재사용. 빈 숲·툴른·도나우 z10, 칼렌베르크~빈 성벽 근접 z13 (sea 없이 · 강은 water.json)
    ("wienerwald", [15.75, 47.95, 16.75, 48.45], 10, 1.6, 48),  # EP21 툴른·클로스터노이부르크·빈 숲·빈·비잠베르크
    ("kahlenberg_zoom", [16.19, 48.16, 16.48, 48.30], 13, 1.5, 64),  # EP21 칼렌베르크·레오폴츠베르크·누스도르프·튀르켄샨체·빈 성벽 (양군·성벽은 make_board 모식)
    ("estonia_sea", [23.6, 58.0, 29.4, 60.1], 9, 2.4, 40, {"sea": True, "seeds": [[26.0, 59.85], [23.9, 58.1], [28.0, 59.65], [24.7, 59.6]]}),  # EP22 페르나우~베젠베르크~퓌하요기~나르바 행군로
    ("narva_zoom", [27.93, 59.30, 28.42, 59.46], 13, 2.2, 64),  # EP22 나르바·이반고로드·나르바강 근접 (참호선·양군은 make_board 모식)
    # map-of-war EP23 로이텐 (2026-12-24) — 넓은 판은 EP22 baltic_sea 재사용(베를린~빈까지 들어감)
    ("silesia", [15.3, 50.4, 17.7, 51.7], 10, 1.8, 48),  # EP23 파르히비츠·노이마르크트·브레슬라우·슈바이트니츠
    ("leuthen_zoom", [16.52, 51.04, 17.02, 51.24], 12, 5.0, 64),  # EP23 로이텐 들판 (높낮이 20~30m의 낮은 언덕이라 음영 강조 · 양군은 make_board 모식)
    # map-of-war EP24 트렌턴 (2026-12-27) — 북아메리카 동해안 넓은 판 z7(대서양·롱아일랜드 해협·체서피크만·델라웨어만 씨앗), 뉴욕~필라델피아 z9, 매콩키 나루~트렌턴~브리스틀 z11, 트렌턴 시내·매콩키 나루 근접 z14
    ("useast_sea", [-80.0, 36.5, -68.5, 44.5], 7, 2.2, 32, {"sea": True, "seeds": [[-71.0, 39.0], [-72.9, 41.1], [-76.2, 38.0], [-75.15, 39.05], [-70.5, 42.5]]}),
    ("jersey_sea", [-76.2, 39.4, -73.2, 41.4], 9, 1.8, 40, {"sea": True, "seeds": [[-73.6, 40.2], [-74.05, 40.55], [-73.4, 41.0]]}),
    ("delaware_mid", [-75.12, 40.02, -74.52, 40.44], 11, 2.0, 48),
    ("trenton_zoom", [-74.805, 40.19, -74.725, 40.25], 14, 1.8, 64),
    ("mckonkey_zoom", [-74.915, 40.27, -74.825, 40.32], 14, 1.6, 64),
    # map-of-war EP25 아우스터리츠 (2026-12-30) — 넓은 판은 EP15 alps_sea·EP18 danube_sea 재사용. 빈~브륀~올뮈츠 z10, 프라첸 고지·골트바흐 개울·옛 자찬 연못 자리 근접 z13 (양군·개울·연못은 make_board 모식)
    ("moravia", [15.6, 47.95, 18.2, 49.85], 10, 1.8, 48),
    ("austerlitz_zoom", [16.62, 49.04, 16.95, 49.23], 13, 3.0, 64),
    # map-of-war EP26 챈슬러즈빌 (2027-01-02) — 넓은 판은 EP24 useast_sea 재사용. 워싱턴~리치먼드 z9, 래피댄·래퍼해넉강~프레더릭스버그 z11, 챈슬러즈빌~프레더릭스버그 근접 z13
    ("virginia_sea", [-78.9, 37.2, -75.9, 39.3], 9, 1.8, 40, {"sea": True, "seeds": [[-76.25, 38.0], [-76.15, 37.6]]}),
    ("spotsy", [-77.98, 38.02, -77.22, 38.58], 11, 2.2, 48),
    ("chancel_zoom", [-77.82, 38.20, -77.40, 38.43], 13, 3.0, 64),
]


def lon2x(lon, z):
    return (lon + 180) / 360 * 2 ** z


def lat2y(lat, z):
    r = math.radians(lat)
    return (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2 ** z


def x2lon(x, z):
    return x / 2 ** z * 360 - 180


def y2lat(y, z):
    n = math.pi - 2 * math.pi * y / 2 ** z
    return math.degrees(math.atan(math.sinh(n)))


def fetch_tile(s, z, x, y):
    def call():
        r = s.get(TILE.format(z=z, x=x, y=y), timeout=60)
        r.raise_for_status()
        a = np.asarray(Image.open(io.BytesIO(r.content)).convert("RGB"), dtype=np.float64)
        return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return retry(call, label=f"tile {z}/{x}/{y}")


def hillshade(elev, z, lat0, lat1, exag):
    h, w = elev.shape
    lats = np.linspace(lat1, lat0, h)[:, None]
    res = 156543.03392 * np.cos(np.radians(lats)) / 2 ** z
    e = np.where(elev < -50, 0, elev)
    dy, dx = np.gradient(e)
    dx = dx / res * exag
    dy = dy / res * exag
    slope = np.arctan(np.hypot(dx, dy))
    aspect = np.arctan2(dy, -dx)

    def shade(az_deg, alt_deg):
        az = math.radians(360 - az_deg + 90)
        zen = math.radians(90 - alt_deg)
        return np.clip(np.cos(zen) * np.cos(slope) + np.sin(zen) * np.sin(slope) * np.cos(az - aspect), 0, 1)

    hs = 0.6 * shade(315, 45) + 0.2 * shade(270, 45) + 0.2 * shade(0, 45)
    flat = math.cos(math.radians(45))
    v = np.clip(0.93 + 1.15 * (hs - flat), 0.30, 1.0)
    return v


def build_raster(s, name, bbox, z, exag, feather, opts=None):
    opts = opts or {}
    w, so, e, n = bbox
    x0, x1 = int(lon2x(w, z)), int(lon2x(e, z))
    y0, y1 = int(lat2y(n, z)), int(lat2y(so, z))
    tiles = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    print(f"RASTER {name}: z{z} {len(tiles)} tiles")
    with ThreadPoolExecutor(16) as ex:
        arrs = list(ex.map(lambda t: fetch_tile(s, z, *t), tiles))
    cols = x1 - x0 + 1
    rows = [np.hstack(arrs[r * cols:(r + 1) * cols]) for r in range(y1 - y0 + 1)]
    elev = np.vstack(rows)
    lon_w, lon_e = x2lon(x0, z), x2lon(x1 + 1, z)
    lat_n, lat_s = y2lat(y0, z), y2lat(y1 + 1, z)
    v = hillshade(elev, z, lat_s, lat_n, exag)
    rgb = np.stack([v * 247, v * 248, v * 250], -1).astype(np.uint8)
    if opts.get("sea") and opts.get("seeds"):
        # EP15 흥남: 북한 동해안 DEM은 바다가 0m 근처라 '갯벌'로 잘못 칠해지고 저지대 논밭이 얼룩처럼 찍힘
        # → 해수면(0.5m 미만) 픽셀 가운데 바다 씨앗 좌표와 이어진 덩어리만 바다로 칠함 (갯벌 색 없음)
        from PIL import ImageDraw
        low = Image.fromarray(np.where(elev < 0.5, 255, 0).astype(np.uint8), "L").copy()  # copy: numpy 공유 이미지는 floodfill이 안 먹음
        h_, w_ = elev.shape
        for lon, lat in opts["seeds"]:
            px = int((lon - lon_w) / (lon_e - lon_w) * w_)
            py = int((lat2y(lat, z) - y0) * 256)
            if 0 <= px < w_ and 0 <= py < h_ and low.getpixel((px, py)) == 255:
                ImageDraw.floodfill(low, (px, py), 128)
        sea = np.array(low) == 128
        rgb[sea] = (90, 95, 102)
    elif opts.get("sea"):  # EP11: 바다 = 해수면 아래(지도 바다색 #5a5f66), 갯벌 = 얕은 바다(간조 때 드러나는 곳 개략)
        sea = elev < -6
        flat = (elev >= -6) & (elev < 0.5)
        rgb[sea] = (90, 95, 102)
        rgb[flat] = (128, 120, 108)
    img = Image.fromarray(rgb, "RGB")
    if feather:
        h, w_ = v.shape
        yy = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]
        xx = np.minimum(np.arange(w_), np.arange(w_)[::-1])[None, :]
        a = np.clip(np.minimum(yy, xx) / feather, 0, 1)
        img.putalpha(Image.fromarray((a * 255).astype(np.uint8), "L"))
    img.save(OUT / f"{name}.webp", quality=88, method=4)
    return {"name": name, "file": f"geo/{name}.webp", "west": lon_w, "east": lon_e, "north": lat_n, "south": lat_s,
            "w": img.width, "h": img.height}


# ---------------- 하천 / 호수 (OpenStreetMap Overpass) ----------------
OVERPASS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
            "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
WBOX = (34.9, 126.3, 38.75, 129.6)  # 남한·중부 (큰 범위 — 한 번만 받음)
# 범위 밖 전장은 작은 상자로 따로 받아 이어 붙임 (큰 요청은 Overpass 타임아웃)
WEXTRA = {
    "chosin": (39.85, 126.95, 40.65, 127.65),   # EP06 장진호·하갈우리·고토리·황초령
    "chongchon": (39.2, 125.2, 40.4, 126.85),   # EP18 청천강·군우리·순천·덕천
    "belgrade": (44.60, 20.15, 45.00, 20.75),   # map-of-war EP18 베오그라드 — 다뉴브·사바 합류점 강 윤곽
    "pyongyang": (38.8, 125.5, 39.25, 126.35),   # EP26 평양·대동강·남강·승호리
    "vienna": (48.15, 16.22, 48.33, 16.48),   # map-of-war EP21 빈 — 도나우·도나우 운하·빈강 (오늘날 물길)
    "chancel": (38.18, -77.92, 38.46, -77.38),   # map-of-war EP26 챈슬러즈빌 — 래퍼해넉강·래피댄강 (오늘날 물길)
    "trenton": (40.18, -74.92, 40.33, -74.71),   # map-of-war EP24 트렌턴 — 델라웨어강·아순핑크 개울 (오늘날 물길)
}


def overpass(s, q):
    last = None
    for url in OVERPASS:
        try:
            r = s.post(url, data={"data": q}, timeout=300)
            r.raise_for_status()
            return r.json()
        except Exception as e:  # noqa
            last = e
            print(f"  ! overpass {url}: {e}")
    raise last


def simplify(pts, tol):
    """Douglas-Peucker (반복 버전)."""
    n = len(pts)
    if n < 3:
        return list(pts)
    P = np.array(pts, dtype=float)
    keep = np.zeros(n, bool)
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    while stack:
        i0, i1 = stack.pop()
        if i1 - i0 < 2:
            continue
        a, b = P[i0], P[i1]
        ab = b - a
        L = math.hypot(*ab)
        seg = P[i0 + 1:i1]
        if L == 0:
            d = np.hypot(*(seg - a).T)
        else:
            d = np.abs(ab[0] * (seg[:, 1] - a[1]) - ab[1] * (seg[:, 0] - a[0])) / L
        k = int(np.argmax(d))
        if d[k] > tol:
            m = i0 + 1 + k
            keep[m] = True
            stack += [(i0, m), (m, i1)]
    return [tuple(p) for p in P[keep].tolist()]


def ring_area_km2(r):
    if len(r) < 3:
        return 0
    lat = math.radians(sum(p[1] for p in r) / len(r))
    kx, ky = 111.32 * math.cos(lat), 110.57
    s = 0
    for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
        s += x1 * kx * y2 * ky - x2 * kx * y1 * ky
    return abs(s) / 2


def join_ways(ways):
    ways = [list(w) for w in ways if len(w) > 1]
    rings = []
    while ways:
        cur = ways.pop(0)
        changed = True
        while changed and cur[0] != cur[-1]:
            changed = False
            for i, w in enumerate(ways):
                if w[0] == cur[-1]:
                    cur += w[1:]
                elif w[-1] == cur[-1]:
                    cur += w[::-1][1:]
                elif w[-1] == cur[0]:
                    cur = w + cur[1:]
                elif w[0] == cur[0]:
                    cur = w[::-1] + cur[1:]
                else:
                    continue
                ways.pop(i)
                changed = True
                break
        rings.append(cur)
    return rings


def build_water(s, box=WBOX, base=None):
    """box 범위의 하천·호수를 받아 water.json 저장. base가 있으면 기존 데이터에 이어 붙임 (북쪽 띠만 추가)."""
    s_, w_, n_, e_ = box
    bb = f"({s_},{w_},{n_},{e_})"
    q = f"""[out:json][timeout:600][maxsize:1073741824];
(
 way["natural"="water"]{bb};
 relation["natural"="water"]{bb};
 way["waterway"="riverbank"]{bb};
);
out geom;"""
    print("WATER polygons…")
    data = overpass(s, q)
    lakes = []
    for el in data["elements"]:
        if el["type"] == "way" and "geometry" in el:
            pts = [(round(g["lon"], 5), round(g["lat"], 5)) for g in el["geometry"]]
            rings = [pts]
        elif el["type"] == "relation":
            outers = [[(round(g["lon"], 5), round(g["lat"], 5)) for g in m.get("geometry", [])]
                      for m in el.get("members", []) if m.get("role") == "outer"]
            rings = join_ways(outers)
        else:
            continue
        for r in rings:
            if ring_area_km2(r) < 0.4:
                continue
            lakes.append([list(p) for p in simplify([tuple(p) for p in r], 0.00025)])
    q2 = f"""[out:json][timeout:240];
way["waterway"="river"]{bb};
out geom;"""
    print("WATER rivers…")
    data2 = overpass(s, q2)
    by = {}
    for el in data2["elements"]:
        if "geometry" not in el:
            continue
        nm = el.get("tags", {}).get("name", "")
        pts = [(round(g["lon"], 5), round(g["lat"], 5)) for g in el["geometry"]]
        by.setdefault(nm or f"_{el['id']}", []).append(pts)
    rivers = []
    for nm, segs in by.items():
        length = 0
        for sg in segs:
            for (x1, y1), (x2, y2) in zip(sg, sg[1:]):
                length += math.hypot((x2 - x1) * 88.5, (y2 - y1) * 110.6)
        if length < 30:
            continue
        rivers.append({"len": round(length), "name": nm, "lines": [[list(p) for p in simplify(sg, 0.0003)] for sg in segs]})
    if base is not None:
        return lakes, rivers
    write_json(OUT / "water.json", {"bbox": list(WBOX), "lakes": lakes, "rivers": rivers, "extra": []})
    print(f"  호수/하천면 {len(lakes)}개, 하천선 {len(rivers)}개")


def main(what="all"):
    OUT.mkdir(parents=True, exist_ok=True)
    s = session()
    if what in ("all", "terrain", "auto"):
        # 이미 만든 래스터는 재사용, 새로 추가된 권역만 생성
        import json as _j
        old = {m["name"]: m for m in (_j.loads((OUT / "rasters.json").read_text()) if (OUT / "rasters.json").exists() else [])}
        meta = [old[r[0]] if r[0] in old and (OUT / f"{r[0]}.webp").exists() else build_raster(s, *r) for r in RASTERS]
        write_json(OUT / "rasters.json", meta)
    if what == "auto":  # 하천 데이터 범위가 바뀌었을 때만 다시 받기
        import json as _j
        w = _j.loads((OUT / "water.json").read_text()) if (OUT / "water.json").exists() else {}
        what = "water" if w.get("bbox") != list(WBOX) else "none"
        for name, box in WEXTRA.items():
            if what != "none" or name in w.get("extra", []):
                continue
            try:
                lk, rv = build_water(s, box, base=w)
                w["lakes"] = w.get("lakes", []) + lk
                w["rivers"] = w.get("rivers", []) + rv
                w["extra"] = w.get("extra", []) + [name]
                write_json(OUT / "water.json", w)
                print(f"  추가 하천 {name}: 호수 {len(lk)} 하천 {len(rv)}")
            except Exception as e:
                from common import log_error
                log_error(f"하천 데이터({name}) 실패(기존 유지): {e}")
    if what in ("all", "water"):
        try:
            build_water(s)
        except Exception as e:
            # 실패해도 기존 하천 데이터는 지우지 않음 (이전 에피소드 지도 보호)
            print(f"  ! 하천 데이터 실패 — 기존 water.json 유지: {e}")
            from common import log_error
            log_error(f"하천 데이터 갱신 실패(기존 유지): {e}")
            if not (OUT / "water.json").exists():
                write_json(OUT / "water.json", {"lakes": [], "rivers": []})


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
