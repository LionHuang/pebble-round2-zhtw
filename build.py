"""Build a Pebble Round 2 language pack from the licensed Noto CJK TC outlines."""

import argparse
from collections import defaultdict
from functools import lru_cache
import gettext
import hashlib
from io import BytesIO
import json
from pathlib import Path
import statistics
import struct
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

from pbpack import ResourcePack
from stm32_crc import crc32


HERE = Path(__file__).resolve().parent
FONT_SHA256 = "dce08bd4fd91aa8aa76ed8fea4b694c2dfb8550f67871e326843212ddbeb88b4"
WILDCARD = 0x25AF
BUCKETS = 255
SIZES = (14, 18, 22, 24)
BASELINES = (14, 19, 24, 30)
ADVANCES = (14, 17, 22, 24)
SLOT_SIZES = (0, 0, 1, 1, 2, 2, 3, 3, 3, 3)


def is_han(cp):
    return 0x3400 <= cp <= 0x9FFF or cp == 0xFA11


@lru_cache(maxsize=None)
def face(font, size):
    return ImageFont.truetype(str(font), size, layout_engine=ImageFont.Layout.BASIC)


def render(font, cp, size):
    mask, (x, y) = face(font, size).getmask2(chr(cp), mode="1", anchor="ls")
    image = Image.frombytes("L", mask.size, bytes(mask))
    box = image.getbbox()
    if box is None:
        return image, x, y
    return image.crop(box), x + box[0], y + box[1]


def glyph_payload(image, x, y, advance):
    width, height = image.size
    pixels = bytearray(4 * ((width * height + 31) // 32))
    for i, value in enumerate(image.tobytes()):
        if value:
            pixels[i // 8] |= 1 << (i % 8)
    return struct.pack("<BBbbb", width, height, x, y, advance) + pixels


def make_glyph(font, cp, index, missing):
    size, baseline, advance = SIZES[index], BASELINES[index], ADVANCES[index]
    if cp == WILDCARD:
        # Pebble uses this code point for missing characters. Draw a simple
        # rectangle here since Noto Sans CJK TC has no U+25AF outline.
        image = Image.new("L", (size // 2, size * 3 // 4))
        ImageDraw.Draw(image).rectangle((0, 0, image.width - 1, image.height - 1), outline=255)
        return glyph_payload(image, 1, baseline - image.height, image.width + 2)

    image, x, y = render(font, cp, size)
    if image.size == missing.size and image.tobytes() == missing.tobytes():
        raise ValueError(f"Noto is missing U+{cp:04X}")
    if cp in (0x20, 0x3000):
        width = size // 4 if cp == 0x20 else advance
        return glyph_payload(Image.new("L", (1, 0)), 0, baseline, width)
    if image.getbbox() is None:
        raise ValueError(f"Blank glyph for U+{cp:04X}")

    if size == 22 and is_han(cp) and image.height < 22:
        larger, _, larger_y = render(font, cp, 23)
        if image.height < larger.height <= 22 and larger.width <= 21:
            image, y = larger, larger_y + 1
    if is_han(cp) or 0x3041 <= cp <= 0x30FA:
        x = max(0, (advance - image.width) // 2)
        width = max(advance, image.width + (size == 22))
    else:
        natural_width = round(face(font, size).getlength(chr(cp)))
        width = max(image.width + max(x, 0), natural_width)
    return glyph_payload(image, x, max(0, baseline + y), width)


def make_font(font, codepoints, index):
    missing = render(font, 0xFFFF, SIZES[index])[0]
    buckets = defaultdict(list)
    bitmap_data = bytearray(4)
    offsets = {}
    han_heights = []
    for cp in codepoints:
        glyph = make_glyph(font, cp, index, missing)
        if glyph not in offsets:
            offsets[glyph] = len(bitmap_data)
            bitmap_data.extend(glyph)
        buckets[cp % BUCKETS].append((cp, offsets[glyph]))
        if is_han(cp):
            han_heights.append(glyph[1])

    bucket_index = bytearray()
    glyph_index = bytearray()
    for bucket in range(BUCKETS):
        entries = buckets[bucket]
        bucket_index.extend(struct.pack("<BBH", bucket, len(entries), len(glyph_index)))
        for cp, offset in entries:
            glyph_index.extend(struct.pack("<HI", cp, offset))
    header = struct.pack("<BBHHBB", 2, ADVANCES[index], len(codepoints), WILDCARD, BUCKETS, 2)
    return header + bucket_index + glyph_index + bitmap_data, statistics.mean(han_heights)


def pack_resources(resources):
    pack = ResourcePack(is_system=False)
    pack.timestamp = 0
    for resource in resources:
        pack.add_resource(resource)
    stream = BytesIO()
    pack.serialize(stream)
    result = stream.getvalue()
    decoded = ResourcePack.deserialize(BytesIO(result), is_system=False)
    if decoded.crc != decoded.get_content_crc() or [
        decoded.contents[entry.content_index] for entry in decoded.table_entries
    ] != resources:
        raise ValueError("Resource pack failed round-trip verification")
    return result, decoded.crc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", type=Path, required=True)
    parser.add_argument("--msgfmt", default="msgfmt")
    parser.add_argument("--output", type=Path, default=HERE / "pebble_round2_zhtw_v16_noto.pbl")
    args = parser.parse_args()
    font = args.font.resolve()
    if hashlib.sha256(font.read_bytes()).hexdigest() != FONT_SHA256:
        raise ValueError("Expected Noto Sans CJK TC Regular 2.004")

    codepoints = [int(line, 16) for line in (HERE / "codepoints.txt").read_text().splitlines()]
    if codepoints != sorted(set(codepoints)) or len(codepoints) != 10374 or WILDCARD not in codepoints:
        raise ValueError("Unexpected character repertoire")
    with TemporaryDirectory(dir=HERE) as tmp:
        mo = Path(tmp) / "zh_TW.mo"
        subprocess.run([args.msgfmt, "--check", "-o", str(mo), str(HERE / "zh_TW.po")], check=True)
        catalog = mo.read_bytes()
    translations = gettext.GNUTranslations(BytesIO(catalog))
    catalog_strings = {key: val for key, val in translations._catalog.items() if key}
    if len(catalog_strings) != 972 or any(
        translations.gettext(key) != value
        for key, value in {"h": "H", "min": "M", "TYPICAL %s": "週%s平均"}.items()
    ):
        raise ValueError("Unexpected UI catalog or sleep fix")
    uncovered = {ord(c) for text in catalog_strings.values() for c in text if ord(c) > 127} - set(codepoints)
    if uncovered:
        raise ValueError("Missing UI characters: " + repr("".join(map(chr, sorted(uncovered)))))

    fonts, heights = zip(*(make_font(font, codepoints, i) for i in range(len(SIZES))))
    resources = [catalog, *(fonts[i] for i in SLOT_SIZES), *([b""] * 19)]
    pack, resource_crc = pack_resources(resources)
    args.output.write_bytes(pack)
    report = {
        "version": 16,
        "bytes": len(pack),
        "sha256": hashlib.sha256(pack).hexdigest(),
        "resource_crc": f"{resource_crc:08x}",
        "transfer_crc": crc32(pack),
        "glyphs_per_font": len(codepoints),
        "han_height_px": dict(zip(SIZES, heights)),
        "translations": len(catalog_strings),
    }
    args.output.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
