"""Inspect HLS playlist structure without fetching any referenced URLs."""
import math

def inspect_playlist(data):
    if len(data) > 65536:
        return {"error": "playlist_too_large"}
    try:
        lines = [line.strip() for line in data.decode("utf-8-sig").splitlines() if line.strip()]
    except UnicodeError:
        return {"error": "invalid_encoding"}
    if not lines or lines[0] != "#EXTM3U":
        return {"error": "invalid_header"}
    if any(line.startswith("#EXT-X-STREAM-INF:") for line in lines):
        for index, line in enumerate(lines):
            if line.startswith("#EXT-X-STREAM-INF:"):
                if index + 1 == len(lines) or lines[index + 1].startswith("#"):
                    return {"error": "missing_variant"}
        return {"kind": "master", "segments": 0}
    durations = []
    pending = None
    for line in lines[1:]:
        if line.startswith("#EXTINF:"):
            if pending is not None:
                return {"error": "missing_segment"}
            try:
                pending = float(line[8:].split(",", 1)[0])
            except ValueError:
                return {"error": "invalid_duration"}
            if not math.isfinite(pending) or pending < 0:
                return {"error": "invalid_duration"}
        elif not line.startswith("#") and pending is not None:
            durations.append(pending)
            pending = None
    if pending is not None:
        return {"error": "missing_segment"}
    total = sum(durations)
    if not math.isfinite(total):
        return {"error": "invalid_duration"}
    return {"kind": "media" if durations else "unknown",
            "segments": len(durations), "duration_seconds": total,
            "endlist": "#EXT-X-ENDLIST" in lines}
