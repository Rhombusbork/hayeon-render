#!/bin/bash
# 4판: 로컬에서 몸 맞추기(2~3분) → bodies/체형4로 → 푸시 → Actions → 받기
set -e
M=~/novel_project/제안/하연_살찐몸/만들기
cd $M && python3 체형비교4.py
cd ~/hayeon-render && mkdir -p bodies/체형4 && cp $M/out_체형4/*.npy $M/out_체형4/치수.json bodies/체형4/
git add -A && git commit -q -m "체형비교 4판: 68kg 뱃살형 상체 + 74kg 하체묵직형 하체, 몸 크기 5 × 앞배 5

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q
./get.sh 체형비교4
