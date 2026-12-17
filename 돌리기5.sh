#!/bin/bash
# 5판: 로컬에서 몸 맞추기(2~3분) → bodies/체형5로 → 푸시 → Actions → 받기
set -e
M=~/novel_project/제안/하연_살찐몸/만들기
cd $M && python3 체형비교5.py
cd ~/hayeon-render && mkdir -p bodies/체형5 && cp $M/out_체형5/*.npy $M/out_체형5/치수.json bodies/체형5/
git add -A && git commit -q -m "체형비교 5판 고침(배를 공복 몸 위에 얹음, 밑가슴 따라 늚): 두께감 5 × 배 채움(앞배+윗배, 가슴 G→H) 5

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q
./get.sh 체형비교5
