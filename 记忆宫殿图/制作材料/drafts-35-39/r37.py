from comp import *
src=L('gen/37_edit1.jpg');plate=L('gen/37_plate.jpg');dst=src.copy()
patch(dst,plate,(770,140,850,225),(0,0),feather=8)     # dartboard off pillar
patch(dst,plate,(1035,470,1260,630),(0,0),feather=12)  # cushion off lounger
def dart(m,ox,oy):cv2.circle(m,(round(651*K)-ox,round(141.5*K)-oy),round(22.5*K),1,-1)
def cush(m,ox,oy):
    cv2.ellipse(m,(round(910*K)-ox,round(428*K)-oy),(round(64*K),round(39*K)),0,0,360,1,-1)
    cv2.fillPoly(m,[(np.array([(905,455),(950,452),(945,478),(930,470)],np.float32)*K-[ox,oy]).astype(np.int32)],1)
g1=L('gen/37_gen1.jpg');pre=dst.copy()
patch(dst,g1,(628,238,678,284),(0,0),feather=6)        # compass off (restore gen1 tiles)
def comp_(m,ox,oy):cv2.ellipse(m,(round(521.5*K)-ox,round(210*K)-oy),(round(11*K),round(12.5*K)),0,0,360,1,-1)
r={}
r['compass']=mpaste(dst,pre,(630,240,675,282),comp_,42.5,34.3,0.85,feather=1,shadow=(0.03,0.04,0.3))
r['dart']=mpaste(dst,src,(780,140,850,215),dart,63.6,26.6,1.0,feather=2)
r['cushion']=mpaste(dst,src,(1040,470,1250,610),cush,85.6,67.6,1.0,feather=2,shadow=(0.02,0.05,0.3))
for k,v in r.items():print(k,v)
save(dst,'out/37_bg.jpg')
