#!/usr/bin/env python3
"""把已截好的首页截图拼成联络表（contact sheet），便于逐张人工过目。

用法:
    python3 -I tools/sheet.py sites.json _state/shots.json _raw _state/sheets

每张联络表 6 列 × 5 行，每格标上序号与域名；同时按序号打印站点清单。
截图只是图片数据，这里仅用图像库读取像素。
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

COLS, ROWS = 6, 5
TILE_W, TILE_H = 320, 200
LABEL_H = 24
PER_SHEET = COLS * ROWS


def font(size):
    for candidate in ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    sites_path, shots_path, raw_dir, out_dir = sys.argv[1:]
    sites = json.loads(Path(sites_path).read_text(encoding="utf-8"))
    shots = json.loads(Path(shots_path).read_text(encoding="utf-8"))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("sheet-*.jpg"):
        old.unlink()

    ok = [(site, shots[site["网址"]]) for site in sites if shots.get(site["网址"], {}).get("status") == "ok"]
    label = font(15)
    index_lines = []
    for start in range(0, len(ok), PER_SHEET):
        chunk = ok[start:start + PER_SHEET]
        sheet = Image.new("RGB", (COLS * TILE_W, ROWS * (TILE_H + LABEL_H)), "white")
        draw = ImageDraw.Draw(sheet)
        for offset, (site, shot) in enumerate(chunk):
            number = start + offset + 1
            column, row = offset % COLS, offset // COLS
            left, top = column * TILE_W, row * (TILE_H + LABEL_H)
            with Image.open(Path(raw_dir) / shot["file"]) as source:
                sheet.paste(source.convert("RGB").resize((TILE_W, TILE_H), Image.LANCZOS), (left, top))
            host = site["网址"].split("/")[2].replace("www.", "")
            draw.rectangle([left, top + TILE_H, left + TILE_W, top + TILE_H + LABEL_H], fill="#222")
            draw.text((left + 6, top + TILE_H + 4), f"{number} {host[:34]}", fill="white", font=label)
            index_lines.append(f"{number}\t{site['名称']}\t{site['网址']}")
        path = out / f"sheet-{start // PER_SHEET + 1:02d}.jpg"
        sheet.save(path, "JPEG", quality=80)
        print(path)
    print(f"{len(ok)} screenshots in {(len(ok) + PER_SHEET - 1) // PER_SHEET} sheets")
    (out / "index.tsv").write_text("\n".join(index_lines), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
