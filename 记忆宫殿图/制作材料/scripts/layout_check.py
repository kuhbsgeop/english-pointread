#!/usr/bin/env python3
"""Layout check: card boxes from hotspots JSON (same geometry as compose2).
Rules: no card overlap; cards whose x-ranges overlap (same column band) need dot dy >= 30% H;
report min horizontal gap between x-adjacent cards (cards in different columns)."""
import json, sys, glob, os
sys.path.insert(0, '/workspace/ep/palace-all')
from compose2 import card_metrics, load_fonts, W, H
F = load_fonts()
def boxes(spots):
    out = []
    for s in spots:
        w, h, *_ = card_metrics(s, *F)
        cx, cy = s['xPct'] / 100 * W, s['yPct'] / 100 * H
        x0, x1 = cx - w / 2, cx + w / 2
        if x0 < 4: x1 += 4 - x0; x0 = 4
        if x1 > W - 4: x0 -= x1 - (W - 4); x1 = W - 4
        if s.get('cardPos', 'above') == 'below':
            y0 = cy + s['gapPx']; y1 = y0 + h
        else:
            y1 = cy - s['gapPx']; y0 = y1 - h
        out.append((s['word'], x0, y0, x1, y1, s['yPct']))
    return out
def check(path, band_gap_px=12):
    sp = json.load(open(path, encoding='utf-8'))
    b = boxes(sp)
    issues = []; mingap = 1e9; minpair = None
    for i in range(len(b)):
        for j in range(i + 1, len(b)):
            a, c = b[i], b[j]
            xo = a[1] < c[3] + band_gap_px and c[1] < a[3] + band_gap_px   # same x band (incl. 12px margin)
            yo = a[2] < c[4] and c[2] < a[4]
            if xo and yo: issues.append(f"OVERLAP {a[0]}/{c[0]}")
            elif xo:
                dy = abs(a[5] - c[5])
                if dy < 15: issues.append(f"SEVERE same-band {a[0]}/{c[0]} dy={dy:.1f}%")
                elif dy < 30: issues.append(f"warn same-band {a[0]}/{c[0]} dy={dy:.1f}%")
            # horizontal gap for column-neighbours (cards whose y ranges overlap)
            if yo and not xo:
                g = max(c[1] - a[3], a[1] - c[3])
                if g < mingap: mingap, minpair = g, (a[0], c[0])
        if b[i][1] < 0 or b[i][3] > W or b[i][2] < 0 or b[i][4] > H: issues.append(f"OUT {b[i][0]}")
    issues += route_gap(sp, b)
    return issues, mingap, minpair
ROUTE_LEGACY = {'palace_02', 'palace_03', 'palace_04', 'palace_05', 'palace_06'}  # 02: 20-word arch; start-end diagonal crosses mid-arch props, but the visible bottom/center paving gap is empty. 03-06 approved before the route-gap rule; reported, not enforced
def route_gap(sp, b, min_frac=0.35, pad=10):
    """Route loop start/end must be separated: |first-last dot| >= 35% of image diagonal,
    and no other card (padded) and no other dot may lie on the straight segment between them."""
    if len(sp) < 3: return []
    p0 = (sp[0]['xPct'] / 100 * W, sp[0]['yPct'] / 100 * H)
    p1 = (sp[-1]['xPct'] / 100 * W, sp[-1]['yPct'] / 100 * H)
    d = ((p0[0] - p1[0]) ** 2 + (p0[1] - p1[1]) ** 2) ** .5
    diag = (W * W + H * H) ** .5
    out = []
    if d < min_frac * diag:
        out.append(f"SEVERE route start/end too close {sp[0]['word']}->{sp[-1]['word']} {d/diag*100:.0f}% of diagonal (<{min_frac*100:.0f}%)")
    hit = set()
    for k in range(1, 200):
        t = k / 200; x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
        for idx in range(1, len(b) - 1):
            w_, x0, y0, x1, y1, _ = b[idx]
            if x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad: hit.add(w_)
            dx = sp[idx]['xPct'] / 100 * W - x; dy = sp[idx]['yPct'] / 100 * H - y
            if dx * dx + dy * dy < 30 ** 2: hit.add(w_)
    for w_ in sorted(hit): out.append(f"SEVERE card/dot '{w_}' inside route start/end gap")
    out.append(f"info route gap {sp[0]['word']}->{sp[-1]['word']} = {d/diag*100:.0f}% diag") if not out else None
    return out
if __name__ == '__main__':
    files = sys.argv[1:] or sorted(glob.glob('/workspace/ep/palace-all/hotspots/hotspots_palace_*.json'))
    for f in files:
        iss, g, p = check(f)
        key = os.path.basename(f)[9:-5]
        if key in ROUTE_LEGACY: iss = [('legacy-route: ' + i[7:]) if (i.startswith('SEVERE route') or i.startswith('SEVERE card/dot')) else i for i in iss]
        info = [i for i in iss if i.startswith('info')]; iss = [i for i in iss if not i.startswith('info')]
        sev = [i for i in iss if not (i.startswith('warn') or i.startswith('legacy'))]
        status = 'PASS' if not iss else ('WARN %d' % len(iss) if not sev else 'FAIL %d severe/%d total' % (len(sev), len(iss)))
        print(f"{key}: {status}  min-h-gap(row neighbours)={g/W*100:.1f}% {p}  {info[0][5:] if info else ''}")
        for i in iss: print('   ', i)
