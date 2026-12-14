"""Inspect authorized HTTP streams using only the Python standard library."""
import argparse
import concurrent.futures
import json
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

def detect(data):
    if data.lstrip().startswith(b"#EXTM3U"):
        return "HLS" if b"#EXT-X-" in data else "M3U"
    for offset in range(min(188, max(0, len(data)-376))):
        if all(data[offset+i] == 0x47 for i in (0, 188, 376)):
            return "MPEG-TS"
    return "unknown"

def check(url, timeout=8):
    start = time.monotonic()
    try:
        if not 0 < timeout <= 120:
            raise ValueError("Invalid timeout")
        if urlsplit(url).scheme not in ("http", "https"):
            raise ValueError("HTTP(S) required")
        with urlopen(Request(url, headers={"User-Agent": "XTREME-Stream-Checker/0.1"}), timeout=timeout) as response:
            latency = round((time.monotonic()-start)*1000)
            # read1 avoids waiting for the entire sample on slow live streams.
            data = response.read1(8192)
            # A single read can split the signature across TCP packets.
            while data and len(data) < 8192 and detect(data) in ("unknown", "M3U"):
                if time.monotonic() - start >= timeout:
                    return {"error": "timeout"}
                chunk = response.read1(8192 - len(data))
                if not chunk:
                    break
                data += chunk
            if time.monotonic() - start > timeout:
                return {"error": "timeout"}
            elapsed = round((time.monotonic()-start)*1000)
            return {"status": response.status, "response_ms": latency,
                    "format": detect(data), "sample_bytes": len(data),
                    "elapsed_ms": elapsed}
    except HTTPError as exc:
        exc.close()
        return {"error": "HTTPError", "status": exc.code}
    except (TimeoutError, URLError) as exc:
        return {"error": "timeout" if isinstance(getattr(exc, "reason", exc), TimeoutError) else "connection_error"}
    except Exception as exc:
        return {"error": type(exc).__name__}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="+")
    parser.add_argument("--timeout", type=float, default=8, choices=None)
    parser.add_argument("--workers", type=int, default=4, choices=range(1,17))
    args = parser.parse_args()
    if not 0 < args.timeout <= 120:
        parser.error("--timeout must be greater than 0 and at most 120 seconds")
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i, result in enumerate(pool.map(lambda url: check(url, args.timeout), args.urls), 1):
            print(json.dumps({"input": i, **result}))

if __name__ == "__main__":
    main()
