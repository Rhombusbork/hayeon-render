# hayeon-render

MakeHuman(CC0) 몸을 MPFB2 + Blender 4.5(Cycles, CPU)로 렌더하는 계산 전용 저장소. `main`에 푸시하면 Actions가 몸마다 러너를 나눠 정면·옆을 찍고, 한 장 모음과 옷 입힌 .blend를 `결과` 아티팩트로 남긴다.

- `bodies/<묶음>/<kg>_<체형>.npy`: 몸 꼭짓점(cm, y 위, MakeHuman 기본 몸 번호), `치수.json`
- `scripts/`: `setup.sh`(Blender·MPFB·CC0 자산·HDRI), `사람.py`(한 장 렌더), `옷파일.py`(.blend), `모으기.py`(한 장 모음)
- 자산: MakeHuman system assets(CC0), Poly Haven HDRI(CC0), MPFB2(GPLv3, 실행만)

## 작업 나누기
- 몸: `render.yml`(bodies/, scripts/가 바뀔 때만). 받기 `./get.sh <이름>`.
- 얼굴: `face.yml`(faces/가 바뀔 때만, SDXL CPU, 장마다 러너 하나). 보내기는 작업실 `제안/하연_얼굴2D/만들기/보내기.sh <판>`, 받기 `./get_face.sh <판>`. 점수 모형 가중치는 올리지 않는다(비상업).
- 그 밖의 작업은 자기 폴더(`faces/` 등)와 자기 workflow 파일을 따로 두고 `paths:`로 자기 폴더에만 반응하게 한다. Blender 설치는 `scripts/setup.sh`와 같은 캐시 키(`blender-4.5.18-mpfb-cc0-v1`)를 같이 쓴다.
