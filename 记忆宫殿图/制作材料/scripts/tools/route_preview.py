#!/usr/bin/env python3
"""Numbered clockwise-route preview: composite + route numbers, gap left open."""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/workspace/ep/palace-all')
from compose2 import W, H

def preview(key, out=None):
    os.chdir('/workspace/ep/palace-all')
    bg = f'composite/palace_{key}_composite.jpg'
    sp = json.load(open(f'hotspots/hotspots_palace_{key}.json', encoding='utf-8'))
    im = Image.open(bg).convert('RGB')
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im, 'RGBA')
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
        fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except Exception:
        f = fs = ImageFont.load_default()
    pts = [(s['xPct'] / 100 * W, s['yPct'] / 100 * H, s['word']) for s in sp]
    # solid path 1..n, no closing segment (the start/end gap stays visually open)
    if len(pts) >= 2:
        for i in range(len(pts) - 1):
            d.line([pts[i][:2], pts[i + 1][:2]], fill=(14, 122, 95, 200), width=4)
        # dashed hint across the gap, very light, so the empty interval is obvious
        x0, y0 = pts[-1][0], pts[-1][1]
        x1, y1 = pts[0][0], pts[0][1]
        segs = 18
        for k in range(0, segs, 2):
            t0, t1 = k / segs, (k + 1) / segs
            d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0),
                    (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)],
                   fill=(200, 80, 40, 140), width=3)
    r = 20
    for i, (x, y, w) in enumerate(pts, 1):
        # number badge slightly offset so it doesn't cover the red dot
        nx, ny = x + 26, y - 26
        d.ellipse([nx - r, ny - r, nx + r, ny + r], fill=(14, 122, 95, 230), outline=(255, 255, 255, 255), width=3)
        label = str(i)
        bbox = d.textbbox((0, 0), label, font=f)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.text((nx - tw / 2, ny - th / 2 - 2), label, fill=(255, 255, 255, 255), font=f)
    out = out or f'composite/palace_{key}_route.jpg'
    # save a slightly smaller preview for sharing, but keep 2560 on the long side
    im.save(out, quality=90, optimize=True, progressive=True)
    print('wrote', out, 'route', pts[0][2], '->', pts[-1][2], 'n=', len(pts))

if __name__ == '__main__':
    keys = sys.argv[1:] or ['01', '02']
    for k in keys:
        preview(k)
