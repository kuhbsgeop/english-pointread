#!/usr/bin/env python3
"""Parametric inverted-U (rounded) arc and even-spaced directory-order points."""
from __future__ import annotations
import json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 2560, 1440
ROOT = Path('/workspace/ep/palace-all')

# Arc parameters are in PIXELS on the 2560x1440 canvas, then converted to percent.
# True circular corners; even spacing is isotropic (pixel arc length).
# start bottom-left, up the left rail, across the top with a slight bulge, down the right.
# yTop is scene-aware: high enough for a clear inverted-U and card space,
# but low enough that props can sit on real surfaces (parapet, eaves, park path, walls).
PARAMS = {
    # xL,xR,yTop,yBot,r,bulge  (pixels)
    '01': dict(xL=200, xR=2360, yTop=520, yBot=1180, r=220, bulge=30),  # parapet ~36%
    '02': dict(xL=160, xR=2400, yTop=500, yBot=1230, r=180, bulge=25, min_px=175),  # under eaves
    '03': dict(xL=200, xR=2360, yTop=580, yBot=1160, r=200, bulge=20),  # along the park path
    '05': dict(xL=200, xR=2360, yTop=300, yBot=1180, r=260, bulge=50),  # wall-mounted top stays high
}

WORDS = {
    '01': ['I','you','he','she','it','we','they','my','this','here','there','what','where','how'],
    '02': ['is','have','do','go','come','get','make','see','know','want','like','need','work','live','eat','drink','buy','help','say','fix'],
    '03': ['man','woman','people','time','day','water','food','car','house','job','money','friend'],
    '05': ['the','a','and','to','in','on','at','of','for','with','can','will','not','no','but'],
}

def _poly(cx, cy, r, a0, a1, n=80):
    """Circular arc in image coords (y down). Angles in radians, standard math (0=east, CCW)
    but we pass already-correct image-space parametric angles via x=cx+r*cos, y=cy+r*sin
    with sin measured in y-down if we want, so we just use cos/sin as given."""
    angs = np.linspace(a0, a1, n)
    return list(zip(cx + r * np.cos(angs), cy + r * np.sin(angs)))

def curve_points(p, samples=2000):
    """Return Nx2 array of the inverted-U in PIXEL coordinates."""
    xL, xR, yT, yB, r, bulge = p['xL'], p['xR'], p['yTop'], p['yBot'], p['r'], p['bulge']
    n_side = max(120, int(samples * 0.22))
    left = [(xL, y) for y in np.linspace(yB, yT + r, n_side)]
    ts = np.linspace(0, math.pi / 2, 80)
    cx, cy = xL + r, yT + r
    q1 = [(cx - r * math.cos(t), cy - r * math.sin(t)) for t in ts]
    n_top = max(200, int(samples * 0.36))
    xs = np.linspace(xL + r, xR - r, n_top)
    span = (xR - r) - (xL + r)
    top = [(x, yT - bulge * math.sin(math.pi * (x - (xL + r)) / span)) for x in xs]
    cx2, cy2 = xR - r, yT + r
    q2 = [(cx2 + r * math.sin(t), cy2 - r * math.cos(t)) for t in ts]
    right = [(xR, y) for y in np.linspace(yT + r, yB, n_side)]
    pts = left + q1[1:] + top[1:] + q2[1:] + right[1:]
    return np.array(pts, dtype=float)

def arclength_points(curve, n):
    d = np.sqrt(((curve[1:] - curve[:-1]) ** 2).sum(axis=1))
    s = np.concatenate([[0], np.cumsum(d)])
    total = s[-1]
    targets = np.linspace(0, total, n)
    xs = np.interp(targets, s, curve[:, 0])
    ys = np.interp(targets, s, curve[:, 1])
    return np.column_stack([xs, ys]), total

def dist_to_curve(px, py, curve):
    d = np.sqrt((curve[:, 0] - px) ** 2 + (curve[:, 1] - py) ** 2)
    return float(d.min())

def segs_intersect(a, b, c, d, eps=1e-9):
    """Open-segment intersection (shared endpoints don't count). Coords in any unit."""
    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    def on_seg(p, q, r):
        return (min(p[0], r[0]) - eps <= q[0] <= max(p[0], r[0]) + eps and
                min(p[1], r[1]) - eps <= q[1] <= max(p[1], r[1]) + eps)
    o1, o2 = orient(a, b, c), orient(a, b, d)
    o3, o4 = orient(c, d, a), orient(c, d, b)
    if abs(o1) < eps and on_seg(a, c, b) and not (np.allclose(c, a) or np.allclose(c, b)):
        return True
    if abs(o2) < eps and on_seg(a, d, b) and not (np.allclose(d, a) or np.allclose(d, b)):
        return True
    if o1 * o2 < -eps and o3 * o4 < -eps:
        return True
    return False

def to_pct_params(p):
    return dict(xL=p['xL']/W*100, xR=p['xR']/W*100, yTop=p['yTop']/H*100,
                yBot=p['yBot']/H*100, r=p['r']/W*100, bulge=p['bulge']/H*100,
                rY=p['r']/H*100)

def classify(pt, pp):
    """pt and pp in percent. Left/right include the lower half of each corner."""
    x, y = pt
    if x <= pp['xL'] + pp['r'] + 0.8 and y >= pp['yTop'] + pp['rY'] - 1.5:
        return 'left'
    if x >= pp['xR'] - pp['r'] - 0.8 and y >= pp['yTop'] + pp['rY'] - 1.5:
        return 'right'
    return 'top'

def hard_check(pts, curve, p, tol=0.35):
    issues = []
    # on-curve
    for i, (x, y) in enumerate(pts):
        d = dist_to_curve(x, y, curve)
        if d > tol:
            issues.append(f"OFF-ARC #{i+1} d={d:.2f}%")
    # self-intersection of consecutive-point chords (non-adjacent)
    n = len(pts)
    for i in range(n - 1):
        for j in range(i + 2, n - 1):
            if segs_intersect(pts[i], pts[i + 1], pts[j], pts[j + 1]):
                issues.append(f"CROSS {i+1}-{i+2} x {j+1}-{j+2}")
    # monotonicity by section
    labels = [classify(pt, p) for pt in pts]
    # left: y should be non-increasing (going up)
    left_idx = [i for i, l in enumerate(labels) if l == 'left']
    for a, b in zip(left_idx, left_idx[1:]):
        if pts[b][1] > pts[a][1] + 0.05:
            issues.append(f"LEFT y not monotonic {a+1}->{b+1} {pts[a][1]:.1f}->{pts[b][1]:.1f}")
    # top: x non-decreasing
    top_idx = [i for i, l in enumerate(labels) if l == 'top']
    for a, b in zip(top_idx, top_idx[1:]):
        if pts[b][0] + 0.05 < pts[a][0]:
            issues.append(f"TOP x not monotonic {a+1}->{b+1} {pts[a][0]:.1f}->{pts[b][0]:.1f}")
    # right: y non-decreasing (going down)
    right_idx = [i for i, l in enumerate(labels) if l == 'right']
    for a, b in zip(right_idx, right_idx[1:]):
        if pts[b][1] + 0.05 < pts[a][1]:
            issues.append(f"RIGHT y not monotonic {a+1}->{b+1} {pts[a][1]:.1f}->{pts[b][1]:.1f}")
    # start/end gap: first and last should be near bottom, x-separated, open bottom
    if pts[0][1] < 60:
        issues.append(f"START not low enough y={pts[0][1]:.1f}")
    if pts[-1][1] < 60:
        issues.append(f"END not low enough y={pts[-1][1]:.1f}")
    if pts[-1][0] - pts[0][0] < 40:
        issues.append(f"START-END x gap too small {pts[-1][0]-pts[0][0]:.1f}")
    return issues, labels

def card_issues(spots):
    sys.path.insert(0, str(ROOT))
    from compose2 import card_metrics, load_fonts, W as CW, H as CH
    from layout_check import boxes, route_gap
    F = load_fonts()
    # reuse layout_check.boxes — it expects word, xPct, yPct, gapPx, cardPos
    b = boxes(spots)
    issues = []
    for i in range(len(b)):
        for j in range(i + 1, len(b)):
            a, c = b[i], b[j]
            xo = a[1] < c[3] + 12 and c[1] < a[3] + 12
            yo = a[2] < c[4] and c[2] < a[4]
            if xo and yo:
                issues.append(f"OVERLAP {a[0]}/{c[0]}")
            elif xo:
                dy = abs(a[5] - c[5])
                if dy < 15:
                    issues.append(f"SEVERE same-band {a[0]}/{c[0]} dy={dy:.1f}%")
                elif dy < 30:
                    issues.append(f"warn same-band {a[0]}/{c[0]} dy={dy:.1f}%")
        if b[i][1] < 0 or b[i][3] > CW or b[i][2] < 0 or b[i][4] > CH:
            issues.append(f"OUT {b[i][0]}")
    issues += route_gap(spots, b)
    return issues

def enforce_min_gap(curve, pts_xy, min_px=190):
    """Keep first/last pinned; push consecutive points apart along the curve if closer than min_px.
    pts_xy is Nx2 in pixels, curve is Mx2 in pixels. Returns adjusted Nx2."""
    d = np.sqrt(((curve[1:] - curve[:-1]) ** 2).sum(axis=1))
    s = np.concatenate([[0], np.cumsum(d)])
    total = s[-1]
    # map each point to its arc-length
    def xy_to_s(x, y):
        i = int(np.argmin((curve[:, 0]-x)**2 + (curve[:, 1]-y)**2))
        return s[i]
    def s_to_xy(sv):
        sv = float(np.clip(sv, 0, total))
        return np.array([np.interp(sv, s, curve[:, 0]), np.interp(sv, s, curve[:, 1])])
    ss = np.array([xy_to_s(x, y) for x, y in pts_xy], dtype=float)
    ss[0], ss[-1] = 0, total
    for _ in range(80):
        moved = False
        for i in range(len(ss)-1):
            gap = ss[i+1] - ss[i]
            if gap < min_px:
                need = min_px - gap
                # move interior ends apart equally, clamped by neighbours
                lo = ss[i-1] + min_px if i > 0 else 0
                hi = ss[i+2] - min_px if i+2 < len(ss) else total
                left = max(lo, ss[i] - need/2)
                right = min(hi, ss[i+1] + need/2)
                if abs(left-ss[i]) > 0.3 or abs(right-ss[i+1]) > 0.3:
                    ss[i], ss[i+1] = left, right
                    moved = True
        ss = np.sort(ss)
        ss[0], ss[-1] = 0, total
        if not moved:
            break
    return np.array([s_to_xy(sv) for sv in ss])

def make_spots(key):
    old = json.loads((ROOT / f'hotspots/hotspots_palace_{key}.json').read_text())
    by_word = {h['word']: h for h in old}
    p = PARAMS[key]
    curve_px = curve_points(p)
    words = WORDS[key]
    pts_px, total = arclength_points(curve_px, len(words))
    pts_px = enforce_min_gap(curve_px, pts_px, min_px=p.get("min_px", 200))
    # convert to percent
    pts = np.column_stack([pts_px[:, 0] / W * 100, pts_px[:, 1] / H * 100])
    curve_pct = np.column_stack([curve_px[:, 0] / W * 100, curve_px[:, 1] / H * 100])
    pp = to_pct_params(p)
    issues, labels = hard_check(pts, curve_pct, pp, tol=0.5)
    spots = []
    for i, w in enumerate(words):
        src = by_word[w]
        spots.append({
            **{k: src[k] for k in src if k not in ('xPct', 'yPct')},
            'xPct': round(float(pts[i][0]), 2),
            'yPct': round(float(pts[i][1]), 2),
            'gapPx': 18,
            'cardPos': 'above',
            'arcSection': labels[i],
        })
    ciss = card_issues(spots)
    # If any real OVERLAP, push the later point of each overlapping pair further along the arc.
    if any(i.startswith('OVERLAP') for i in ciss):
        d = np.sqrt(((curve_px[1:] - curve_px[:-1]) ** 2).sum(axis=1))
        sline = np.concatenate([[0], np.cumsum(d)])
        def xy_to_s(x, y):
            i = int(np.argmin((curve_px[:, 0]-x)**2 + (curve_px[:, 1]-y)**2))
            return sline[i]
        def s_to_xy(sv):
            sv = float(np.clip(sv, 0, sline[-1]))
            return np.array([np.interp(sv, sline, curve_px[:, 0]), np.interp(sv, sline, curve_px[:, 1])])
        ss = np.array([xy_to_s(x, y) for x, y in pts_px], dtype=float)
        word_i = {w: i for i, w in enumerate(words)}
        for _ in range(40):
            ciss = card_issues(spots)
            olap = [i for i in ciss if i.startswith('OVERLAP')]
            if not olap:
                break
            for msg in olap:
                a, b = msg.split()[1].split('/')
                i, j = word_i[a], word_i[b]
                if i > j: i, j = j, i
                # push j toward the end, i toward the start, 12 px along the curve
                lo = ss[i-1] + 180 if i else 0
                hi = ss[j+1] - 180 if j+1 < len(ss) else sline[-1]
                ss[i] = max(lo, ss[i] - 12)
                ss[j] = min(hi, ss[j] + 12)
            ss = np.sort(ss); ss[0], ss[-1] = 0, sline[-1]
            pts_px = np.array([s_to_xy(sv) for sv in ss])
            pts = np.column_stack([pts_px[:, 0] / W * 100, pts_px[:, 1] / H * 100])
            issues, labels = hard_check(pts, curve_pct, pp, tol=0.5)
            spots = []
            for i, w in enumerate(words):
                src = by_word[w]
                spots.append({
                    **{k: src[k] for k in src if k not in ('xPct', 'yPct')},
                    'xPct': round(float(pts[i][0]), 2),
                    'yPct': round(float(pts[i][1]), 2),
                    'gapPx': 18, 'cardPos': 'above', 'arcSection': labels[i],
                })
        ciss = card_issues(spots)
    return dict(key=key, params=p, paramsPct=pp, arcLenPx=total, hard=issues, cards=ciss, spots=spots,
                points=[{'word': w, 'x': round(float(pts[i][0]), 2), 'y': round(float(pts[i][1]), 2),
                         'section': labels[i]} for i, w in enumerate(words)])

def draw_guides(key, rec):
    # 2560 overlay + 1280 reference (no numbers) on current bg
    bg_path = ROOT / f'bg/palace_{key}_bg.jpg'
    bg = Image.open(bg_path).convert('RGB').resize((W, H), Image.LANCZOS)
    # dim
    dim = Image.blend(bg, Image.new('RGB', (W, H), (255, 255, 255)), 0.28)
    # numbered guide
    guide = dim.copy()
    d = ImageDraw.Draw(guide, 'RGBA')
    p = rec['params']
    curve = curve_points(p, 2000)
    xy = [(float(x), float(y)) for x, y in curve]
    d.line(xy, fill=(14, 122, 95, 220), width=8)
    # dashed gap
    x0, y0 = rec['points'][-1]['x'] / 100 * W, rec['points'][-1]['y'] / 100 * H
    x1, y1 = rec['points'][0]['x'] / 100 * W, rec['points'][0]['y'] / 100 * H
    for k in range(0, 20, 2):
        t0, t1 = k / 20, (k + 1) / 20
        d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0),
                (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)],
               fill=(200, 80, 40, 160), width=5)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 40)
        font_s = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    except Exception:
        font = font_s = ImageFont.load_default()
    for i, pt in enumerate(rec['points'], 1):
        x, y = pt['x'] / 100 * W, pt['y'] / 100 * H
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(229, 57, 53, 255), outline=(255, 255, 255, 255), width=4)
        nx, ny = x + 28, y - 32
        d.ellipse([nx - 22, ny - 22, nx + 22, ny + 22], fill=(14, 122, 95, 240), outline=(255, 255, 255, 255), width=3)
        lab = str(i)
        bb = d.textbbox((0, 0), lab, font=font)
        d.text((nx - (bb[2] - bb[0]) / 2, ny - (bb[3] - bb[1]) / 2 - 2), lab, fill='white', font=font)
        d.text((x + 8, y + 18), pt['word'], fill=(20, 20, 20, 255), font=font_s)
    out_dir = ROOT / 'arc_v3'
    guide.save(out_dir / f'guide_{key}_2560.jpg', quality=90)
    guide.resize((1280, 720), Image.LANCZOS).save(out_dir / f'guide_{key}.jpg', quality=90)
    # reference for image model: colored dots only, no numbers/text, stronger dots, thin arc
    ref = Image.blend(bg, Image.new('RGB', (W, H), (255, 255, 255)), 0.12)
    rd = ImageDraw.Draw(ref, 'RGBA')
    rd.line(xy, fill=(255, 220, 40, 180), width=6)
    palette = [
        (229, 57, 53), (255, 143, 0), (67, 160, 71), (30, 136, 229),
        (123, 31, 162), (0, 151, 167), (216, 67, 21), (21, 101, 192),
    ]
    for i, pt in enumerate(rec['points']):
        x, y = pt['x'] / 100 * W, pt['y'] / 100 * H
        col = palette[i % len(palette)]
        rd.ellipse([x - 22, y - 22, x + 22, y + 22], fill=col + (255,), outline=(255, 255, 255, 255), width=5)
    ref.resize((1280, 720), Image.LANCZOS).save(out_dir / f'ref_{key}.jpg', quality=92)
    # also a clean numbered schematic (white) for us
    sch = Image.new('RGB', (W, H), (248, 246, 240))
    sd = ImageDraw.Draw(sch, 'RGBA')
    sd.line(xy, fill=(14, 122, 95, 255), width=8)
    for k in range(0, 20, 2):
        t0, t1 = k / 20, (k + 1) / 20
        sd.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0),
                 (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)],
                fill=(200, 80, 40, 200), width=5)
    for i, pt in enumerate(rec['points'], 1):
        x, y = pt['x'] / 100 * W, pt['y'] / 100 * H
        sd.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(229, 57, 53, 255), outline=(0, 0, 0, 255), width=3)
        lab = f"{i} {pt['word']}"
        sd.text((x + 20, y - 28), lab, fill=(20, 20, 20), font=font)
    sch.resize((1280, 720), Image.LANCZOS).save(out_dir / f'schema_{key}.jpg', quality=90)
    print('wrote guides for', key)

def main():
    out = {}
    for key in ['01', '02', '03', '05']:
        rec = make_spots(key)
        out[key] = rec
        hard_bad = [i for i in rec['hard']]
        card_bad = [i for i in rec['cards'] if not i.startswith('warn') and not i.startswith('info') and not i.startswith('legacy')]
        print(f"=== {key} n={len(rec['spots'])} hard={len(hard_bad)} card_severe={len(card_bad)}")
        print('  sections:', ' '.join(f"{p['word']}:{p['section'][0]}" for p in rec['points']))
        print('  first', rec['points'][0], 'last', rec['points'][-1])
        for i in rec['hard']:
            print('  HARD', i)
        for i in rec['cards']:
            print('  CARD', i)
        draw_guides(key, rec)
        # write per-topic proposed hotspots (not installed yet)
        (ROOT / 'arc_v3' / f'hotspots_palace_{key}.json').write_text(
            json.dumps(rec['spots'], ensure_ascii=False, indent=1), encoding='utf-8')
    (ROOT / 'arc_v3' / 'points.json').write_text(json.dumps({
        k: {'params': v['params'], 'hard': v['hard'], 'cards': v['cards'], 'points': v['points']}
        for k, v in out.items()
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    print('done')

if __name__ == '__main__':
    main()
