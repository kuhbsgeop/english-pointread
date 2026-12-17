#!/usr/bin/env python3
"""Install confirmed memory-palace review images and build the gallery catalog.

Reads a pack produced for this release (manifest.json, <id>/review.webp,
<id>/spots.json). Copies review.webp into assets/scenes using the names the
app already uses (palace_01_review.webp, palace_16a_review.webp, …). Writes
assets/palace_gallery.js in official topic order and skips ids listed in
manifest.excluded_unconfirmed. Refreshes hotspot boxes in palace_scenes.js
for topics 01–34 so the existing topic-directory viewer stays aligned with
the new printed cards. Does not invent images and does not touch topics 48+.

Usage: python3 scripts/build_palace_gallery.py /path/to/unpacked-pack
"""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CANVAS = (2560, 1440)
EXCLUDED = {"43-1", "43-2", "45-1", "45-2", "46-2", "47-1"}


def load_builder():
    path = ROOT / "scripts" / "build_palace_01_34.py"
    spec = importlib.util.spec_from_file_location("build_palace_01_34", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def official_topics():
    """Topic directories in the same order TOPIC_RECORDS is built, through 47."""
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    builder = load_builder()
    topics = [(name, words) for name, words in builder.parse_live_groups(html)]
    # parse_live_groups stops at 34. Continue with the rest of batches 9–10,
    # which that helper already parsed internally only up to index 34.
    # Re-read groups 6–10 fully, then append IELTS groups. The first 34 of
    # (inline 20 + groups 6–10) must match parse_live_groups.
    import re

    def grab(name):
        match = re.search(rf"var {name} = (\[.*?\]);\n", html)
        if not match:
            raise SystemExit(f"missing {name}")
        return json.loads(match.group(1))

    inline_names = [name for name, _ in topics]
    # Rebuild from scratch so topics 35+ keep going past the 34-topic helper.
    head = html.split("var WORD_GROUPS_6")[0]
    start = head.find('{ name: "代词 · 疑问词"')
    end = head.rfind('{ name: "日常用语 · 谢谢、再见"')
    rest = head[end:]
    last = re.search(r"\{ name: \"日常用语 · 谢谢、再见\".*?\]\s*\}", rest, re.S)
    chunk = head[start:end] + last.group(0)
    groups = []
    for found in re.finditer(r'name:\s*"([^"]+)"\s*,\s*words:\s*\[(.*?)\]\s*\}', chunk, re.S):
        words = re.findall(
            r'\[\s*"((?:\\.|[^"\\])*)"\s*,\s*"((?:\\.|[^"\\])*)"\s*,\s*"((?:\\.|[^"\\])*)"\s*,\s*"((?:\\.|[^"\\])*)"\s*\]',
            found.group(2),
        )
        groups.append((found.group(1), [list(word) for word in words]))
    if len(groups) != 20:
        raise SystemExit(f"expected 20 inline topics, got {len(groups)}")
    for number in range(6, 11):
        for group in grab(f"WORD_GROUPS_{number}"):
            groups.append((group["name"], group["words"]))
    if [name for name, _ in groups[:34]] != inline_names:
        raise SystemExit("topics 1–34 drifted from parse_live_groups")
    raw = (ROOT / "assets" / "ielts45.js").read_text(encoding="utf-8")
    payload = raw[raw.index("{") : raw.rindex("}") + 1]
    ielts = json.loads(payload)
    for group in ielts["groups"]:
        groups.append((group["name"], group["words"]))
    if len(groups) < 47:
        raise SystemExit(f"only {len(groups)} official topics before vocab 60")
    return groups


def parse_id(image_id):
    if "-" in image_id:
        topic_s, part_s = image_id.split("-", 1)
        return int(topic_s), int(part_s)
    return int(image_id), 1


def review_filename(image_id):
    topic_no, part = parse_id(image_id)
    if "-" in image_id:
        letter = {1: "a", 2: "b"}.get(part)
        if not letter:
            raise SystemExit(f"unsupported part in {image_id}")
        return f"palace_{topic_no:02d}{letter}_review.webp"
    return f"palace_{topic_no:02d}_review.webp"


def scene_id_for(image_id):
    return review_filename(image_id)[: -len("_review.webp")]


def card_hit(spot, builder):
    box = spot["card"]["boxPx"]
    x0, y0, x1, y1 = box
    dot = spot.get("labelDot") or {}
    return {
        "id": spot["wordId"],
        "x": builder.pct(x0, CANVAS[0]),
        "y": builder.pct(y0, CANVAS[1]),
        "w": builder.pct(x1 - x0, CANVAS[0]),
        "h": builder.pct(y1 - y0, CANVAS[1]),
        "dx": round(dot.get("xPct", builder.pct((x0 + x1) / 2, CANVAS[0])), 3),
        "dy": round(dot.get("yPct", builder.pct(y1, CANVAS[1])), 3),
    }


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: build_palace_gallery.py PACK_DIR")
    pack = Path(sys.argv[1]).resolve()
    manifest = json.loads((pack / "manifest.json").read_text(encoding="utf-8"))
    excluded = set(manifest.get("excluded_unconfirmed") or [])
    if excluded != EXCLUDED:
        raise SystemExit(f"unexpected excluded ids: {sorted(excluded)}")
    images = manifest["images"]
    if len(images) != 49:
        raise SystemExit(f"expected 49 confirmed images, got {len(images)}")
    ids = [item["id"] for item in images]
    if len(set(ids)) != 49:
        raise SystemExit("duplicate image ids")
    if excluded & set(ids):
        raise SystemExit(f"excluded ids are present: {excluded & set(ids)}")

    topics = official_topics()
    builder = load_builder()
    by_id = {item["id"]: item for item in images}
    ordered = sorted(by_id, key=lambda image_id: parse_id(image_id))
    scenes_dir = ROOT / "assets" / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    gallery = []
    spots_by_scene = {}
    covered = {}
    for image_id in ordered:
        topic_no, part = parse_id(image_id)
        if topic_no < 1 or topic_no > 47:
            raise SystemExit(f"{image_id} is outside topics 01–47")
        item = by_id[image_id]
        src = pack / item["review_webp"]
        with Image.open(src) as image:
            if image.size != CANVAS:
                raise SystemExit(f"{src} is {image.size}, expected {CANVAS}")
        dest_name = review_filename(image_id)
        dest = scenes_dir / dest_name
        shutil.copyfile(src, dest)
        spots = json.loads((pack / item["spots"]).read_text(encoding="utf-8"))
        canvas = spots.get("canvas") or {}
        if (canvas.get("width"), canvas.get("height")) != CANVAS:
            raise SystemExit(f"{image_id} spots canvas is {canvas}")
        name, words = topics[topic_no - 1]
        official_ids = [word[3] for word in words]
        spot_ids = [spot["wordId"] for spot in spots["spots"]]
        unknown = [word_id for word_id in spot_ids if word_id not in official_ids]
        if unknown:
            raise SystemExit(f"{image_id} {name}: spots not in official topic: {unknown[:8]}")
        # Official word order, restricted to the words printed on this image.
        ordered_ids = [word_id for word_id in official_ids if word_id in set(spot_ids)]
        if len(ordered_ids) != len(spot_ids):
            raise SystemExit(f"{image_id} duplicate or missing spot ids")
        radii = builder.object_radii(spots["spots"])
        spots_by_scene[scene_id_for(image_id)] = (spots["spots"], radii)
        covered.setdefault(topic_no, set()).update(spot_ids)
        siblings = [other for other in ordered if parse_id(other)[0] == topic_no]
        gallery.append({
            "id": image_id,
            "topicNo": topic_no,
            "part": part,
            "parts": len(siblings),
            "image": f"assets/scenes/{dest_name}",
            "wordIds": ordered_ids,
            "hits": [card_hit(spot, builder) for spot in spots["spots"]],
        })

    for topic_no, have in covered.items():
        official_ids = [word[3] for word in topics[topic_no - 1][1]]
        missing_parts = [image_id for image_id in excluded if parse_id(image_id)[0] == topic_no]
        if not missing_parts and set(have) != set(official_ids):
            missing = [word_id for word_id in official_ids if word_id not in have]
            extra = [word_id for word_id in have if word_id not in official_ids]
            raise SystemExit(f"topic {topic_no} images do not cover the word list: missing {missing[:6]} extra {extra[:6]}")

    gallery_path = ROOT / "assets" / "palace_gallery.js"
    header = (
        "/* Memory-palace gallery for the bottom 「记忆宫殿」 module.\n"
        "   49 confirmed review.webp pictures in official topic order.\n"
        "   Skipped unconfirmed images: 43-1, 43-2, 45-1, 45-2, 46-2, 47-1.\n"
        "   wordIds are official topic word ids in official word order,\n"
        "   limited to the words printed on that picture.\n"
        "   hits.x/y/w/h is the printed card. dx/dy is the label dot under it.\n"
        "   Generated by scripts/build_palace_gallery.py. Do not hand-edit. */\n"
    )
    gallery_path.write_text(
        header + "window.PALACE_GALLERY = " + json.dumps(gallery, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )

    scenes_path = ROOT / "assets" / "palace_scenes.js"
    raw = scenes_path.read_text(encoding="utf-8")
    data = json.loads(raw[raw.index("{") : raw.rindex("}") + 1])
    changed_scenes = []
    for topic in data.values():
        for scene in topic["scenes"]:
            packed = spots_by_scene.get(scene["id"])
            if not packed:
                continue
            spot_list, radii = packed
            old_ipa = {hot["id"]: hot.get("ipa") or "" for hot in scene["hotspots"]}
            new_hotspots = []
            for spot, radius in zip(spot_list, radii):
                ipa = old_ipa.get(spot["wordId"]) or spot.get("ipa") or ""
                new_hotspots.append(builder.hotspot(spot, radius, ipa))
            if new_hotspots != scene["hotspots"]:
                scene["hotspots"] = new_hotspots
                changed_scenes.append(scene["id"])
    if changed_scenes:
        comment = (
            "/* Memory-palace scenes for topics 01–34 (35 pictures; topic 16 is 16a + 16b).\n"
            "   reviewImage is the frozen picture. bgImage is the clean plate for 隐藏词卡.\n"
            "   x/y is labelDot (percent of 2560×1440). card is boxPx. object is objectAnchor\n"
            "   plus a hit size that does not reach the next object. 连读 follows this array,\n"
            "   which is the topic directory order. American IPA prefers the previous catalog\n"
            "   value, then the spot ipa. Review pictures refreshed by\n"
            "   scripts/build_palace_gallery.py from the confirmed 2026-12-06 pack.\n"
            "   Do not hand-edit coordinates. */\n"
        )
        scenes_path.write_text(
            comment + "window.PALACE_SCENES = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
            encoding="utf-8",
        )
    print(f"gallery {len(gallery)} images, palace_scenes hotspots updated: {changed_scenes or 'none'}")
    print("order:", " ".join(item["id"] for item in gallery))


if __name__ == "__main__":
    main()
