#!/bin/bash
# Wait for the latest face run, fetch: grid → novel_project/제안/하연_얼굴2D/얼굴_<run>.png, singles → C:\Users\user\tools\imggen\out\<run>\, open, notify.
# nohup ./get_face.sh <run> [now] > get_face.log 2>&1 &
[ "$2" = "now" ] || sleep 20
cd "$(dirname "$0")"; RUN=$1
ID=$(gh run list -w face -L1 --json databaseId -q '.[0].databaseId')
gh run watch "$ID" --exit-status > /dev/null 2>&1; ST=$?
rm -rf 받음_얼굴; gh run download "$ID" -n 얼굴결과 -D 받음_얼굴
P=~/novel_project/제안/하연_얼굴2D/얼굴_${RUN}.png; D=/mnt/c/Users/user/tools/imggen/out/$RUN
mkdir -p "$D" && cp 받음_얼굴/*.png "$D"/ 2>/dev/null; rm -f "$D/격자.png"
cp 받음_얼굴/격자.png "$P" 2>/dev/null && explorer.exe "$(wslpath -w "$P")"
echo "$(date '+%F %T') face $ID run $RUN state $ST → $P" >> status.txt
powershell.exe -NoProfile -c "[reflection.assembly]::loadwithpartialname('System.Windows.Forms')|Out-Null; \$n=New-Object System.Windows.Forms.NotifyIcon; \$n.Icon=[System.Drawing.SystemIcons]::Information; \$n.Visible=\$true; \$n.ShowBalloonTip(8000,'하연 얼굴','${RUN} 끝 (상태 ${ST})','Info'); Start-Sleep 9" > /dev/null 2>&1
