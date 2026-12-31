#!/bin/bash
# reprise5.sh debut fin port : rend les images manquantes de f5 dans [debut,fin[
for k in $(seq 40);do L=$(python3 -c "
import os;m=[i for i in range($1,$2) if not os.path.exists(f'f5/{i:04d}_ok.png')][:24];print(','.join('%.4f'%(i/15+.0005) for i in m))");[ -z "$L" ]&&break;node film5_shot.js f5 1080 t $L $3;sleep 2;done;echo FIN
