#!/bin/bash
# refait les images de l'extrait listées dans a_refaire.json, [a,b[
for k in $(seq 60);do L=$(python3 -c "
import json,os;m=[i for i in json.load(open('a_refaire.json')) if $1<=i<$2 and not os.path.exists(f'x6/{i:04d}_ok.png')][:12];print(','.join(map(str,m)))");[ -z "$L" ]&&break
T=$(python3 -c "print(','.join('%.4f'%(int(i)/15+.0005) for i in '$L'.split(',')))")
node extrait_shot.js x6 1080 t $T && python3 x5_post.py x6 0 0 $L;for q in ${L//,/ };do rm -f x6/$(printf %04d $q)_{cle,contre,coul,nor,pro,obj}.png;done;sleep 1;done;echo FIN
