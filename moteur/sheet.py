import cv2,glob,numpy as np,sys
c=int(sys.argv[1]);w=int(sys.argv[2])
I=[cv2.resize(cv2.imread(f),(w,w*16//9),interpolation=cv2.INTER_AREA) for f in sorted(glob.glob((sys.argv[3] if len(sys.argv)>3 else 'st')+'/*.jpg'))]
while len(I)%c:I.append(I[0]*0)
cv2.imwrite('sheet.png',np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
