#!/usr/bin/env python3
"""Build memory-palace assets for topics 01–34.

Reads the delivered packs (background.jpg, review.jpg, spots.json) plus
_shared/american_ipa.json and _shared/topics.json. Writes:

  assets/scenes/palace_XX_review.webp   frozen picture (cards and red dots painted)
  assets/scenes/palace_XX_bg.webp       clean background for hide-cards
  assets/palace_scenes.js               labelDot, card.boxPx, objectAnchor hits

Topic 16 is palace_16a + palace_16b. Word order must match both the live
topic directory in index.html and topics.json. American IPA prefers
american_ipa.json, then the spot's own ipa. Existing audio files are only
checked, never written.

Usage: python3 scripts/build_palace_01_34.py /path/to/extracted/packs
"""
import json
import math
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CANVAS_W, CANVAS_H = 2560, 1440
WEBP_QUALITY = 88


def pct(px, total):
    return round(px / total * 100, 3)


def parse_live_groups(html):
    """First 34 topic directories, in catalog order, as (name, words)."""
    def grab(name):
        match = re.search(rf"var {name} = (\[.*?\]);\n", html)
        if not match:
            raise SystemExit(f"missing {name} in index.html")
        return json.loads(match.group(1))

    head = html.split("var WORD_GROUPS_6")[0]
    start = head.find('{ name: "代词 · 疑问词"')
    end = head.rfind('{ name: "日常用语 · 谢谢、再见"')
    rest = head[end:]
    last = re.search(r"\{ name: \"日常用语 · 谢谢、再见\".*?\]\s*\}", rest, re.S)
    if start < 0 or not last:
        raise SystemExit("could not locate topics 01–20 in index.html")
    chunk = head[start:end] + last.group(0)
    groups = []
    for found in re.finditer(r'name:\s*"([^"]+)"\s*,\s*words:\s*\[(.*?)\]\s*\}', chunk, re.S):
        words = re.findall(
            r'\[\s*"((?:\\.|[^"\\])*)"\s*,\s*"((?:\\.|[^"\\])*)"\s*,\s*"((?:\\.|[^"\\])*)"\s*,\s*"((?:\\.|[^"\\])*)"\s*\]',
            found.group(2),
        )
        groups.append((found.group(1), [list(w) for w in words]))
    if len(groups) != 20:
        raise SystemExit(f"expected 20 inline topics, got {len(groups)}")
    for number in range(6, 10):
        for group in grab(f"WORD_GROUPS_{number}"):
            groups.append((group["name"], group["words"]))
    selected = groups[:34]
    if len(selected) != 34:
        raise SystemExit(f"expected 34 topics, got {len(selected)}")
    if selected[0][0] != "代词 · 疑问词" or selected[33][0] != "在线学习 · 课堂工具":
        raise SystemExit(f"unexpected topic ends: {selected[0][0]} … {selected[33][0]}")
    return selected


def spot_dirs(pack, topic_no):
    if topic_no == 16:
        return [pack / "16" / "part1", pack / "16" / "part2"]
    return [pack / f"{topic_no:02d}"]


def scene_id(topic_no, part_index, part_count):
    if topic_no == 16:
        return "palace_16a" if part_index == 0 else "palace_16b"
    return f"palace_{topic_no:02d}"


def object_radii(spots):
    points = [(s["objectAnchor"]["xPx"], s["objectAnchor"]["yPx"]) for s in spots]
    radii = []
    for index, (x, y) in enumerate(points):
        nearest = min(
            (math.hypot(x - ox, y - oy) for j, (ox, oy) in enumerate(points) if j != index),
            default=200,
        )
        # Stay under half the gap to the nearest other object so two hits do not overlap.
        radii.append(min(120.0, nearest * 0.46))
    return radii


def hotspot(spot, radius, ipa):
    box = spot["card"]["boxPx"]
    x0, y0, x1, y1 = box
    anchor = spot["objectAnchor"]
    dot = spot["labelDot"]
    return {
        "id": spot["wordId"],
        "word": spot["word"],
        "ipa": ipa,
        "zh": spot["zh"],
        "x": pct(dot["xPx"], CANVAS_W),
        "y": pct(dot["yPx"], CANVAS_H),
        "card": {
            "x": pct(x0, CANVAS_W),
            "y": pct(y0, CANVAS_H),
            "w": pct(x1 - x0, CANVAS_W),
            "h": pct(y1 - y0, CANVAS_H),
        },
        "object": {
            "x": pct(anchor["xPx"], CANVAS_W),
            "y": pct(anchor["yPx"], CANVAS_H),
            "w": pct(radius * 2, CANVAS_W),
            "h": pct(radius * 2, CANVAS_H),
        },
        "propNote": spot.get("propNote") or anchor.get("note") or "",
    }


def convert_image(src, dest):
    with Image.open(src) as image:
        if image.size != (CANVAS_W, CANVAS_H):
            raise SystemExit(f"{src} is {image.size}, expected {CANVAS_W}x{CANVAS_H}")
        if image.mode != "RGB":
            image = image.convert("RGB")
        dest.parent.mkdir(parents=True, exist_ok=True)
        image.save(dest, "WEBP", quality=WEBP_QUALITY, method=6)
    return dest.stat().st_size


def main():
    pack = Path(sys.argv[1]).resolve()
    if not (pack / "_shared" / "american_ipa.json").is_file():
        raise SystemExit(f"missing american_ipa.json under {pack}")
    american = json.loads((pack / "_shared" / "american_ipa.json").read_text(encoding="utf-8"))
    topics = json.loads((pack / "_shared" / "topics.json").read_text(encoding="utf-8"))
    topics_by_no = {item["no"]: item for item in topics}
    live = parse_live_groups((ROOT / "index.html").read_text(encoding="utf-8"))
    scenes_dir = ROOT / "assets" / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    catalog = {}
    jobs = []
    missing_audio = []
    missing_ipa = []
    ipa_diff = []
    order_errors = []

    for index, (name, words) in enumerate(live, start=1):
        live_ids = [word[3] for word in words]
        topic_ids = [word[3] for word in topics_by_no[index]["words"]]
        if topic_ids != live_ids:
            order_errors.append(f"topic {index} topics.json ids differ from index.html")
        parts = []
        for part_index, directory in enumerate(spot_dirs(pack, index)):
            spots_path = directory / "spots.json"
            data = json.loads(spots_path.read_text(encoding="utf-8"))
            canvas = data.get("canvas") or {}
            if canvas.get("width") != CANVAS_W or canvas.get("height") != CANVAS_H:
                raise SystemExit(f"{spots_path} canvas is {canvas}")
            spots = data["spots"]
            radii = object_radii(spots)
            hotspots = []
            for spot, radius in zip(spots, radii):
                word = spot["word"]
                ipa = american.get(word)
                if ipa is None:
                    missing_ipa.append(f"{index}:{word}")
                    ipa = spot.get("ipa") or ""
                elif ipa != spot.get("ipa"):
                    ipa_diff.append((index, word, spot.get("ipa"), ipa))
                audio = ROOT / "assets" / "audio" / f"{spot['wordId']}.mp3"
                if not audio.is_file() or audio.stat().st_size < 500:
                    missing_audio.append(spot["wordId"])
                hotspots.append(hotspot(spot, radius, ipa))
            sid = scene_id(index, part_index, len(spot_dirs(pack, index)))
            review = scenes_dir / f"{sid}_review.webp"
            background = scenes_dir / f"{sid}_bg.webp"
            jobs.append((directory / "review.jpg", review))
            jobs.append((directory / "background.jpg", background))
            first, last = hotspots[0]["word"], hotspots[-1]["word"]
            parts.append({
                "id": sid,
                "location": f"{first} → {last}",
                "bgImage": f"assets/scenes/{background.name}",
                "reviewImage": f"assets/scenes/{review.name}",
                "aspectRatio": "16 / 9",
                "hotspots": hotspots,
            })
        spot_ids = [h["id"] for part in parts for h in part["hotspots"]]
        if spot_ids != live_ids:
            order_errors.append(
                f"topic {index} {name}: spots {spot_ids[:3]}…{spot_ids[-1:]} != directory {live_ids[:3]}…{live_ids[-1:]}"
            )
        catalog[name] = {"topicNo": index, "scenes": parts}

    if order_errors or missing_audio:
        for line in order_errors:
            print("ORDER", line)
        for word_id in missing_audio:
            print("AUDIO", word_id)
        raise SystemExit(f"{len(order_errors)} order errors, {len(missing_audio)} missing audio")

    sizes = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(convert_image, src, dest) for src, dest in jobs]
        for future in as_completed(futures):
            sizes.append(future.result())

    # Drop scene images that this catalog no longer names.
    keep = set()
    for topic in catalog.values():
        for scene in topic["scenes"]:
            keep.add(Path(scene["bgImage"]).name)
            keep.add(Path(scene["reviewImage"]).name)
    for old in scenes_dir.glob("palace_*.webp"):
        if old.name not in keep:
            old.unlink()

    payload = json.dumps(catalog, ensure_ascii=False, indent=1)
    header = (
        "/* Memory-palace scenes for topics 01–34 (35 pictures; topic 16 is 16a + 16b).\n"
        "   reviewImage is the frozen picture. bgImage is the clean plate for 隐藏词卡.\n"
        "   x/y is labelDot (percent of 2560×1440). card is boxPx. object is objectAnchor\n"
        "   plus a hit size that does not reach the next object. 连读 follows this array,\n"
        "   which is the topic directory order. American IPA prefers american_ipa.json.\n"
        "   Generated by scripts/build_palace_01_34.py. Do not hand-edit coordinates. */\n"
    )
    (ROOT / "assets" / "palace_scenes.js").write_text(
        header + "window.PALACE_SCENES = " + payload + ";\n",
        encoding="utf-8",
    )
    images = sum(len(topic["scenes"]) for topic in catalog.values())
    words = sum(len(scene["hotspots"]) for topic in catalog.values() for scene in topic["scenes"])
    too_big = [n for n in sizes if n > 4 * 1024 * 1024]
    print(
        f"topics {len(catalog)} images {images} words {words} "
        f"webp {min(sizes)}–{max(sizes)} bytes quality {WEBP_QUALITY}"
    )
    print(f"ipa missing {len(missing_ipa)} ipa differs from spots {len(ipa_diff)}")
    for row in ipa_diff[:30]:
        print(" IPA", row)
    if missing_ipa:
        print(" MISSING IPA", missing_ipa[:20])
    if too_big:
        raise SystemExit(f"{len(too_big)} webp files exceed the 4MB Android asset cap")


if __name__ == "__main__":
    main()
