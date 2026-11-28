from comp import *
src=L('gen/36_gen5.jpg');plate=L('gen/36_plate.jpg');dst=src.copy()
patch(dst,plate,(190,250,330,322),(0,0),feather=10)   # pills off barrel
patch(dst,plate,(8,284,175,360),(0,0),feather=10)     # egg nest off hay bale
patch(dst,plate,(370,276,446,345),(0,0),feather=8)    # clock-like timer -> tomato timer
def pill(m,ox,oy):
    pts=np.array([(163,222),(166,216),(245,211),(248,216),(248,237),(167,248),(163,245)],np.float32)*K-[ox,oy]
    cv2.fillPoly(m,[pts.astype(np.int32)],1)
def nest(m,ox,oy):
    cv2.ellipse(m,(round(98*K)-ox,round(253*K)-oy),(round(52*K),round(13*K)),0,0,360,1,-1)
    cv2.ellipse(m,(round(76*K)-ox,round(247*K)-oy),(round(11*K),round(12*K)),0,0,360,1,-1)
r={}
r['pills']=mpaste(dst,src,(190,255,325,320),pill,7.6,43.6,0.95,feather=2,shadow=(0.03,0.04,0.35))
r['egg']=mpaste(dst,src,(50,285,200,345),nest,20.6,38.6,0.72,feather=3,shadow=None)
for k,v in r.items():print(k,v)
save(dst,'out/36_bg.jpg')
