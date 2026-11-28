#!/usr/bin/env python3
"""Compose 02-06: cards above objects, label dots under cards (01-final standard)."""
import json, sys, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, '/workspace/ep/palace-first-review-v4/work')
from compose_v4 import W, H, S, fonts, card_metrics, segs_intersect

R_RED = 7.5
R_OUT = 10.0
GAP_CARD_TO_RING = 6
DOT_CENTER_OFFSET = int(R_OUT + GAP_CARD_TO_RING)  # 16
CLEAR_BELOW_DOT = 3
NEEDED = DOT_CENTER_OFFSET + R_OUT + CLEAR_BELOW_DOT  # 29

FONT_NUM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def card_box_from_bottom(sp, card_cx, card_bottom, scale):
    fw, fi, fz = fonts(scale)
    w, h, texts, fonts_, lh, padx, pady, border, gap = card_metrics(sp, fw, fi, fz, scale)
    x0, x1 = card_cx - w / 2, card_cx + w / 2
    y1 = card_bottom
    y0 = y1 - h
    if x0 < 4:
        x1 += 4 - x0; x0 = 4
    if x1 > W - 4:
        x0 -= x1 - (W - 4); x1 = W - 4
    return x0, y0, x1, y1, w, h, texts, fonts_, lh, padx, pady, border, scale

def compose_one(bg, items, scale_default=0.88):
    base = Image.open(bg).convert('RGB').resize((W, H), Image.LANCZOS)
    big = (W * S, H * S)
    shadows = Image.new('RGBA', big, (0, 0, 0, 0))
    cards = Image.new('RGBA', big, (0, 0, 0, 0))
    dots = Image.new('RGBA', big, (0, 0, 0, 0))
    dsh = ImageDraw.Draw(shadows)
    dc = ImageDraw.Draw(cards)
    dd = ImageDraw.Draw(dots)
    laid = []
    for it in items:
        scale = float(it.get('cardScale', scale_default))
        dummy = {'word': it['word'], 'ipa': it['ipa'], 'zh': it['zh']}
        obj_top = it['topPct'] / 100.0 * H
        # card bottom: leave room for under-card dot
        card_bottom = obj_top - NEEDED
        # optional extra raise
        card_bottom -= float(it.get('extraRaisePx', 0))
        card_cx = it['cxPct'] / 100.0 * W + float(it.get('cardDxPx', 0))
        x0, y0, x1, y1, w, h, texts, fonts_, lh, padx, pady, border, scale = card_box_from_bottom(
            dummy, card_cx, card_bottom, scale)
        lx = (x0 + x1) / 2
        ly = y1 + DOT_CENTER_OFFSET
        laid.append({**it, 'box': (x0, y0, x1, y1), 'lx': lx, 'ly': ly, 'scale': scale,
                     'texts': texts, 'fonts': fonts_, 'lh': lh, 'padx': padx, 'pady': pady})
        dsh.rounded_rectangle([x0*S, (y0+8)*S, x1*S, (y1+8)*S], radius=20*S*scale, fill=(29,36,33,41))
        dc.rounded_rectangle([x0*S, y0*S, x1*S, y1*S], radius=20*S*scale, fill=(221,217,204,255))
        dc.rounded_rectangle([(x0+2)*S, (y0+2)*S, (x1-2)*S, (y1-2)*S], radius=18*S*scale, fill=(255,255,255,245))
        ty = y0 + 2 + pady
        colors = [(29,36,33,255), (14,122,95,255), (79,88,81,255)]
        for t, f, l, col in zip(texts, fonts_, lh, colors):
            asc, desc = f.getmetrics()
            th = (asc + desc) / S
            dc.text(((x0+2+padx)*S, (ty+(l-th)/2)*S), t, font=f, fill=col)
            ty += l + 2*scale
        dsh.ellipse([(lx-R_OUT)*S, (ly-R_OUT+3)*S, (lx+R_OUT)*S, (ly+R_OUT+3)*S], fill=(0,0,0,92))
        dd.ellipse([(lx-R_OUT)*S, (ly-R_OUT)*S, (lx+R_OUT)*S, (ly+R_OUT)*S], fill=(255,255,255,255))
        dd.ellipse([(lx-R_RED)*S, (ly-R_RED)*S, (lx+R_RED)*S, (ly+R_RED)*S], fill=(229,57,53,255))
    shadows = shadows.filter(ImageFilter.GaussianBlur(8*S/2))
    over = Image.alpha_composite(shadows, cards)
    over = Image.alpha_composite(over, dots).resize((W, H), Image.LANCZOS)
    out = Image.alpha_composite(base.convert('RGBA'), over).convert('RGB')
    return out, laid

def add_route(im, laid):
    d = ImageDraw.Draw(im, 'RGBA')
    try:
        f = ImageFont.truetype(FONT_NUM, 36)
    except Exception:
        f = ImageFont.load_default()
    pts = [(it['lx'], it['ly'], it['word']) for it in laid]
    if len(pts) >= 2:
        for i in range(len(pts)-1):
            d.line([pts[i][:2], pts[i+1][:2]], fill=(14,122,95,200), width=4)
        x0,y0 = pts[-1][0], pts[-1][1]
        x1,y1 = pts[0][0], pts[0][1]
        segs = 18
        for k in range(0, segs, 2):
            t0,t1 = k/segs, (k+1)/segs
            d.line([(x0+(x1-x0)*t0, y0+(y1-y0)*t0),
                    (x0+(x1-x0)*t1, y0+(y1-y0)*t1)], fill=(200,80,40,140), width=3)
    r = 18
    for i,(x,y,w) in enumerate(pts,1):
        nx, ny = x+24, y-24
        d.ellipse([nx-r, ny-r, nx+r, ny+r], fill=(14,122,95,230), outline=(255,255,255,255), width=3)
        label=str(i)
        bbox=d.textbbox((0,0), label, font=f)
        tw,th=bbox[2]-bbox[0], bbox[3]-bbox[1]
        d.text((nx-tw/2, ny-th/2-2), label, fill=(255,255,255,255), font=f)
    return im

def issues_for(laid):
    issues=[]
    boxes=[(it['word'],)+it['box'] for it in laid]
    for i in range(len(boxes)):
        a=boxes[i]
        if a[1]<0 or a[3]>W or a[2]<0 or a[4]>H:
            issues.append(f'OUT {a[0]}')
        for j in range(i+1,len(boxes)):
            b=boxes[j]
            if a[1]<b[3] and b[1]<a[3] and a[2]<b[4] and b[2]<a[4]:
                issues.append(f'OVERLAP {a[0]}/{b[0]}')
    pts=[(it['lx'], it['ly'], it['word']) for it in laid]
    for i in range(len(pts)-1):
        for j in range(i+2, len(pts)-1):
            if segs_intersect(pts[i][:2], pts[i+1][:2], pts[j][:2], pts[j+1][:2]):
                issues.append(f'ROUTE CROSS {pts[i][2]}-{pts[i+1][2]} x {pts[j][2]}-{pts[j+1][2]}')
    if len(pts)>=2:
        p0,p1=pts[0],pts[-1]
        d=math.hypot(p0[0]-p1[0], p0[1]-p1[1])
        diag=math.hypot(W,H)
        issues.append(f'info start/end gap {d/diag*100:.1f}% diag')
        if d < 0.35*diag:
            issues.append(f'SEVERE start/end too close {d/diag*100:.1f}%')
        if p0[1]/H*100 < 55 or p1[1]/H*100 < 55:
            issues.append(f'warn start/end y low {p0[1]/H*100:.0f}% {p1[1]/H*100:.0f}%')
    return issues

if __name__=='__main__':
    data=json.load(open(sys.argv[1], encoding='utf-8'))
    outdir=Path(sys.argv[2])
    bg=outdir/'background.jpg'
    review, laid = compose_one(bg, data['items'], data.get('scale', 0.88))
    issues=issues_for(laid)
    review.save(outdir/'review.jpg', quality=90, optimize=True, progressive=True)
    route=add_route(review.copy(), laid)
    route.save(outdir/'route_review.jpg', quality=90, optimize=True, progressive=True)
    work=Path('/workspace/ep/palace-next-batch/work')/outdir.name
    work.mkdir(parents=True, exist_ok=True)
    review.resize((1280,720), Image.Resampling.LANCZOS).save(work/'review_1280.jpg', quality=92)
    route.resize((1280,720), Image.Resampling.LANCZOS).save(work/'route_1280.jpg', quality=92)
    spots=[]
    for it in laid:
        x0,y0,x1,y1=it['box']
        spots.append({
            'wordId': it['wordId'],
            'word': it['word'],
            'ipa': it['ipa'],
            'zh': it['zh'],
            'objectAnchor': {
                'xPct': round(it['cxPct'],2),
                'yPct': round(it['ayPct'],2),
                'xPx': int(round(it['cxPct']/100*W)),
                'yPx': int(round(it['ayPct']/100*H)),
                'note': it.get('note',''),
            },
            'labelDot': {
                'xPct': round(it['lx']/W*100,2),
                'yPct': round(it['ly']/H*100,2),
                'xPx': int(round(it['lx'])),
                'yPx': int(round(it['ly'])),
                'role': 'underCardLabel_notObjectHotspot',
            },
            'card': {
                'cardPos': 'above',
                'cardScale': it['scale'],
                'boxPx': [round(x0,1), round(y0,1), round(x1,1), round(y1,1)],
            },
            'propNote': it.get('note',''),
        })
    doc={
        'version': 'palace-batch1-overlay',
        'topic': outdir.name,
        'canvas': {'width':2560,'height':1440},
        'note': '预览叠图层坐标，不是点读热点部署。labelDot 在词框正下方；objectAnchor 是物品主体参考锚点，画面上不再绘制。未部署、未改 Mac。',
        'labelDotStyle': {
            'role': 'underCardLabel_notObjectHotspot',
            'diameterPx': 15, 'outlinePx': 2.5,
            'gapFromCardBottomToRingTopPx': 6,
            'centerOffsetBelowCardPx': 16,
        },
        'spots': spots,
    }
    json.dump(doc, open(outdir/'spots.json','w'), ensure_ascii=False, indent=2)
    print(outdir.name, 'issues:')
    for i in issues:
        print(' ', i)
    for it in laid:
        x0,y0,x1,y1=it['box']
        print(f"  {it['word']:8} card {x0/W*100:5.1f}-{x1/W*100:5.1f} {y0/H*100:5.1f}-{y1/H*100:5.1f}  dot {it['lx']/W*100:.1f},{it['ly']/H*100:.1f}")
