#!/usr/bin/env python3
"""Build hotspots, composites, palace_scenes.js, contact sheets for dir-order palaces 01-06."""
import json, os, sys, csv, shutil
sys.path.insert(0, '/workspace/ep/palace-all')
from compose2 import compose, card_metrics, load_fonts, W, H
from PIL import Image, ImageDraw, ImageFont

os.chdir('/workspace/ep/palace-all')
topics = json.load(open('topics.json', encoding='utf-8'))
ipa = json.load(open('american_ipa.json', encoding='utf-8'))
spots_all = json.load(open('dirorder_spots.json', encoding='utf-8'))
wordmap = {}
for t in topics:
    for w in t['words']:
        wordmap[(t['no'], w[0])] = w
fonts = load_fonts()
GAP = 18
META = {
    '01': dict(topic=1, scene='晴朗春日上午的老城屋顶花园露台（远处古塔）'),
    '02': dict(topic=2, scene='晴朗夏末上午的北方人家四合院院子'),
    '03': dict(topic=3, scene='晴朗金秋下午的城市公园（真人：散步的男士、读书的女士、一群游人、园丁、两位朋友）'),
    '04': dict(topic=4, scene='正午海边咖啡馆露台（白墙蓝白花砖、木甲板、碧海）'),
    '05': dict(topic=5, scene='阳光公寓玄关与客厅'),
    '06': dict(topic=6, scene='春日晴朗的湖边古典园林凉亭（垂柳、碧湖、红柱凉亭）'),
}

def build_key(key, bg=None):
    pal = spots_all[key]
    tno = pal['topic']
    spots = []
    for word, x, y, prop, why in pal['spots']:
        w = wordmap[(tno, word)]
        ip = ipa.get(word, w[1])
        pos = 'above'
        sp = {"wordId": w[3], "word": w[0], "ipa": ip, "zh": w[2],
              "xPct": float(x), "yPct": float(y)}
        _, ch, *_ = card_metrics(dict(sp, ipa=ip), *fonts)
        gap = GAP
        if pos == 'above' and y / 100 * H - gap - ch < 4:
            print('WARN would flip to below', key, word, 'y', y, 'card h', ch)
            # keep above if at all possible by nudging the dot down
            min_y = (4 + gap + ch) / H * 100 + 0.2
            if min_y <= 92:
                print('  nudge y to', round(min_y, 2))
                sp['yPct'] = round(min_y, 2)
            else:
                pos = 'below'
        sp['gapPx'] = gap
        sp['cardPos'] = pos
        sp['propNote'] = f"{prop}·{why}"
        spots.append(sp)
    os.makedirs('hotspots', exist_ok=True)
    os.makedirs('mapping', exist_ok=True)
    os.makedirs('composite', exist_ok=True)
    json.dump(spots, open(f'hotspots/hotspots_palace_{key}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    bg = bg or f'bg/palace_{key}d_bg.png'
    if not os.path.exists(bg):
        bg = pal['src']
        print('NOTE using 1280 src for', key)
    boxes = compose(bg, spots, f'composite/palace_{key}_composite')
    with open(f'mapping/mapping_palace_{key}.csv', 'w', newline='', encoding='utf-8-sig') as fh:
        wr = csv.writer(fh)
        wr.writerow(['route_order', 'wordId', 'word', 'zh', 'prop', 'reasoning', 'xPct', 'yPct', 'cardPos'])
        for i, s in enumerate(spots, 1):
            note = s['propNote'].split('·', 1)
            wr.writerow([i, s['wordId'], s['word'], s['zh'], note[0], note[1] if len(note)>1 else '', s['xPct'], s['yPct'], s['cardPos']])
    return spots

def scenes_js(keys):
    out = {}
    for key in keys:
        pal = spots_all[key]
        t = topics[pal['topic'] - 1]
        sp = json.load(open(f'hotspots/hotspots_palace_{key}.json', encoding='utf-8'))
        scene = {"id": "palace_" + key, "location": pal['scene'],
                 "bgImage": f"assets/scenes/palace_{key}_bg.webp", "aspectRatio": "16 / 9",
                 "hotspots": [{"id": s['wordId'], "word": s['word'], "ipa": s['ipa'], "zh": s['zh'],
                               "x": s['xPct'], "y": s['yPct'], "gapPct": round(s['gapPx'] / H * 100, 2),
                               "cardPos": s.get('cardPos', 'above'), "propNote": s['propNote']} for s in sp]}
        e = out.setdefault(t['name'], {"topicNo": t['no'], "scenes": []})
        e['scenes'].append(scene)
        if len(e['scenes']) == 1:
            e.update(bgImage=scene['bgImage'], aspectRatio=scene['aspectRatio'], hotspots=scene['hotspots'])
    js = ("/* Memory-palace scenes: click a hotspot -> playClip(id). "
          "Hotspots are stored in word-directory / flashcard order; 连读 follows this order. */\n"
          "window.PALACE_SCENES = " + json.dumps(out, ensure_ascii=False, indent=1) + ";\n")
    open('palace_scenes.js', 'w', encoding='utf-8').write(js)
    print('wrote palace_scenes.js')

def contact_sheets(keys):
    from tools.route_preview import preview
    for k in keys:
        # official numbered route on 2560 composite
        preview(k, out=f'composite/palace_{k}_route_v2.jpg')
        # also copy as requested name
        shutil.copy(f'composite/palace_{k}_route_v2.jpg', f'composite/{k}_route_v2.jpg')
    f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 22, index=2)
    # two sheets: cards and routes
    for kind, srcpat, dest in [
        ('cards', 'composite/palace_{}_composite.jpg', 'contact_sheet_v2.jpg'),
        ('routes', 'composite/palace_{}_route_v2.jpg', 'contact_sheet_routes_v2.jpg'),
    ]:
        tw, th, cols = 640, 360, 3
        rows = 2
        sheet = Image.new('RGB', (cols * tw + (cols + 1) * 12, rows * (th + 40) + 12), (245, 243, 238))
        d = ImageDraw.Draw(sheet)
        for i, key in enumerate(keys):
            im = Image.open(srcpat.format(key)).resize((tw, th), Image.LANCZOS)
            x = 12 + (i % cols) * (tw + 12); y = 12 + (i // cols) * (th + 40)
            sheet.paste(im, (x, y + 34))
            t = topics[spots_all[key]['topic'] - 1]
            d.text((x, y + 2), f"{key} · {t['name']}", fill=(29, 36, 33), font=f)
        sheet.save(dest, quality=88)
        print('wrote', dest)

if __name__ == '__main__':
    keys = sys.argv[1:] or ['01','02','03','04','05','06']
    for k in keys:
        print('=== build', k)
        build_key(k)
    scenes_js(['01','02','03','04','05','06'] if set(keys)==set(['01','02','03','04','05','06']) or len(keys)==6 else keys)
    if set(keys) >= set(['01','02','03','04','05','06']):
        contact_sheets(['01','02','03','04','05','06'])
