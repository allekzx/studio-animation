#!/bin/bash
# planches du nuage : ./nuage.sh 540   (dans travail/, après QUI_LISTE="NORBERT ODETTE" ./casting.sh E F G H I A)
for v in ${V:-E F G H I A}; do node nuage_shot.js $v ${1:-900} arret colere mignon; done; echo ${V:-E F G H I A} | tr ' ' '\n' | xargs -P2 -L1 python3 nuage_post.py
