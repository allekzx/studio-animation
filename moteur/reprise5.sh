#!/bin/bash
for k in 1 2 3 4 5 6 7 8;do L=$(python3 -c "
import os;m=[i for i in range(232,935) if not os.path.exists(f'f5/{i:04d}_ok.png')][:24];print(','.join('%.4f'%(i/15+.0005) for i in m))");[ -z "$L" ]&&break;node film5_shot.js f5 1080 t $L 8201;done;echo FIN
