#!/usr/bin/env python3
"""从多轮截图结果里为每个站点挑一张可用的，汇总成最终状态。

用法:
    python3 -I tools/pick.py sites.json _state/shots.json _raw-final _state/shots-v2.json=_raw2 _state/shots-v1.json=_raw:strict

按给出的先后顺序取第一张可用的，并把原图复制到输出目录；前一轮失败的站点留用后一轮的结果。
带 :strict 的一轮是旧版脚本产出的，成功记录里混有空白页和验证页，要额外做像素筛查（近乎单色的不要）；
新版脚本自己会把这类页面记为失败。汇总后的状态供 build_site.py 使用。
截图只是图片数据，这里仅用图像库读取像素。
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flag import CHALLENGE, UNIFORM, uniform_ratio  # noqa: E402


def usable(shot: dict, raw_dir: Path, strict: bool) -> bool:
    if shot.get("status") != "ok" or not shot.get("file"):
        return False
    if any(word in (shot.get("title") or "").lower() for word in CHALLENGE):
        return False
    source = raw_dir / shot["file"]
    if not source.exists():
        return False
    if not strict:
        return True
    with Image.open(source) as image:
        return uniform_ratio(image) < UNIFORM


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    sites_path, out_state, out_raw = sys.argv[1:4]
    rounds = []
    for item in sys.argv[4:]:
        state_path, _, rest = item.partition("=")
        raw_name, _, marker = rest.partition(":")
        if not raw_name or marker not in ("", "strict"):
            sys.exit(__doc__)
        rounds.append((json.loads(Path(state_path).read_text(encoding="utf-8")), Path(raw_name), marker == "strict"))
    sites = json.loads(Path(sites_path).read_text(encoding="utf-8"))
    out_raw_dir = Path(out_raw)
    out_raw_dir.mkdir(parents=True, exist_ok=True)

    final, later, without = {}, 0, []
    for site in sites:
        url = site["网址"]
        chosen, origin = None, None
        for index, (state, raw_dir, strict) in enumerate(rounds):
            shot = state.get(url)
            if shot and usable(shot, raw_dir, strict):
                chosen, origin = shot, index
                if index:
                    later += 1
                break
        if chosen is None:
            # 各轮都没截到：留一条失败记录，页面上显示占位卡
            failed = [state[url] for state, _, _ in rounds if state.get(url) and state[url].get("status") != "ok"]
            if failed:
                chosen = failed[0]
            else:
                shot = next(state[url] for state, _, _ in rounds if state.get(url))
                chosen = dict(shot, status="error", error="unusable screenshot")
            without.append(f"{site['名称']}\t{url}\t{chosen.get('error', '')[:60]}")
        else:
            target = out_raw_dir / chosen["file"]
            if not target.exists():
                shutil.copy2(rounds[origin][1] / chosen["file"], target)
        final[url] = chosen
    Path(out_state).write_text(json.dumps(final, ensure_ascii=False, indent=1), encoding="utf-8")
    ok = len(final) - len(without)
    print(f"{len(final)} sites, {ok} with a usable screenshot ({later} of them from a later round), {len(without)} without")
    if without:
        print("no usable screenshot:")
        for line in without:
            print("  " + line)


if __name__ == "__main__":
    sys.exit(main())
