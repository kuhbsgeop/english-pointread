#!/usr/bin/env python3
"""Install v3 palaces 01/02/03/05, compose, route previews, contact sheets, palace_scenes.js.
Does not touch 04/06 backgrounds. Does not deploy.
"""
import json, os, re, shutil, csv, hashlib, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, '/workspace/ep/palace-all')
os.chdir('/workspace/ep/palace-all')
from compose2 import compose, W, H
from tools.route_preview import preview

ROOT = Path('/workspace/ep/palace-all')
KEYS_NEW = ['01', '02', '03', '05']
ALL = ['01', '02', '03', '04', '05', '06']
TOPICS = json.loads((ROOT / 'topics.json').read_text(encoding='utf-8'))
TOPIC_BY_NO = {t['no']: t for t in TOPICS}

# Scene-accurate prop notes for the new images (meanings / homophones unchanged).
NOTE_UPDATES = {
    '01': {
        'I': '地面矮凳旁的鸟窝（几颗蛋）·我≈窝（wǒ/wō）',
        'he': '露台女儿墙边的古塔·他≈塔（tā/tǎ）',
        'we': '盆景木桌上搭着的围巾·我们 we≈围（wéi）：围巾',
        'they': '女儿墙上的盆景·他们 they≈苔（tái）：青苔',
        'where': '右侧近处带灰瓦屋顶的邻屋·哪里=那片房子',
    },
    '02': {
        'is': '左下小桌上的黄褐色点心（拟柿饼）·是≈柿（shì）',
        'come': '院中北屋门前的棕色门垫·来=欢迎来',
        'eat': '东厢廊下桌上的一碗食物（拟面条）·吃=吃面条',
    },
    '03': {
        'man': '草坪左侧站着的中年男士（真人）·男人=真实的男士',
        'woman': '长椅上坐着的女士（真人）·女人=真实的女士',
        'time': '园路旁的日晷·时间=日晷（看太阳影子知时间）',
        'money': '草地上的钱包/粉盒（拟人民币）·钱=真钱',
    },
    '05': {
        'the': '左下地面支架上展开的折扇·折≈这',
        'in': '墙上木架玻璃罐里的梨·梨≈里（在里面）',
        'for': '墙上挂着的红丝带礼盒·给',
        'will': '右侧立着的砧板上的生姜·姜≈将',
        'not': '地板上的皮鞋·步≈不',
        'no': '右下叠好的白布·布≈不',
    },
}

LOC_UPDATES = {
    '01': '晴朗春日上午的老城屋顶花园露台（露台古塔）',
}


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def install_bgs():
    hashes04_06 = {p: md5(p) for p in [
        'bg/palace_04_bg.webp', 'bg/palace_04_bg.png', 'bg/palace_04_bg.jpg',
        'bg/palace_06_bg.webp', 'bg/palace_06_bg.png', 'bg/palace_06_bg.jpg',
    ]}
    for k in KEYS_NEW:
        for ext in ('png', 'jpg', 'webp'):
            src = ROOT / f'bg/palace_{k}v3_bg.{ext}'
            dst = ROOT / f'bg/palace_{k}_bg.{ext}'
            if not src.exists():
                raise SystemExit(f'missing upscaled bg {src}')
            shutil.copy2(src, dst)
            print('installed', dst, dst.stat().st_size)
    for p, h in hashes04_06.items():
        nh = md5(p)
        if nh != h:
            raise SystemExit(f'FATAL: {p} changed {h} -> {nh}')
        print('04/06 unchanged', p, h)


def load_spots(k):
    spots = json.loads((ROOT / f'arc_v3/hotspots_palace_{k}_v3.json').read_text(encoding='utf-8'))
    notes = NOTE_UPDATES.get(k, {})
    for s in spots:
        s['cardPos'] = 'above'
        s['gapPx'] = 18
        if s['word'] in notes:
            s['propNote'] = notes[s['word']]
    return spots


def write_hotspots_and_compose():
    for k in KEYS_NEW:
        spots = load_spots(k)
        path = ROOT / f'hotspots/hotspots_palace_{k}.json'
        path.write_text(json.dumps(spots, ensure_ascii=False, indent=1), encoding='utf-8')
        bg = f'bg/palace_{k}_bg.png'
        compose(bg, spots, f'composite/palace_{k}_composite')
        with open(f'mapping/mapping_palace_{k}.csv', 'w', newline='', encoding='utf-8-sig') as fh:
            wr = csv.writer(fh)
            wr.writerow(['route_order', 'wordId', 'word', 'zh', 'prop', 'reasoning', 'xPct', 'yPct', 'cardPos'])
            for i, s in enumerate(spots, 1):
                note = s.get('propNote', '·').split('·', 1)
                wr.writerow([i, s['wordId'], s['word'], s['zh'], note[0],
                             note[1] if len(note) > 1 else '', s['xPct'], s['yPct'], s['cardPos']])
        preview(k, out=f'composite/palace_{k}_route_v3.jpg')
        shutil.copy(f'composite/palace_{k}_route_v3.jpg', f'composite/{k}_route_v3.jpg')
        print('route', k, '->', f'composite/{k}_route_v3.jpg')


def patch_js():
    js_path = ROOT / 'palace_scenes.js'
    txt = js_path.read_text(encoding='utf-8')
    m = re.search(r'window.PALACE_SCENES = (\{.*\});', txt, re.S)
    data = json.loads(m.group(1))
    for name, entry in data.items():
        no = entry['topicNo']
        key = f'{no:02d}'
        if key not in KEYS_NEW:
            continue
        spots = json.loads((ROOT / f'hotspots/hotspots_palace_{key}.json').read_text(encoding='utf-8'))
        hs = [{"id": s['wordId'], "word": s['word'], "ipa": s['ipa'], "zh": s['zh'],
               "x": s['xPct'], "y": s['yPct'], "gapPct": round(s['gapPx'] / H * 100, 2),
               "cardPos": s.get('cardPos', 'above'), "propNote": s['propNote']} for s in spots]
        loc = LOC_UPDATES.get(key, entry['scenes'][0]['location'])
        entry['hotspots'] = hs
        entry['bgImage'] = f'assets/scenes/palace_{key}_bg.webp'
        entry['aspectRatio'] = '16 / 9'
        entry['scenes'][0]['hotspots'] = hs
        entry['scenes'][0]['location'] = loc
        entry['scenes'][0]['bgImage'] = entry['bgImage']
        entry['scenes'][0]['aspectRatio'] = '16 / 9'
        print('patched js', key, 'n=', len(hs), 'loc=', loc)
    header = ("/* Memory-palace scenes: click a hotspot -> playClip(id). "
              "Hotspots are stored in word-directory / flashcard order; 连读 follows this order. */\n")
    out = header + "window.PALACE_SCENES = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n"
    js_path.write_text(out, encoding='utf-8')
    print('wrote', js_path)


def contact_sheets():
    f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 22, index=2)
    for kind, src_for, dest in [
        ('cards', lambda k: f'composite/palace_{k}_composite.jpg', 'contact_sheet_v3.jpg'),
        ('routes', lambda k: f'composite/palace_{k}_route_v3.jpg' if k in KEYS_NEW else f'composite/palace_{k}_route_v2.jpg',
         'contact_sheet_routes_v3.jpg'),
    ]:
        tw, th, cols, rows = 640, 360, 3, 2
        sheet = Image.new('RGB', (cols * tw + (cols + 1) * 12, rows * (th + 40) + 12), (245, 243, 238))
        d = ImageDraw.Draw(sheet)
        for i, key in enumerate(ALL):
            src = src_for(key)
            im = Image.open(src).resize((tw, th), Image.LANCZOS)
            x = 12 + (i % cols) * (tw + 12)
            y = 12 + (i // cols) * (th + 40)
            sheet.paste(im, (x, y + 34))
            t = TOPIC_BY_NO[int(key)]
            d.text((x, y + 2), f"{key} · {t['name']}", fill=(29, 36, 33), font=f)
        dest_path = ROOT / dest
        sheet.save(dest_path, quality=88)
        print('wrote', dest_path, dest_path.stat().st_size)


if __name__ == '__main__':
    install_bgs()
    write_hotspots_and_compose()
    patch_js()
    contact_sheets()
    print('BUILD_V3_OK')
