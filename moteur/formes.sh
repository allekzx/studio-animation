#!/bin/bash
# sculpte et photographie des formes de Nora : ./formes.sh F1 F2 ...   (dans travail/)
for v in "$@"; do STYLE=$v MESH=mesh_$v python3 nora.py >log_$v 2>&1 || { tail -4 log_$v; continue; }; cp mesh/hand.bin mesh_$v/; V=$v W=720 H=900 timeout 150 node portrait_shot.js v1 peur profil; done
python3 -c "
import cv2,numpy as np
cv2.imwrite('po.jpg',np.vstack([np.hstack([cv2.resize(cv2.imread(f'po_{n}F{v}.jpg'),(400,500),interpolation=3) for v in range(1,7)]) for n in ('v1','peur','profil')]))"
