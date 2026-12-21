"""Bounded cache of read-only, pre-scaled Alex sprite surfaces."""
from collections import OrderedDict

LIMIT = 112 * 1024 * 1024
_cache = OrderedDict()
_bytes = 0
_hits = 0
_misses = 0


def key_for(path, frame_count, frame_size, draw_size, display):
    path = path.resolve()
    stat = path.stat()
    fmt = None if display is None else (display.get_bitsize(), display.get_masks())
    return (str(path), stat.st_mtime_ns, stat.st_size, frame_count,
            tuple(frame_size), tuple(draw_size), fmt)


def clone(frames):
    # Independent lists/dicts; shared surfaces must be treated as read-only.
    return {direction: list(seq) for direction, seq in frames.items()}


def get(key):
    global _hits, _misses
    if key not in _cache:
        _misses += 1
        return None
    _hits += 1
    _cache.move_to_end(key)
    return clone(_cache[key][0])


def put(key, frames):
    global _bytes
    size = sum(f.get_pitch() * f.get_height() for seq in frames.values() for f in seq)
    if size > LIMIT:
        return
    if key in _cache:
        _bytes -= _cache.pop(key)[1]
    while _cache and _bytes + size > LIMIT:
        _bytes -= _cache.popitem(last=False)[1][1]
    _cache[key] = (clone(frames), size)
    _bytes += size


def info():
    return dict(entries=len(_cache), bytes=_bytes, hits=_hits, misses=_misses)


def clear():
    global _bytes, _hits, _misses
    _cache.clear()
    _bytes = _hits = _misses = 0
