#!/usr/bin/env python3
import json, csv, os, sys, shutil, importlib, glob
sys.path.insert(0, '/workspace/ep/palace-all')
from compose2 import compose, card_metrics, load_fonts, W, H
from PIL import Image
os.chdir('/workspace/ep/palace-all')
topics = json.load(open('topics.json', encoding='utf-8'))
wordmap = {}
for t in topics:
    for w in t['words']:
        wordmap[(t['no'], w[0])] = w
fonts = load_fonts()
IPA_FIX = json.load(open('ipa_fix.json', encoding='utf-8')) if os.path.exists('ipa_fix.json') else {}

def load_palaces():
    out = []
    for f in sorted(glob.glob('palaces_batch*.py')):
        mod = importlib.import_module(f[:-3])
        out += mod.PALACES
    return out

def build_one(p, only=None):
    key, tno = p['key'], p['topic']
    if only and key not in only:
        return
    spots = []
    GAP = 18  # px at 2560x1440: dot centre -> nearest card edge (dot radius 10 + 8px connector)
    for spot in p['spots']:
        word, x, y, top, prop, why = spot[:6]
        pos = spot[6] if len(spot) > 6 else 'above'
        w = wordmap[(tno, word)]
        ipa = w[1] or IPA_FIX.get(word, '')
        if pos == 'above':
            y = min(y, top + 2.2)  # dot sits on the prop just below its top edge, card directly above
        sp = {"wordId": w[3], "word": w[0], "ipa": ipa, "zh": w[2], "xPct": x, "yPct": round(y, 2)}
        _, ch, *_ = card_metrics(dict(sp, ipa=ipa), *fonts)
        gap = GAP
        if pos == 'above' and y / 100 * H - gap - ch < 4:
            pos = 'below'  # no room above (prop at top edge)
        sp["gapPx"] = gap
        sp["cardPos"] = pos
        sp["propNote"] = f"{prop}·{why}"
        spots.append((sp, prop, why))
    # sanity: all topic words covered across parts checked in report
    bg = f'bg/palace_{key}_bg.png'
    if not os.path.exists(bg):
        bg = p['src']
        print('NOTE using non-upscaled src for', key)
    json.dump([s for s, _, _ in spots], open(f'hotspots/hotspots_palace_{key}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    boxes = compose(bg, [s for s, _, _ in spots], f'composite/palace_{key}_composite')
    with open(f'mapping/mapping_palace_{key}.csv', 'w', newline='', encoding='utf-8-sig') as fh:
        wr = csv.writer(fh)
        wr.writerow(['route_order', 'wordId', 'word', 'zh', 'prop', 'reasoning', 'xPct', 'yPct'])
        for i, (s, prop, why) in enumerate(spots, 1):
            wr.writerow([i, s['wordId'], s['word'], s['zh'], prop, why, s['xPct'], s['yPct']])
    return spots

def topic5():
    src = '/workspace/ep/palace-sample'
    shutil.copy(f'{src}/palace_05_v3_bg.webp', 'bg/palace_05_bg.webp')
    shutil.copy(f'{src}/palace_05_v3_bg.png', 'bg/palace_05_bg.png')

def scenes_js(palaces):
    allp = list(palaces)
    allp.sort(key=lambda p: (p['topic'], p['key']))
    out = {}
    for p in allp:
        t = topics[p['topic'] - 1]
        sp = json.load(open(f"hotspots/hotspots_palace_{p['key']}.json", encoding='utf-8'))
        scene = {"id": "palace_" + p['key'], "location": p['scene'],
                 "bgImage": f"assets/scenes/palace_{p['key']}_bg.webp", "aspectRatio": "16 / 9",
                 "hotspots": [{"id": s['wordId'], "word": s['word'], "ipa": s['ipa'], "zh": s['zh'],
                               "x": s['xPct'], "y": s['yPct'], "gapPct": round(s['gapPx'] / H * 100, 2), "cardPos": s.get("cardPos", "above"),
                               "propNote": s['propNote']} for s in sp]}
        e = out.setdefault(t['name'], {"topicNo": t['no'], "scenes": []})
        e['scenes'].append(scene)
    for e in out.values():  # single-scene topics: also expose fields at top level (v3 compatible)
        if len(e['scenes']) == 1:
            s = e['scenes'][0]
            e.update(bgImage=s['bgImage'], aspectRatio=s['aspectRatio'], hotspots=s['hotspots'])
    js = "/* Memory-palace scenes: click a hotspot -> playClip(id). Multi-part topics list several scenes in route order. */\nwindow.PALACE_SCENES = " + json.dumps(out, ensure_ascii=False, indent=1) + ";\n"
    open('palace_scenes.js', 'w', encoding='utf-8').write(js)
    return allp

def contact_sheet(allp):
    from PIL import ImageDraw, ImageFont
    f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 22, index=2)
    tw, th, cols = 640, 360, 3
    rows = (len(allp) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 12, rows * (th + 40) + 12), (245, 243, 238))
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(allp):
        im = Image.open(f"composite/palace_{p['key']}_composite.jpg").resize((tw, th), Image.LANCZOS)
        x = 12 + (i % cols) * (tw + 12); y = 12 + (i // cols) * (th + 40)
        sheet.paste(im, (x, y + 34))
        t = topics[p['topic'] - 1]
        d.text((x, y + 2), f"{p['key']} · {t['name']} · {p['scene'][:16]}", fill=(29, 36, 33), font=f)
    sheet.save('contact_sheet.jpg', quality=85)

if __name__ == '__main__':
    only = set(sys.argv[1:]) or None
    palaces = load_palaces()
    for p in palaces:
        build_one(p, only)
    topic5()
    allp = scenes_js(palaces)
    contact_sheet(allp)
    # coverage report
    done = {}
    for p in palaces:
        done.setdefault(p['topic'], set()).update(s[0] for s in p['spots'])
    for tno, ws in sorted(done.items()):
        need = {w[0] for w in topics[tno - 1]['words']}
        if need != ws:
            print('COVERAGE MISMATCH topic', tno, 'missing', need - ws, 'extra', ws - need)
    print('built', len(allp), 'palaces')
    import subprocess; subprocess.run([sys.executable, '/workspace/ep/palace-all/layout_check.py'])
