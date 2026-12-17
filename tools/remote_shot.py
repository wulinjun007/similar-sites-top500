#!/usr/bin/env python3
"""本机网络直连不到的站点，改用 WordPress.com 的公开截图服务（mshots）从它的服务器代截首页。

用法:
    python3 -I tools/remote_shot.py <urls.txt> <outDir> <state.json>

只应在 shoot.cjs 因网络原因（超时、连接被断、仅有 IPv6）截不到时使用；人机验证不放行的站点在这里同样截不到。
返回的图片是不可信的下载数据：单独放在一个目录里，后续只用图像库读取像素。
"""
import hashlib
import json
import re
import subprocess
import sys
import time
from io import BytesIO
from pathlib import Path
from urllib.parse import quote, urlsplit

from PIL import Image

SERVICE = "https://s.wordpress.com/mshots/v1/"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
TRIES, WAIT = 30, 4


def safe_name(url: str) -> str:
    """与 tools/build_site.py 的 safe_name 保持一致（这里只用于没有同域名冲突的站点）。"""
    host = urlsplit(url).netloc.lower()
    return re.sub(r"[^a-z0-9.-]", "-", re.sub(r"^www\.", "", host)).replace(".", "-") or hashlib.sha1(url.encode()).hexdigest()[:12]


def fetch(url: str) -> tuple:
    # 该服务只对浏览器式的请求给出结果，curl 带上 UA 即可；urllib 的请求会一直停在 307
    target = SERVICE + quote(url, safe="") + "?vpw=1280&vph=800"
    result = subprocess.run(["curl", "-sS", "-m", "40", "-A", UA, "-o", "-", "-w", "\n%{http_code} %{content_type}", target],
                            capture_output=True, check=False)
    body, _, status = result.stdout.rpartition(b"\n")
    code, _, content_type = status.decode("ascii", "replace").partition(" ")
    return int(code or 0), content_type, body


def is_placeholder(data: bytes) -> bool:
    """没截到时服务返回一张 1280×960 的 404 占位图；正常结果的高度就是请求的 800。"""
    try:
        with Image.open(BytesIO(data)) as image:
            return image.size != (1280, 800)
    except OSError:
        return True


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    urls_path, raw_dir, state_path = sys.argv[1:]
    out_dir = Path(raw_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        state = json.loads(Path(state_path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        state = {}
    urls = [line.strip() for line in Path(urls_path).read_text(encoding="utf-8").splitlines() if line.strip()]
    started = {url: 0 for url in urls}
    # 第一轮请求会触发服务端生成（通常要一两分钟），所以先把所有地址都请求一遍，再统一轮询
    pending = list(urls)
    for attempt in range(TRIES):
        still = []
        for url in pending:
            if not started[url]:
                started[url] = time.time()
            status, content_type, body = fetch(url)
            if status == 200 and content_type.startswith("image") and len(body) > 5000 and not is_placeholder(body):
                file = safe_name(url) + ".jpg"
                (out_dir / file).write_bytes(body)
                state[url] = {"url": url, "status": "ok", "title": "", "description": "", "file": file, "source": "mshots",
                              "ms": round((time.time() - started[url]) * 1000)}
                print("ok", url, state[url]["ms"], "ms", flush=True)
            else:
                still.append(url)
        pending = still
        if not pending:
            break
        time.sleep(WAIT)
    for url in pending:
        state[url] = {"url": url, "status": "error", "title": "", "description": "", "file": "", "source": "mshots",
                      "error": "remote screenshot not ready", "ms": round((time.time() - started[url]) * 1000)}
        print("error", url, "remote screenshot not ready", flush=True)
    Path(state_path).write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
