# hayeon-render

MakeHuman(CC0) 몸을 MPFB2 + Blender 4.5(Cycles, CPU)로 렌더하는 계산 전용 저장소. `main`에 푸시하면 Actions가 몸마다 러너를 나눠 정면·옆을 찍고, 한 장 모음과 옷 입힌 .blend를 `결과` 아티팩트로 남긴다.

- `bodies/<묶음>/<kg>_<체형>.npy`: 몸 꼭짓점(cm, y 위, MakeHuman 기본 몸 번호), `치수.json`
- `scripts/`: `setup.sh`(Blender·MPFB·CC0 자산·HDRI), `사람.py`(한 장 렌더), `옷파일.py`(.blend), `모으기.py`(한 장 모음)
- 자산: MakeHuman system assets(CC0), Poly Haven HDRI(CC0), MPFB2(GPLv3, 실행만)
