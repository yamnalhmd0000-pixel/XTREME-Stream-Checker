"""Inspect authorized HTTP streams using only the Python standard library."""
import argparse
import concurrent.futures
import json
import time
from hls_inspect import inspect_playlist
from ts_continuity import analyze_packets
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

def inspect_ts_sample(data):
    """Count complete aligned packets and sync losses, including continuity, not playback validity."""
    for offset in range(min(188, max(0, len(data)-376))):
        if all(data[offset+i] == 0x47 for i in (0, 188, 376)):
            count = (len(data) - offset) // 188
            losses = sum(data[offset+i*188] != 0x47 for i in range(count))
            return {"complete_packets": count, "sync_losses": losses,
                    "trailing_bytes": (len(data)-offset) % 188,
                    "continuity": analyze_packets(data, offset)}
    return None

def read_with_budget(response, size, deadline):
    """Bound each body read by the remaining budget (CPython HTTPResponse)."""
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError()
    # HTTPResponse exposes a buffered socket stream; the connection may
    # already have detached its socket when Connection: close is used.
    fp = getattr(response, "fp", None)
    raw = getattr(fp, "raw", None)
    sock = getattr(raw, "_sock", None)
    if sock is not None:
        sock.settimeout(remaining)
    # Closed responses and in-memory test doubles may have no socket.
    data = response.read1(size)
    if time.monotonic() >= deadline:
        raise TimeoutError()
    return data


def check(url, timeout=8):
    start = time.monotonic()
    try:
        if not 0 < timeout <= 120:
            raise ValueError("Invalid timeout")
        if urlsplit(url).scheme not in ("http", "https"):
            raise ValueError("HTTP(S) required")
        with urlopen(Request(url, headers={"User-Agent": "XTREME-Stream-Checker/0.1"}), timeout=timeout) as response:
            latency = round((time.monotonic()-start)*1000)
            # Do not begin sampling if connection setup exhausted the budget.
            if time.monotonic() - start >= timeout:
                return {"error": "timeout"}
            # read1 avoids waiting for the entire sample on slow live streams.
            data = bytearray(read_with_budget(response, 8192, start + timeout))
            # A single read can split the signature across TCP packets.
            eof = not data
            while data:
                kind = detect(data)
                limit = 65537 if kind == "HLS" else 8192
                if len(data) >= limit:
                    break
                if time.monotonic() - start >= timeout:
                    return {"error": "timeout"}
                chunk = read_with_budget(response, min(8192, limit - len(data)), start + timeout)
                if not chunk:
                    eof = True
                    break
                data += chunk
            if time.monotonic() - start >= timeout:
                return {"error": "timeout"}
            elapsed = round((time.monotonic()-start)*1000)
            result = {"status": response.status, "response_ms": latency,
                      "format": detect(data), "sample_bytes": len(data),
                      "elapsed_ms": elapsed}
            if result["format"] == "MPEG-TS":
                result["ts_sample"] = inspect_ts_sample(data)
            if result["format"] == "HLS":
                result["playlist"] = (
                    {"error": "playlist_too_large"} if len(data) > 65536
                    else inspect_playlist(bytes(data)) if eof
                    else {"error": "playlist_incomplete"}
                )
            return result
    except HTTPError as exc:
        exc.close()
        # A late HTTP or transport failure must not mask an exhausted budget.
        if time.monotonic() - start >= timeout:
            return {"error": "timeout"}
        return {"error": "HTTPError", "status": exc.code}
    except TimeoutError:
        # A known timeout needs no further clock check.
        # المهلة المؤكدة لا تحتاج إلى قراءة الساعة مجدداً.
        return {"error": "timeout"}
    except URLError as exc:
        if isinstance(exc.reason, TimeoutError) or time.monotonic() - start >= timeout:
            return {"error": "timeout"}
        return {"error": "connection_error"}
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
        inputs = iter(enumerate(args.urls, 1))
        pending = {}
        def submit_next():
            item = next(inputs, None)
            if item is not None:
                i, url = item
                pending[pool.submit(check, url, args.timeout)] = i
        for _ in range(args.workers):
            submit_next()
        while pending:
            done, _ = concurrent.futures.wait(
                pending, return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                i = pending.pop(future)
                print(json.dumps({"input": i, **future.result()}), flush=True)
                submit_next()

if __name__ == "__main__":
    main()
