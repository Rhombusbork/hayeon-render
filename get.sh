#!/bin/bash
# 마지막 render 실행을 기다렸다 받아서: 모음 PNG → 작업실, .blend → 문서\하연, 그림 열기, 알림. nohup ./get.sh <이름> &
cd "$(dirname "$0")"; 이름=${1:-체형비교3}
sleep 20
id=$(gh run list -w render -L1 --json databaseId -q '.[0].databaseId')
gh run watch "$id" --exit-status > /dev/null 2>&1; 상태=$?
rm -rf 받음; gh run download "$id" -n 결과 -D 받음
P=~/novel_project/제안/하연_살찐몸/${이름}_모음.png
cp 받음/모음.png "$P" 2>/dev/null && code "$P" && explorer.exe "$(wslpath -w "$P")"
cp 받음/몸_옷.blend "/mnt/c/Users/user/Documents/하연/${이름}_옷.blend" 2>/dev/null
echo "$(date '+%F %T') render $id 상태 $상태 → $P" >> status.txt
powershell.exe -NoProfile -c "[reflection.assembly]::loadwithpartialname('System.Windows.Forms')|Out-Null; \$n=New-Object System.Windows.Forms.NotifyIcon; \$n.Icon=[System.Drawing.SystemIcons]::Information; \$n.Visible=\$true; \$n.ShowBalloonTip(8000,'하연 렌더','${이름} 끝 (상태 ${상태})','Info'); Start-Sleep 9" > /dev/null 2>&1
