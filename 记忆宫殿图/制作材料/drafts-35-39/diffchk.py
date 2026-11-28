import sys,cv2,numpy as np
a=cv2.imread(sys.argv[1]).astype(np.float32);b=cv2.imread(sys.argv[2]).astype(np.float32)
d=cv2.GaussianBlur(np.abs(a-b).sum(2),(9,9),0);m=(d>60).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(m)
for i in range(1,n):
  x,y,w,h,ar=st[i]
  if ar>150: print(f"x{x/12.8:5.1f}-{(x+w)/12.8:5.1f} y{y/7.2:5.1f}-{(y+h)/7.2:5.1f} area{ar}")
