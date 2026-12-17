#!/usr/bin/env python3
"""逐站访问候选网址，记录 HTTP 状态、最终地址与页面标题。

用法:
    python3 -I tools/verify.py data/urls.txt data/verify.jsonl [--workers 16]

先用 urllib 抓首页前 400KB；失败或被拒时回退到 curl。
只把网页当作字节流解析 <title>，不落盘、不执行。
"""
import argparse
import json
import re
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from html import unescape

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)
ACCEPT = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
LANG = "zh-CN,zh;q=0.9,en;q=0.8"
MAX_BYTES = 400_000
TITLE_RE = re.compile(rb"<title[^>]*>(.*?)</title>", re.S | re.I)
CHARSET_RE = re.compile(rb"charset=[\"']?([A-Za-z0-9_\-]+)", re.I)
FALLBACK_ENCODINGS = ["utf-8", "gb18030", "big5", "shift_jis", "euc-kr", "latin-1"]


def decode_title(head: bytes, content_type: str) -> str:
    match = TITLE_RE.search(head)
    if not match:
        return ""
    raw = match.group(1)
    encodings = []
    header = re.search(r"charset=([A-Za-z0-9_\-]+)", content_type or "", re.I)
    if header:
        encodings.append(header.group(1))
    meta = CHARSET_RE.search(head[:4096])
    if meta:
        encodings.append(meta.group(1).decode("ascii", "ignore"))
    text = ""
    for encoding in encodings + FALLBACK_ENCODINGS:
        try:
            candidate = raw.decode(encoding)
        except (LookupError, UnicodeDecodeError):
            continue
        text = candidate
        if candidate.count("\ufffd") <= 1:
            break
    return re.sub(r"\s+", " ", unescape(text)).strip()[:300]


def fetch_urllib(url: str):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": UA, "Accept": ACCEPT, "Accept-Language": LANG},
    )
    context = ssl.create_default_context()
    with urllib.request.urlopen(request, timeout=20, context=context) as response:
        status = response.status
        final_url = response.geturl()
        content_type = response.headers.get("Content-Type", "")
        head = response.read(MAX_BYTES)
    return status, final_url, decode_title(head, content_type), ""


def fetch_curl(url: str):
    command = [
        "curl", "-sSL", "--compressed", "--max-time", "25",
        "-A", UA, "-H", f"Accept: {ACCEPT}", "-H", f"Accept-Language: {LANG}",
        "-o", "-", "-w", "\n@@INFO@@%{http_code}\t%{url_effective}\t%{content_type}",
        url,
    ]
    process = subprocess.run(command, capture_output=True, timeout=45)
    output = process.stdout
    marker = output.rfind(b"\n@@INFO@@")
    if marker == -1:
        return 0, "", "", (process.stderr.decode("utf-8", "ignore").strip() or f"curl exit {process.returncode}")[:200]
    info = output[marker + len(b"\n@@INFO@@"):].decode("utf-8", "ignore").strip().split("\t")
    status = int(info[0]) if info and info[0].isdigit() else 0
    final_url = info[1] if len(info) > 1 else ""
    content_type = info[2] if len(info) > 2 else ""
    error = "" if process.returncode == 0 else f"curl exit {process.returncode}"
    return status, final_url, decode_title(output[:marker][:MAX_BYTES], content_type), error


def verify(url: str):
    started = time.time()
    try:
        status, final_url, title, error = fetch_urllib(url)
        method = "urllib"
    except urllib.error.HTTPError as exc:  # 服务器有响应
        status, final_url, title, error, method = exc.code, url, "", "", "urllib"
    except Exception as exc:  # 超时、DNS、TLS、解析失败
        status, final_url, title, error, method = 0, "", "", type(exc).__name__, "urllib"
    # 没拿到页面内容时再试一次 curl（TLS 指纹、HTTP/2、重定向差异等）
    if status == 0 or status in (403, 401, 429, 503) or not title:
        try:
            c_status, c_final, c_title, c_error = fetch_curl(url)
        except Exception as exc:
            c_status, c_final, c_title, c_error = 0, "", "", type(exc).__name__
        # curl 结果更"成功"才采用
        if c_status == 200 or (status == 0 and c_status) or (c_title and not title):
            status, final_url, title, error, method = c_status, c_final, c_title, c_error, "curl"
        elif status == 0:
            status, final_url, error, method = c_status, c_final, c_error or error, "curl"
    return {
        "url": url,
        "status": status,
        "final_url": final_url or url,
        "title": title,
        "error": error,
        "method": method,
        "elapsed": round(time.time() - started, 1),
        "checked_at": datetime.now().strftime("%Y-%m-%d"),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("urls")
    parser.add_argument("out")
    parser.add_argument("--workers", type=int, default=16)
    parser.add_argument("--retries", type=int, default=3, help="对失败的网址重试的轮数（每轮降低并发）")
    args = parser.parse_args()

    with open(args.urls, encoding="utf-8") as handle:
        urls = [line.strip() for line in handle if line.strip()]
    results = {}
    try:
        with open(args.out, encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    item = json.loads(line)
                    results[item["url"]] = item
    except FileNotFoundError:
        pass

    def succeeded(item):
        return item and int(item.get("status") or 0) in (200, 301, 302, 303, 307, 308)

    def run(batch, workers):
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(verify, url): url for url in batch}
            for index, future in enumerate(as_completed(futures), 1):
                url = futures[future]
                try:
                    results[url] = future.result()
                except Exception as exc:
                    results[url] = {"url": url, "status": 0, "final_url": "", "title": "",
                                    "error": type(exc).__name__, "method": "", "elapsed": 0,
                                    "checked_at": datetime.now().strftime("%Y-%m-%d")}
                if index % 25 == 0:
                    print(f"  {index}/{len(batch)}", flush=True)

    pending = [url for url in urls if url not in results]
    print(f"total {len(urls)}, cached {len(results)}, new {len(pending)}", flush=True)
    run(pending, args.workers)

    # 失败的重试几轮，逐步降低并发（代理节点在高并发下会随机失败）
    for attempt in range(1, args.retries + 1):
        pending = [url for url in urls if url in results and not succeeded(results[url])]
        if not pending:
            break
        print(f"retry {attempt}: {len(pending)} failed urls", flush=True)
        run(pending, max(2, args.workers // (2 ** attempt)))
        time.sleep(3)

    with open(args.out, "w", encoding="utf-8") as out:
        # 写回全部已有结果（包括之前核验过的），这样换一份输入不会冲掉旧结果
        for item in results.values():
            out.write(json.dumps(item, ensure_ascii=False) + "\n")
    summary = Counter(int(item.get("status") or 0) for item in results.values())
    print("status summary:", dict(sorted(summary.items())), flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    sys.exit(main())
