#!/bin/bash
# rend les trois images en pleine définition (environ 25 min)
cd "$(dirname "$0")"; O=${1:-/tmp/reel}; mkdir -p $O
python3 lieux.py cuisine 1080 56 $O/cuisine.png; python3 volant.py 1080 56 $O/volant.png; python3 lieux.py maison 1080 56 $O/maison.png
for q in volant maison cuisine; do python3 finition.py $O/$q.png $O/$q.jpg; done; echo FINI
