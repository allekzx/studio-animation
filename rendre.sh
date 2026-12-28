#!/bin/bash
# Calcule les images (reprise possible : les extraits deja faits sont gardes). Usage : ./rendre.sh   puis relancer jusqu a "TERMINE"
cd "$(dirname "$0")/travail"
curl -s -o /dev/null http://127.0.0.1:8123/film.html || (nohup python3 -m http.server 8123 >/dev/null 2>&1 &); sleep 1
timeout ${DUREE:-560} node render.js 0 2 > r0.log 2>&1 & A=$!
timeout ${DUREE:-560} node render.js 1 2 > r1.log 2>&1 & B=$!
wait $A; wait $B
N=$(python3 -c "import json,math;print(math.ceil(json.load(open('tl.json'))['N']/60))"); F=$(ls seg | grep -vc tmp)
echo "$F / $N extraits"; [ "$F" -ge "$N" ] && echo TERMINE
