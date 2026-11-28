from comp import *
src=L('gen/38_gen1.jpg');plate=L('gen/38_plate.jpg');add=L('gen/38_edit_add.jpg');dst=src.copy()
patch(dst,plate,(870,140,950,275),(0,0),feather=8)      # list off wall rod
patch(dst,plate,(1190,115,1280,250),(0,0),feather=8)    # cap off hook
patch(dst,plate,(1110,575,1250,690),(0,0),feather=10)   # bell off floor
def lst(m,ox,oy):
    cv2.fillPoly(m,[(np.array([(707,129),(741,128),(742,205),(708,206)],np.float32)*K-[ox,oy]).astype(np.int32)],1)
r={}
r['list']=mpaste(dst,src,(880,155,935,262),lst,71.6,26.6,0.62,feather=1,shadow=None)
r['cap']=gpaste(dst,add,(718,392,878,506),79.0,68.6,0.55,feather=2,fg=[(745,405,860,490)],shadow=(0.03,0.03,0.35))
r['bell']=gpaste(dst,add,(624,436,698,503),71.0,81.0,0.95,feather=2,fg=[(640,445,685,495)],shadow=None)
for k,v in r.items():print(k,v)
save(dst,'out/38_bg.jpg')
