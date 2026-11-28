#!/usr/bin/env python3
"""v4 compose: cards centered above objects, optional cardDxPx + cardScale."""
import json, sys, os, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 2560, 1440
S = 2
FONT_WORD = "/usr/share/fonts/truetype/sand-box/google/Noto Sans/NotoSans-VariableFont_wdth,wght.ttf"
FONT_IPA = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_ZH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

def fonts(scale=1.0):
    fw = ImageFont.truetype(FONT_WORD, max(8, int(34 * S * scale)))
    try:
        fw.set_variation_by_axes([800, 100])
    except Exception:
        pass
    fi = ImageFont.truetype(FONT_IPA, max(8, int(21 * S * scale)))
    fz = ImageFont.truetype(FONT_ZH, max(8, int(21 * S * scale)), index=2)
    return fw, fi, fz

def card_metrics(spot, fw, fi, fz, scale=1.0):
    padx = 19 * scale
    pady = 12 * scale
    border = 2
    gap = 2 * scale
    lh = [34 * 1.12 * scale, 21 * 1.25 * scale, 21 * 1.28 * scale]
    texts = [spot["word"], "/" + spot["ipa"] + "/", spot["zh"]]
    fonts_ = [fw, fi, fz]
    tw = max(f.getlength(t) / S for f, t in zip(fonts_, texts))
    w = max(152 * scale, tw + 2 * padx + 2 * border)
    h = sum(lh) + 2 * gap + 2 * pady + 2 * border
    return w, h, texts, fonts_, lh, padx, pady, border, gap

def card_box(sp):
    scale = float(sp.get("cardScale", 1.0))
    fw, fi, fz = fonts(scale)
    w, h, texts, fonts_, lh, padx, pady, border, gap = card_metrics(sp, fw, fi, fz, scale)
    cx = sp["xPct"] / 100 * W + float(sp.get("cardDxPx", 0))
    cy = sp["yPct"] / 100 * H
    x0, x1 = cx - w / 2, cx + w / 2
    if sp.get("cardPos", "above") == "below":
        y0 = cy + sp["gapPx"]; y1 = y0 + h
    else:
        y1 = cy - sp["gapPx"]; y0 = y1 - h
    if x0 < 4:
        x1 += 4 - x0; x0 = 4
    if x1 > W - 4:
        x0 -= x1 - (W - 4); x1 = W - 4
    return x0, y0, x1, y1, w, h, texts, fonts_, lh, padx, pady, border, scale

def compose(bg_path, spots, out_jpg, quality=92):
    base = Image.open(bg_path).convert("RGB").resize((W, H), Image.LANCZOS)
    big = (W * S, H * S)
    shadows = Image.new("RGBA", big, (0, 0, 0, 0))
    cards = Image.new("RGBA", big, (0, 0, 0, 0))
    dots = Image.new("RGBA", big, (0, 0, 0, 0))
    dsh = ImageDraw.Draw(shadows)
    dc = ImageDraw.Draw(cards)
    dd = ImageDraw.Draw(dots)
    boxes = []
    for sp in spots:
        x0, y0, x1, y1, w, h, texts, fonts_, lh, padx, pady, border, scale = card_box(sp)
        cx, cy = sp["xPct"] / 100 * W, sp["yPct"] / 100 * H
        boxes.append((sp["word"], x0, y0, x1, y1))
        dsh.rounded_rectangle([x0 * S, (y0 + 8) * S, x1 * S, (y1 + 8) * S], radius=20 * S * scale, fill=(29, 36, 33, 41))
        dc.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=20 * S * scale, fill=(221, 217, 204, 255))
        dc.rounded_rectangle([(x0 + 2) * S, (y0 + 2) * S, (x1 - 2) * S, (y1 - 2) * S], radius=18 * S * scale, fill=(255, 255, 255, 245))
        ty = y0 + 2 + pady
        colors = [(29, 36, 33, 255), (14, 122, 95, 255), (79, 88, 81, 255)]
        for t, f, l, col in zip(texts, fonts_, lh, colors):
            asc, desc = f.getmetrics()
            th = (asc + desc) / S
            dc.text(((x0 + 2 + padx) * S, (ty + (l - th) / 2) * S), t, font=f, fill=col)
            ty += l + 2 * scale
        r_out = (15 / 2 + 2.5)
        dsh.ellipse([(cx - r_out) * S, (cy - r_out + 3) * S, (cx + r_out) * S, (cy + r_out + 3) * S], fill=(0, 0, 0, 92))
        dd.ellipse([(cx - r_out) * S, (cy - r_out) * S, (cx + r_out) * S, (cy + r_out) * S], fill=(255, 255, 255, 255))
        dd.ellipse([(cx - 7.5) * S, (cy - 7.5) * S, (cx + 7.5) * S, (cy + 7.5) * S], fill=(229, 57, 53, 255))
    shadows = shadows.filter(ImageFilter.GaussianBlur(8 * S / 2))
    over = Image.alpha_composite(shadows, cards)
    over = Image.alpha_composite(over, dots).resize((W, H), Image.LANCZOS)
    out = Image.alpha_composite(base.convert("RGBA"), over).convert("RGB")
    out.save(out_jpg, quality=quality, optimize=True, progressive=True)
    return out, boxes

def add_route(im, spots):
    d = ImageDraw.Draw(im, "RGBA")
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    except Exception:
        f = ImageFont.load_default()
    pts = [(s["xPct"] / 100 * W, s["yPct"] / 100 * H, s["word"]) for s in spots]
    if len(pts) >= 2:
        for i in range(len(pts) - 1):
            d.line([pts[i][:2], pts[i + 1][:2]], fill=(14, 122, 95, 200), width=4)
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
        nx, ny = x + 26, y - 26
        d.ellipse([nx - r, ny - r, nx + r, ny + r], fill=(14, 122, 95, 230), outline=(255, 255, 255, 255), width=3)
        label = str(i)
        bbox = d.textbbox((0, 0), label, font=f)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.text((nx - tw / 2, ny - th / 2 - 2), label, fill=(255, 255, 255, 255), font=f)
    return im

def segs_intersect(a, b, c, d, eps=1e-6):
    def cross(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    def onseg(p, q, r):
        return (min(p[0], r[0]) - eps <= q[0] <= max(p[0], r[0]) + eps and
                min(p[1], r[1]) - eps <= q[1] <= max(p[1], r[1]) + eps)
    d1, d2 = cross(a, b, c), cross(a, b, d)
    d3, d4 = cross(c, d, a), cross(c, d, b)
    if ((d1 > eps and d2 < -eps) or (d1 < -eps and d2 > eps)) and ((d3 > eps and d4 < -eps) or (d3 < -eps and d4 > eps)):
        return True
    if abs(d1) <= eps and onseg(a, c, b): return True
    if abs(d2) <= eps and onseg(a, d, b): return True
    if abs(d3) <= eps and onseg(c, a, d): return True
    if abs(d4) <= eps and onseg(c, b, d): return True
    return False

def check(spots, boxes, objects):
    issues = []
    # card overlap
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]:
                issues.append(f"OVERLAP {a[0]}/{b[0]}")
            # same-band warn
            xo = a[1] < b[3] + 12 and b[1] < a[3] + 12
            yo = a[2] < b[4] and b[2] < a[4]
            if xo and not yo:
                dy = abs(spots[i]["yPct"] - spots[j]["yPct"])
                if dy < 15:
                    issues.append(f"SEVERE same-band {a[0]}/{b[0]} dy={dy:.1f}%")
                elif dy < 30:
                    issues.append(f"warn same-band {a[0]}/{b[0]} dy={dy:.1f}%")
        if boxes[i][1] < 0 or boxes[i][3] > W or boxes[i][2] < 0 or boxes[i][4] > H:
            issues.append(f"OUT {boxes[i][0]}")
    # route
    pts = [(s["xPct"] / 100 * W, s["yPct"] / 100 * H, s["word"]) for s in spots]
    for i in range(len(pts) - 1):
        for j in range(i + 2, len(pts) - 1):
            if segs_intersect(pts[i][:2], pts[i + 1][:2], pts[j][:2], pts[j + 1][:2]):
                issues.append(f"ROUTE CROSS {pts[i][2]}-{pts[i+1][2]} x {pts[j][2]}-{pts[j+1][2]}")
    # left y non-increasing for first 5 (I you he she it)
    for i in range(4):
        if spots[i + 1]["yPct"] > spots[i]["yPct"] + 0.4:
            issues.append(f"warn left-y increase {spots[i]['word']}->{spots[i+1]['word']}")
    # top x non-decreasing we..there = indices 5..10
    for i in range(5, 10):
        if spots[i + 1]["xPct"] < spots[i]["xPct"] - 0.4:
            issues.append(f"warn top-x decrease {spots[i]['word']}->{spots[i+1]['word']}")
    # right y non-decreasing what..how = 11..13
    for i in range(11, 13):
        if spots[i + 1]["yPct"] < spots[i]["yPct"] - 0.4:
            issues.append(f"warn right-y decrease {spots[i]['word']}->{spots[i+1]['word']}")
    p0 = pts[0]; p1 = pts[-1]
    d = ((p0[0] - p1[0]) ** 2 + (p0[1] - p1[1]) ** 2) ** 0.5
    diag = (W * W + H * H) ** 0.5
    if d < 0.35 * diag:
        issues.append(f"SEVERE start/end too close {d/diag*100:.1f}%")
    else:
        issues.append(f"info start/end gap {d/diag*100:.1f}% diag")
    if spots[0]["yPct"] < 60 or spots[-1]["yPct"] < 60:
        issues.append("warn start/end y < 60%")
    if spots[-1]["xPct"] - spots[0]["xPct"] < 40:
        issues.append("warn start/end x gap < 40%")
    # dots vs object bboxes; cards vs own object
    for sp in spots:
        word = sp["word"]
        ob = objects[word]
        x, y = sp["xPct"], sp["yPct"]
        x0, y0, x1, y1 = ob  # pct
        if not (x0 <= x <= x1 and y0 <= y <= y1):
            issues.append(f"DOT OFF {word} ({x:.2f},{y:.2f}) not in obj ({x0},{y0},{x1},{y1})")
        # card box
        for b in boxes:
            if b[0] == word:
                # card bottom should be above object top
                card_bottom_pct = b[4] / H * 100
                if card_bottom_pct > y0 + 0.3:
                    issues.append(f"CARD COVERS OWN {word}: card_bottom {card_bottom_pct:.2f}% > obj_top {y0}%")
                # card horizontal should overlap object x (centered-ish)
                cx = (b[1] + b[3]) / 2 / W * 100
                ocx = (x0 + x1) / 2
                if abs(cx - ocx) > 4.0 and word not in ("where", "what"):
                    issues.append(f"warn card not centered {word}: card_cx {cx:.1f} obj_cx {ocx:.1f}")
    return issues

if __name__ == "__main__":
    pass
