#!/usr/bin/env python3
"""标出可疑的截图：近乎单色（空白页 / 加载中）、疑似人机验证页。

用法:
    python3 -I tools/flag.py sites.json _state/shots.json _raw

判据: 把截图缩到 160×100 后，占比最高的颜色（按 16 级量化）超过 96% 即视为近乎单色。
截图只是图片数据，这里仅用图像库读取像素。
"""
import json
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

UNIFORM = 0.96
CHALLENGE = ("confirm you are human", "verify you are human", "security check", "just a moment", "human verification")


def uniform_ratio(image):
    small = image.convert("RGB").resize((160, 100), Image.BOX)
    data = small.tobytes()
    # 每个通道压成高 4 位后合并成一个颜色桶，相近的白色不会被算成很多种颜色
    buckets = Counter((red >> 4) << 8 | (green >> 4) << 4 | (blue >> 4) for red, green, blue in zip(data[0::3], data[1::3], data[2::3]))
    return buckets.most_common(1)[0][1] / (160 * 100)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    sites_path, shots_path, raw_dir = sys.argv[1:]
    sites = json.loads(Path(sites_path).read_text(encoding="utf-8"))
    shots = json.loads(Path(shots_path).read_text(encoding="utf-8"))
    rows = []
    for site in sites:
        shot = shots.get(site["网址"]) or {}
        if shot.get("status") != "ok":
            continue
        with Image.open(Path(raw_dir) / shot["file"]) as source:
            ratio = uniform_ratio(source)
        title = (shot.get("title") or "").lower()
        rows.append((ratio, "challenge" if any(word in title for word in CHALLENGE) else "", site, shot))
    rows.sort(key=lambda row: -row[0])
    flagged = [row for row in rows if row[0] >= UNIFORM or row[1]]
    print(f"{len(rows)} ok screenshots, {len(flagged)} suspicious (uniform >= {UNIFORM} or challenge title)")
    for ratio, reason, site, shot in flagged:
        print(f"{ratio:6.1%} {reason:9s} {site['名称']}\t{site['网址']}\t{(shot.get('title') or '')[:60]}")


if __name__ == "__main__":
    sys.exit(main())
