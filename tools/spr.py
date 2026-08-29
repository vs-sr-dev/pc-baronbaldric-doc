#!/usr/bin/env python3
"""BALDRIC.SPR: the player sprite bank, and the codec it uses.

Structure, all little-endian, all of it self-checking:

    record:  [uint16 len][uint16 w][uint16 h][len-4 bytes of run-list]
    run-list: repeated  [uint16 skip][uint16 count][count pixel bytes]

`skip` advances the destination cursor without writing (transparency),
`count` is a literal run of one-byte palette indices. The record chain must
land exactly on the file length and every run-list must land exactly on its
own record end -- 165 records and 165 run-lists have to close simultaneously
or the layout is wrong.

The interesting derived number is the cursor total per frame, which is what
tells you the destination row stride without having to read the blitter.

    python tools/spr.py _work/x/BALDRIC/009_BALDRIC.SPR
    python tools/spr.py _work/x/BALDRIC/009_BALDRIC.SPR --art 0
"""
import struct
import sys
from collections import Counter


def records(b):
    p = 0
    out = []
    while p + 2 <= len(b):
        ln = struct.unpack_from("<H", b, p)[0]
        if p + 2 + ln > len(b):
            return out, p, False
        out.append((p, ln))
        p += 2 + ln
    return out, p, p == len(b)


def runlist(b, off, ln):
    """Yield (skip, count, data_offset); returns True if it closes exactly."""
    s = off + 6
    e = off + 2 + ln
    ops = []
    while s + 4 <= e:
        skip, cnt = struct.unpack_from("<HH", b, s)
        if s + 4 + cnt > e:
            return ops, False
        ops.append((skip, cnt, s + 4))
        s += 4 + cnt
    return ops, s == e


def render(b, off, ln, w, h, stride):
    ramp = " .:-=+*#%@"
    buf = [None] * (stride * h)
    pos = 0
    ops, _ = runlist(b, off, ln)
    for skip, cnt, d in ops:
        pos += skip
        for i in range(cnt):
            if pos + i < len(buf):
                buf[pos + i] = b[d + i]
        pos += cnt
    for y in range(h):
        row = buf[y * stride:y * stride + w]
        print("  |" + "".join(
            " " if v is None else ramp[min(9, v * 9 // 63 + 1)] if v else "."
            for v in row) + "|")


def main():
    path = sys.argv[1]
    b = open(path, "rb").read()
    recs, end, ok = records(b)
    print(f"{path}  {len(b)} bytes")
    print(f"record chain: {len(recs)} records, ends at {end} "
          f"{'EXACT' if ok else 'MISMATCH'}")

    sizes = Counter()
    closed = 0
    cursor = Counter()
    runs = 0
    lits = 0
    skips = 0
    lens = []
    for off, ln in recs:
        w, h = struct.unpack_from("<HH", b, off + 2)
        sizes[(w, h)] += 1
        lens.append(ln)
        ops, good = runlist(b, off, ln)
        closed += good
        pos = sum(s + c for s, c, _ in ops)
        cursor[(w, h, pos)] += 1
        runs += len(ops)
        lits += sum(c for _, c, _ in ops)
        skips += sum(s for s, _, _ in ops)

    print(f"run-lists that close exactly on their record end: "
          f"{closed} of {len(recs)}")
    print()
    print("frame sizes:")
    for (w, h), n in sizes.most_common():
        print(f"  {w} x {h}   x{n}   ({w * h} pixels each)")
    print()
    print("cursor total per frame (skip + count summed):")
    for (w, h, pos), n in sorted(cursor.items()):
        print(f"  {w}x{h}: cursor {pos} = {pos // h} x {h}  "
              f"(w*h would be {w * h})   x{n} frames")
    print()
    print(f"record lengths: min {min(lens)} max {max(lens)} "
          f"mean {sum(lens) / len(lens):.1f}")
    print(f"run-list pairs total   {runs}")
    print(f"literal pixels total   {lits}")
    print(f"skipped pixels total   {skips}")
    print(f"literal + skipped      {lits + skips}")
    print(f"header + pair overhead {len(b) - lits} bytes "
          f"({(len(b) - lits) / len(b) * 100:.1f} % of the member)")
    dense = sum(w * h * n for (w, h), n in sizes.items())
    print(f"if every frame were stored raw at w*h: {dense} bytes; "
          f"the member is {len(b)} ({len(b) / dense:.3f} x)")

    if "--art" in sys.argv:
        i = int(sys.argv[sys.argv.index("--art") + 1])
        off, ln = recs[i]
        w, h = struct.unpack_from("<HH", b, off + 2)
        ops, _ = runlist(b, off, ln)
        stride = sum(s + c for s, c, _ in ops) // h
        print()
        print(f"frame {i}: {w} x {h}, {ln} bytes, {len(ops)} pairs, "
              f"stride {stride}")
        render(b, off, ln, w, h, stride)


if __name__ == "__main__":
    main()
