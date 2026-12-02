# 게임용 차량 에셋(veh_glb.js)

KTX-I(동력차·객차)와 Porsche 911(992) 고정밀 파이프라인(`car_pipeline_src.zip`의 `ktx/`, `car4/`) 결과를 게임 크기로 줄여 넣고,
기존 차량·나무에는 멀리서 쓰는 가벼운 모델(`이름@lo`)을 만들어 `veh_glb.js`(GLB base64 모듈)로 묶어요.

1. `python3 stats.py pc 0.4`, `python3 stats.py coach 0.4`, `python3 stats.py p911 0.4` → 부품 피클
2. 게임을 로컬로 띄우고 `python3 extract.py` → 기존 차량·나무 형상 `game_veh.json`
3. `python3 make_assets.py /path/to/veh_glb.js` → QEM 단순화(`qem.mjs`, 경계 보존·뒤집힘 방지) + 원본 법선 전사 + 양자화 GLB

| 모델 | 원본 | 게임(가까이) | 멀리(@lo) |
|---|---|---|---|
| v_911c | 55만 면 | 약 1만 면 | 약 2.6천 면 |
| v_ktx_pc | 20만 면 | 약 7천 면 | 약 2.4천 면 |
| v_ktx_coach | 22만 면 | 약 4.6천 면 | 약 1.5천 면 |

배율: 911 0.145(균등), KTX 길이 0.092 · 단면 0.152(게임 선로 간격 0.44에 맞춘 비율).
좌표: 파이프라인(앞 -X, 오른쪽 +Y, 위 +Z) → 게임(앞 +X, 오른쪽 +Z, 위 +Y).

테스트: `prep.sh`(three.js 로컬 경로로 바꾼 테스트 사본), `run.py`/`stat.js`(삼각형·메모리), `train.py`(KTX 운행), `ipad.py`(iPad 10세대 흉내).
