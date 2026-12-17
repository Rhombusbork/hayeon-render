#!/bin/bash
# Blender 4.5 + MPFB2 + MakeHuman CC0 자산 + HDRI를 ~/tools, ~/.config/blender에 (로컬 작업실과 같은 자리)
set -e
B=~/tools/blender
if [ ! -x $B/blender ]; then
  mkdir -p ~/tools
  curl -sSL https://download.blender.org/release/Blender4.5/blender-4.5.18-linux-x64.tar.xz | tar xJ -C ~/tools
  mv ~/tools/blender-4.5.18-linux-x64 $B
fi
[ -d ~/.config/blender/4.5/extensions/blender_org/mpfb ] || $B/blender -q --online-mode --command extension install -s -e mpfb
D=~/.config/blender/4.5/extensions/.user/blender_org/mpfb/data
if [ ! -d $D/clothes ]; then
  mkdir -p $D
  curl -sSL -o /tmp/mh.zip https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
  unzip -q -o /tmp/mh.zip -d $D && rm /tmp/mh.zip
fi
mkdir -p ~/tools/hdri
[ -f ~/tools/hdri/studio_small_09_2k.hdr ] || curl -sSL -o ~/tools/hdri/studio_small_09_2k.hdr https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/studio_small_09_2k.hdr
echo setup-ok
