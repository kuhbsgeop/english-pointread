#!/usr/bin/env python3
"""Stage 2: overlay loci dots + word cards onto the text-free base image.
Matches MEMORY_PALACE_IMAGE_GUIDE.md section 5.1 (.loci-dot / .word-thumb) on a 2560x1440 canvas.
Usage: python3 compose_palace.py [--bg palace_05_bg.png] [--spots hotspots_palace_05.json] [--out palace_05_composite]
"""
import argparse, json
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 2560, 1440
S = 2  # supersample factor for smooth shapes

FONT_WORD = "/usr/share/fonts/truetype/sand-box/google/Noto Sans/NotoSans-VariableFont_wdth,wght.ttf"
FONT_IPA = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_ZH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

def load_fonts():
    fw = ImageFont.truetype(FONT_WORD, 34 * S)
    try:
        fw.set_variation_by_axes([800, 100])  # axes order: Weight, Width
    except Exception:
        pass
    fi = ImageFont.truetype(FONT_IPA, 21 * S)
    # NotoSansCJK ttc: index 2 = SC
    fz = ImageFont.truetype(FONT_ZH, 21 * S, index=2)
    return fw, fi, fz

def shadow_layer(size, draw_fn, offset, blur, rgba):
    lay = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    draw_fn(d, offset, rgba)
    return lay.filter(ImageFilter.GaussianBlur(blur))

def card_metrics(spot, fw, fi, fz):
    padx, pady, border, gap = 19, 12, 2, 2
    lh = [34 * 1.12, 21 * 1.25, 21 * 1.28]
    texts = [spot["word"], "/" + spot["ipa"] + "/", spot["zh"]]
    fonts = [fw, fi, fz]
    tw = max(f.getlength(t) / S for f, t in zip(fonts, texts))
    w = max(152, tw + 2 * padx + 2 * border)
    h = sum(lh) + 2 * gap + 2 * pady + 2 * border
    return w, h, texts, fonts, lh

def compose(bg_path, spots, out_base):
    base = Image.open(bg_path).convert("RGB").resize((W, H), Image.LANCZOS)
    fw, fi, fz = load_fonts()
    big = (W * S, H * S)
    shadows = Image.new("RGBA", big, (0, 0, 0, 0))
    cards = Image.new("RGBA", big, (0, 0, 0, 0))
    dots = Image.new("RGBA", big, (0, 0, 0, 0))
    dsh = ImageDraw.Draw(shadows)
    dc = ImageDraw.Draw(cards)
    dd = ImageDraw.Draw(dots)
    boxes = []
    for sp in spots:
        cx, cy = sp["xPct"] / 100 * W, sp["yPct"] / 100 * H
        w, h, texts, fonts, lh = card_metrics(sp, fw, fi, fz)
        x0, x1 = cx - w / 2, cx + w / 2
        if sp.get("cardPos", "above") == "below":
            y0 = cy + sp["gapPx"]; y1 = y0 + h
        else:
            y1 = cy - sp["gapPx"]; y0 = y1 - h
        # keep card inside canvas horizontally
        if x0 < 4: x1 += 4 - x0; x0 = 4
        if x1 > W - 4: x0 -= x1 - (W - 4); x1 = W - 4
        boxes.append((sp["word"], x0, y0, x1, y1))
        # card shadow 0 8px 24px rgba(29,36,33,.16)
        dsh.rounded_rectangle([x0 * S, (y0 + 8) * S, x1 * S, (y1 + 8) * S], radius=20 * S, fill=(29, 36, 33, 41))
        # card: border #ddd9cc 2px, bg white .96
        dc.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=20 * S, fill=(221, 217, 204, 255))
        dc.rounded_rectangle([(x0 + 2) * S, (y0 + 2) * S, (x1 - 2) * S, (y1 - 2) * S], radius=18 * S, fill=(255, 255, 255, 245))
        ty = y0 + 2 + 12
        colors = [(29, 36, 33, 255), (14, 122, 95, 255), (79, 88, 81, 255)]
        for t, f, l, col in zip(texts, fonts, lh, colors):
            asc, desc = f.getmetrics()
            th = (asc + desc) / S
            dc.text(((x0 + 2 + 19) * S, (ty + (l - th) / 2) * S), t, font=f, fill=col)
            ty += l + 2
        # dot: 15px + 2.5px white border, shadow 0 3px 8px rgba(0,0,0,.36)
        r_out = (15 / 2 + 2.5)
        dsh.ellipse([(cx - r_out) * S, (cy - r_out + 3) * S, (cx + r_out) * S, (cy + r_out + 3) * S], fill=(0, 0, 0, 92))
        dd.ellipse([(cx - r_out) * S, (cy - r_out) * S, (cx + r_out) * S, (cy + r_out) * S], fill=(255, 255, 255, 255))
        dd.ellipse([(cx - 7.5) * S, (cy - 7.5) * S, (cx + 7.5) * S, (cy + 7.5) * S], fill=(229, 57, 53, 255))
    shadows = shadows.filter(ImageFilter.GaussianBlur(8 * S / 2))
    over = Image.alpha_composite(shadows, cards)
    over = Image.alpha_composite(over, dots).resize((W, H), Image.LANCZOS)
    out = Image.alpha_composite(base.convert("RGBA"), over).convert("RGB")
    out.save(out_base + ".jpg", quality=88, optimize=True, progressive=True)
    for q in (88, 86):
        out.save(out_base + ".webp", quality=q, method=6)
        import os
        if os.path.getsize(out_base + ".webp") <= 500_000:
            break
    # overlap check between cards
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]:
                print("WARNING card overlap:", a[0], b[0])
        a = boxes[i]
        if a[1] < 0 or a[3] > W or a[2] < 0 or a[4] > H:
            print("WARNING card out of canvas:", a[0])
    return boxes

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bg", default="palace_05_bg.png")
    ap.add_argument("--spots", default="hotspots_palace_05.json")
    ap.add_argument("--out", default="palace_05_composite")
    a = ap.parse_args()
    spots = json.load(open(a.spots, encoding="utf-8"))
    for b in compose(a.bg, spots, a.out):
        print("%-5s card x %.1f-%.1f%%  y %.1f-%.1f%%" % (b[0], b[1] / W * 100, b[3] / W * 100, b[2] / H * 100, b[4] / H * 100))
