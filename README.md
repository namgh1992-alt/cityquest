# 시티 퀘스트: 우리 동네 시장님

초등학교 4학년 사회(2022 개정 교육과정: 지역 문제 해결, 도시 생활)를 위한 3D 도시 만들기 게임이에요.
three.js(r186)로 돌아가고, 건물·차량 모델은 Blender(bpy) 스크립트로 만들었어요.

## 바로 실행하기
정적 파일만으로 돌아가요. 이 저장소를 GitHub Pages로 켜면(Settings → Pages → Branch: main, / (root)) 바로 플레이할 수 있어요.
로컬에서는 폴더에서 `python3 -m http.server` 를 실행한 뒤 `http://localhost:8000` 을 열어요.
(파일을 더블클릭해서 열면 모듈 로딩이 막혀 동작하지 않아요.)

| 파일 | 내용 |
|---|---|
| `index.html` | 시작·로그인 화면 |
| `game.html` | 게임 본체(빌드 결과) |
| `city_glb.js` | 3D 모델 묶음(glTF를 base64로 담은 모듈) |
| `icons.webp` | 메뉴 아이콘 아틀라스 |
| `skin_start.webp`, `skin_login.webp` | 시작·로그인 화면 스킨 |

## 소스 (`source/`)
- `source/game/src/` — 게임 코드(data, world, game, ui, 확장 모듈들)와 `shell.html`, `login.html`
- `source/game/build.py` — src를 합쳐 `game.html`, `index.html`을 만들어요
- `source/blender/` — 모델 생성 스크립트. `models.py`가 나머지 파일을 차례로 실행해 `city.glb`를 만들어요
- `source/scan/scan.json` — 차량 캐릭터시트에서 읽은 실루엣 데이터

스크립트 안의 경로는 작업 환경 기준 절대경로(`/home/claude/...`)라서, 다시 빌드하려면 경로를 자기 환경에 맞게 바꿔야 해요.
모델 압축: `gltfpack -i city.glb -o city_q.glb -cc -kn -km -ke -vp 12` 후 base64로 `city_glb.js`를 만들어요.

실제 브랜드 로고·이름은 쓰지 않았어요.
