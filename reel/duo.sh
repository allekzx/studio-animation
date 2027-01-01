for q in H C; do timeout 280 python3 test2.py $q 2>&1 | grep -v "^Fra\|Saved\|^$\|Deprec\|S=bpy" | tail -12; done; python3 -c "
import cv2,numpy as np;cv2.imwrite('/tmp/t2.jpg',np.hstack([cv2.imread('/tmp/t2%s.png'%q) for q in 'HC']))"
