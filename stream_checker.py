"""Inspect authorized HTTP streams using only the Python standard library."""
import argparse
import concurrent.futures
import json
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

def detect(data):
    if data.lstrip().startswith(b"#EXTM3U"):
        return "HLS" if b"#EXT-X-" in data else "M3U"
    if len(data) >= 377 and all(data[i] == 0x47 for i in (0, 188, 376)):
        return "MPEG-TS"
    return "unknown"

def check(url, timeout=8):
    start = time.monotonic()
    try:
        if urlsplit(url).scheme not in ("http", "https"):
            raise ValueError("HTTP(S) required")
        with urlopen(Request(url, headers={"User-Agent": "XTREME-Stream-Checker/0.1"}), timeout=timeout) as response:
            latency = round((time.monotonic()-start)*1000)
            data = response.read(8192)
            return {"status": response.status, "response_ms": latency,
                    "format": detect(data), "sample_bytes": len(data)}
    except Exception as exc:
        return {"error": type(exc).__name__}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="+")
    parser.add_argument("--workers", type=int, default=4, choices=range(1,17))
    args = parser.parse_args()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i, result in enumerate(pool.map(check, args.urls), 1):
            print(json.dumps({"input": i, **result}))

if __name__ == "__main__":
    main()
