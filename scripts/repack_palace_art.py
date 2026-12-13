#!/usr/bin/env python3
"""Refresh published palace art from complete scene folders under 记忆宫殿图."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

from build_palace_gallery import (
    ROOT, CANVAS, card_hit, load_builder, official_topics, parse_id, review_filename,
)


def read_catalog(path, marker):
    raw = path.read_text(encoding="utf-8")
    header, body = raw.split(marker + " = ", 1)
    return header, json.loads(body.rstrip().removesuffix(";"))


def write_catalog(path, header, marker, data):
    path.write_text(
        header + marker + " = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )


def read_spots(folder, words, builder):
    source = json.loads((folder / "spots.json").read_text(encoding="utf-8"))
    if not isinstance(source, list):
        if (source["canvas"]["width"], source["canvas"]["height"]) != CANVAS:
            raise ValueError(f"{folder}: unexpected canvas")
        spots = source["spots"]
        if "boxPx" not in spots[0]["card"]:
            # The delivery recorded the card scale and dot, but omitted the
            # box width. Measure the cream card fill just above the dot.
            with Image.open(folder / "review.jpg") as review:
                for spot in spots:
                    x, y = (spot["labelDot"][axis] for axis in ("xPx", "yPx"))
                    left = right = x
                    while left > x - 125 and min(review.getpixel((left - 1, y - 22))) >= 228:
                        left -= 1
                    while right < x + 125 and min(review.getpixel((right + 1, y - 22))) >= 228:
                        right += 1
                    if not 50 <= right - left <= 120:
                        raise ValueError(f"{folder}: ambiguous card width for {spot['word']}")
                    height = 127.2 * spot["card"]["scale"]
                    spot["card"]["boxPx"] = [left - 4, y - 16 - height, right + 4, y - 16]
        return spots

    # Two delivery folders store card boxes as flat rows. One keeps the
    # measured boxes in items.json and the recorded dot coordinates in spots.json.
    boxes = {row["word"]: row["box"] for row in json.loads(
        (folder / "items.json").read_text(encoding="utf-8")
    )} if "box" not in source[0] else {}
    spots = []
    for row in source:
        x0, _, x1, y1 = box = row["box"] if "box" in row else boxes[row["word"]]
        dx = row.get("lx", (x0 + x1) / 2)
        dy = row.get("ly", y1 + 16)
        spots.append({
            "word": row["word"], "wordId": words[row["word"]][3],
            "card": {"boxPx": box},
            "labelDot": {"xPct": builder.pct(dx, CANVAS[0]), "yPct": builder.pct(dy, CANVAS[1])},
        })
    return spots


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("ids", nargs="+", help="Scene IDs, for example 03 48-1 48-2")
    args = parser.parse_args()

    builder = load_builder()
    topics = official_topics()
    _, expansion = read_catalog(ROOT / "assets/vocab60.js", "window.VOCAB60")
    for group in expansion["groups"]:
        if group["no"] != len(topics) + 1:
            raise ValueError(f"Unexpected topic number {group['no']}")
        topics.append((group["name"], group["words"]))

    gallery_path = ROOT / "assets/palace_gallery.js"
    scenes_path = ROOT / "assets/palace_scenes.js"
    _, entries = read_catalog(gallery_path, "window.PALACE_GALLERY")
    scene_header, scenes = read_catalog(scenes_path, "window.PALACE_SCENES")
    gallery = {entry["id"]: entry for entry in entries}
    image_jobs = []
    changed_topics = set()
    for image_id in sorted(set(args.ids), key=parse_id):
        number, part = parse_id(image_id)
        name, official = topics[number - 1]
        words = {word[0]: word for word in official}
        word_ids = {word[3]: word for word in official}
        folder = args.source / image_id
        if not folder.is_dir():
            folder = args.source / f"{number:02d}" / image_id
        spots = read_spots(folder, words, builder)
        ids = {spot["wordId"] for spot in spots}
        if len(ids) != len(spots):
            raise ValueError(f"{image_id}: duplicate word IDs")
        hits = []
        for spot in spots:
            word_id = spot["wordId"]
            if word_id not in word_ids or spot["word"].casefold() != word_ids[word_id][0].casefold():
                raise ValueError(f"{image_id}: unexpected word/ID {spot['word']!r}/{word_id}")
            x0, y0, x1, y1 = spot["card"]["boxPx"]
            clipped = [max(0, x0), max(0, y0), min(CANVAS[0], x1), min(CANVAS[1], y1)]
            if clipped[0] >= clipped[2] or clipped[1] >= clipped[3]:
                raise ValueError(f"{image_id}/{word_id}: card outside image")
            hit = card_hit({**spot, "card": {"boxPx": clipped}}, builder)
            if not (0 <= hit["dx"] <= 100 and 0 <= hit["dy"] <= 100):
                raise ValueError(f"{image_id}/{word_id}: label dot outside image")
            hits.append(hit)

        image = f"assets/scenes/{review_filename(image_id)}"
        gallery[image_id] = {
            "id": image_id, "topicNo": number, "part": part, "parts": 1,
            "image": image, "wordIds": [word[3] for word in official if word[3] in ids],
            "hits": hits,
        }
        changed_topics.add(number)
        image_jobs.append((folder / "review.jpg", ROOT / image))
        for scene in scenes.get(name, {}).get("scenes", []):
            if scene["reviewImage"] != image:
                continue
            old_ipa = {hot["id"]: hot["ipa"] for hot in scene["hotspots"]}
            radii = builder.object_radii(spots)
            by_id = {
                spot["wordId"]: builder.hotspot(spot, radius, old_ipa.get(spot["wordId"]) or word_ids[spot["wordId"]][1])
                for spot, radius in zip(spots, radii)
            }
            scene["hotspots"] = [by_id[word[3]] for word in official if word[3] in by_id]
            image_jobs.append((folder / "background.jpg", ROOT / scene["bgImage"]))

    for number in changed_topics:
        parts = [entry for entry in gallery.values() if entry["topicNo"] == number]
        ids = [word_id for part in parts for word_id in part["wordIds"]]
        expected = {word[3] for word in topics[number - 1][1]}
        if len(ids) != len(set(ids)) or set(ids) != expected:
            raise ValueError(f"Topic {number}: duplicate or missing words {sorted(expected - set(ids))}")
        for part in parts:
            part["parts"] = len(parts)

    entries = sorted(gallery.values(), key=lambda entry: parse_id(entry["id"]))
    with ThreadPoolExecutor(max_workers=4) as executor:
        list(executor.map(lambda pair: builder.convert_image(*pair), image_jobs))
    write_catalog(
        gallery_path,
        "/* Memory-palace gallery in official topic order.\n"
        "   wordIds use official word order. hits are card boxes and label dots in percent.\n"
        "   Generated by scripts/repack_palace_art.py. Do not hand-edit. */\n",
        "window.PALACE_GALLERY", entries,
    )
    write_catalog(scenes_path, scene_header, "window.PALACE_SCENES", scenes)
    print(f"{len(entries)} scenes, {sum(len(entry['hits']) for entry in entries)} hotspots")


if __name__ == "__main__":
    main()
