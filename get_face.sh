#!/bin/bash
# Wait for the face run of <run>, fetch: grid → novel_project/사진/얼굴/얼굴_<run>.png, singles → C:\Users\user\tools\imggen\out\<run>\, open, notify.
# nohup ./get_face.sh <run> [run id] > get_face_<run>.log 2>&1 &
# Polls once a minute (gh run watch dies on API rate limits); notifies only after the run really ends.
cd "$(dirname "$0")"; RUN=$1; sleep 20
ID=$2; until [ -n "$ID" ]; do
  ID=$(gh run list -w face -L20 --json databaseId,displayTitle -q "[.[]|select(.displayTitle|startswith(\"얼굴 $RUN \"))][0].databaseId" 2>/dev/null); [ -n "$ID" ] || sleep 60; done
until [ "$(gh run view "$ID" --json status -q .status 2>/dev/null)" = "completed" ]; do sleep 60; done
CONC=$(gh run view "$ID" --json conclusion -q .conclusion)
OUT=받음_얼굴_$RUN; rm -rf $OUT; gh run download "$ID" -n 얼굴결과 -D $OUT
P=~/novel_project/사진/얼굴/얼굴_${RUN}.png; D=/mnt/c/Users/user/tools/imggen/out/$RUN
mkdir -p "$D" && cp $OUT/*.png "$D"/ 2>/dev/null; rm -f "$D/격자.png"
if cp $OUT/격자.png "$P" 2>/dev/null; then explorer.exe "$(wslpath -w "$P")"; MSG="${RUN} 끝, 그림 열림"; else MSG="${RUN} 실패(${CONC}), 그림 없음"; fi
echo "$(date '+%F %T') face $ID run $RUN $CONC → $P" >> status.txt
powershell.exe -NoProfile -c "[reflection.assembly]::loadwithpartialname('System.Windows.Forms')|Out-Null; \$n=New-Object System.Windows.Forms.NotifyIcon; \$n.Icon=[System.Drawing.SystemIcons]::Information; \$n.Visible=\$true; \$n.ShowBalloonTip(8000,'하연 얼굴','${MSG}','Info'); Start-Sleep 9" > /dev/null 2>&1
