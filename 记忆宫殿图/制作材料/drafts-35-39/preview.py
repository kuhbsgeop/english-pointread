import sys,json
from pathlib import Path
sys.path.insert(0,'/workspace/ep/palace-next-batch/work');import compose_final_batch as C
from PIL import ImageDraw
B=Path('/workspace/ep/palace-next-batch/work/batch-35-39')
def run(k,bg,pos,scale=.62,out=None,show=True):
    d=json.load(open(B/f'{k}_plan.json'));its=[]
    for it,p in zip(d['items'],pos):
        its.append({**it,'cxPct':p[0],'topPct':p[1],'cardScale':p[2] if len(p)>2 else scale,'cardDxPx':p[3] if len(p)>3 else 0})
    rv,laid=C.compose_one(bg,its)
    dr=ImageDraw.Draw(rv)
    dr.line([(l['lx'],l['ly']) for l in laid],fill=(13,157,108),width=4)
    for l in laid:
        x0,y0,x1,y1=l['box']
        if show:print(f"{l['i']:2} {l['word']:9} card x{x0/25.6:5.1f}-{x1/25.6:5.1f} y{y0/14.4:5.1f}-{y1/14.4:5.1f}")
    print(C.issues_for(laid))
    rv.resize((1536,864)).save(out or B/f'pv/{k}.jpg',quality=92)
    return laid
