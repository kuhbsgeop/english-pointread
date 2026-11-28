import numpy as np,cv2
from PIL import Image
K=1.25  # 1024-space -> 1280 px
def L(p):return np.array(Image.open(p).convert('RGB')).astype(np.float32)
def diffmask(src,plate,b,th=28,close=11):
    x0,y0,x1,y1=[round(v*K) for v in b]
    d=np.abs(src[y0:y1,x0:x1]-plate[y0:y1,x0:x1]).sum(2)
    d=cv2.GaussianBlur(d,(5,5),0);m=(d>th).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((close,close),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    keep=[1+int(np.argmax(st[1:,4]))] if n>1 else []
    m=np.isin(lab,keep).astype(np.uint8)
    # fill holes
    ff=m.copy();h,w=m.shape;mk=np.zeros((h+2,w+2),np.uint8);cv2.floodFill(ff,mk,(0,0),1);m=m|(1-ff)
    m=cv2.dilate(m,np.ones((5,5),np.uint8))
    return m,(x0,y0)
def paste(dst,src,plate,b,cx,top,scale,feather=4,th=28,extra=None,close=11):
    """b: src bbox in 1024 space (generous). cx/top: % target of mask bbox (top of object incl. everything)."""
    m,(x0,y0)=diffmask(src,plate,b,th,close)
    if extra is not None: m=extra(m)
    ys,xs=np.nonzero(m);mx0,mx1,my0,my1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    p=src[y0+my0:y0+my1,x0+mx0:x0+mx1];mm=m[my0:my1,mx0:mx1].astype(np.float32)
    sz=(max(1,round(p.shape[1]*scale)),max(1,round(p.shape[0]*scale)))
    p=cv2.resize(p,sz,interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC)
    mm=cv2.resize(mm,sz,interpolation=cv2.INTER_LINEAR)
    k=feather*2+1;mm=cv2.GaussianBlur(mm,(k,k),0);mm=np.clip((mm-0.15)/0.85,0,1)  # slight erode
    H,W=dst.shape[:2];X=round(cx/100*W-sz[0]/2);Y=round(top/100*H)
    a=mm[...,None];reg=dst[Y:Y+sz[1],X:X+sz[0]]
    hh,ww=reg.shape[:2];reg[:]=reg*(1-a[:hh,:ww])+p[:hh,:ww]*a[:hh,:ww]
    return dict(x0=round(X/W*100,2),x1=round((X+sz[0])/W*100,2),top=round(Y/H*100,2),bottom=round((Y+sz[1])/H*100,2),cx=cx)
def save(a,p):Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(p,quality=95)
def gcmask(src,b,it=6,fg=None):
    x0,y0,x1,y1=[round(v*K) for v in b];pad=12
    X0,Y0=max(0,x0-pad),max(0,y0-pad);X1,Y1=min(src.shape[1],x1+pad),min(src.shape[0],y1+pad)
    img=src[Y0:Y1,X0:X1].astype(np.uint8).copy();m=np.zeros(img.shape[:2],np.uint8)
    bg=np.zeros((1,65),np.float64);fgm=np.zeros((1,65),np.float64)
    cv2.grabCut(img,m,(x0-X0,y0-Y0,x1-x0,y1-y0),bg,fgm,it,cv2.GC_INIT_WITH_RECT)
    if fg:
        for (a,b2,c,d2) in fg: m[round(b2*K)-Y0:round(d2*K)-Y0,round(a*K)-X0:round(c*K)-X0]=cv2.GC_FGD
        cv2.grabCut(img,m,None,bg,fgm,3,cv2.GC_INIT_WITH_MASK)
    mm=((m==1)|(m==3)).astype(np.uint8)
    mm=cv2.morphologyEx(mm,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(mm)
    if n>1: mm=(lab==1+int(np.argmax(st[1:,4]))).astype(np.uint8)
    ff=mm.copy();h,w=mm.shape;mk=np.zeros((h+2,w+2),np.uint8);cv2.floodFill(ff,mk,(0,0),1);mm=mm|(1-ff)
    return mm,(X0,Y0)
def gpaste(dst,src,b,cx,top,scale,feather=2,fg=None,shadow=(0.05,0.03,0.45),it=6,addmask=None):
    m,(x0,y0)=gcmask(src,b,it,fg)
    if addmask is not None: m=addmask(m,x0,y0)
    ys,xs=np.nonzero(m);mx0,mx1,my0,my1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    p=src[y0+my0:y0+my1,x0+mx0:x0+mx1];mm=m[my0:my1,mx0:mx1].astype(np.float32)
    sz=(max(1,round(p.shape[1]*scale)),max(1,round(p.shape[0]*scale)))
    p=cv2.resize(p,sz,interpolation=cv2.INTER_AREA);mm=cv2.resize(mm,sz,interpolation=cv2.INTER_LINEAR)
    k=feather*2+1;mm=cv2.GaussianBlur(mm,(k,k),0)
    H,W=dst.shape[:2];X=round(cx/100*W-sz[0]/2);Y=round(top/100*H)
    if shadow:
        dx,dy,al=shadow;sh=np.zeros(dst.shape[:2],np.float32)
        # shadow: only the lower part of the object footprint, offset
        foot=mm.copy();foot[:int(sz[1]*0.45)]=0
        sx,sy=X+round(sz[0]*dx),Y+round(sz[1]*dy)
        sh[sy:sy+sz[1],sx:sx+sz[0]]=foot[:H-sy,:W-sx]
        sh=cv2.GaussianBlur(sh,(0,0),6)*al
        dst[:]=dst*(1-sh[...,None])
    a=mm[...,None];reg=dst[Y:Y+sz[1],X:X+sz[0]];hh,ww=reg.shape[:2]
    reg[:]=reg*(1-a[:hh,:ww])+p[:hh,:ww]*a[:hh,:ww]
    return dict(x0=round(X/W*100,2),x1=round((X+sz[0])/W*100,2),top=round(Y/H*100,2),bottom=round((Y+sz[1])/H*100,2),cx=cx)
def mpaste(dst,src,box,draw,cx,top,scale,feather=2,shadow=None):
    """box in 1280px; draw(mask,ox,oy) draws 1s using cv2 in px coords offset."""
    x0,y0,x1,y1=box;m=np.zeros((y1-y0,x1-x0),np.uint8);draw(m,x0,y0)
    return _place(dst,src[y0:y1,x0:x1],m,cx,top,scale,feather,shadow)
def _place(dst,p,m,cx,top,scale,feather,shadow):
    ys,xs=np.nonzero(m);mx0,mx1,my0,my1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    p=p[my0:my1,mx0:mx1];mm=m[my0:my1,mx0:mx1].astype(np.float32)
    sz=(max(1,round(p.shape[1]*scale)),max(1,round(p.shape[0]*scale)))
    p=cv2.resize(p,sz,interpolation=cv2.INTER_AREA);mm=cv2.resize(mm,sz,interpolation=cv2.INTER_LINEAR)
    k=feather*2+1;mm=cv2.GaussianBlur(mm,(k,k),0)
    H,W=dst.shape[:2];X=round(cx/100*W-sz[0]/2);Y=round(top/100*H)
    if shadow:
        dx,dy,al=shadow;sh=np.zeros(dst.shape[:2],np.float32);foot=mm.copy();foot[:int(sz[1]*0.45)]=0
        sx,sy=X+round(sz[0]*dx),Y+round(sz[1]*dy);sh[sy:sy+sz[1],sx:sx+sz[0]]=foot[:H-sy,:W-sx]
        sh=cv2.GaussianBlur(sh,(0,0),6)*al;dst[:]=dst*(1-sh[...,None])
    a=mm[...,None];reg=dst[Y:Y+sz[1],X:X+sz[0]];hh,ww=reg.shape[:2]
    reg[:]=reg*(1-a[:hh,:ww])+p[:hh,:ww]*a[:hh,:ww]
    return dict(x0=round(X/W*100,2),x1=round((X+sz[0])/W*100,2),top=round(Y/H*100,2),bottom=round((Y+sz[1])/H*100,2),cx=cx)
def patch(dst,srcimg,box,dxdy,feather=15):
    """copy srcimg region box(1280px) shifted by dxdy -> into dst box, feathered rectangle"""
    x0,y0,x1,y1=box;dx,dy=dxdy;w,h=x1-x0,y1-y0
    m=np.zeros((h,w),np.float32);f=feather;m[f:h-f,f:w-f]=1;m=cv2.GaussianBlur(m,(0,0),f/2)
    s=srcimg[y0+dy:y1+dy,x0+dx:x1+dx];dst[y0:y1,x0:x1]=dst[y0:y1,x0:x1]*(1-m[...,None])+s*m[...,None]
