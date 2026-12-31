#!/bin/bash
# six directions : photos + rendus. ./da3.sh [largeur]   (dans travail/, apres casting.sh E F G H I K)
export W=${1:-1440}; for v in E F G H I K; do if [ $v = I ]; then V=$v node rendus_shot.js 0 scene portrait; V=$v node rendus_shot.js 1 scene portrait; else V=$v node rendus_shot.js 0 scene portrait; fi; done
for x in "tele E" "cinquante F" "gros G" "anime H" "stop I" "bd K"; do set -- $x; echo "scene$2 $1"; echo "portrait$2 $1"; done | xargs -P2 -L1 python3 rendus_post.py; python3 planche_da3.py
