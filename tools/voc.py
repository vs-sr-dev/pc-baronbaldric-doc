#!/usr/bin/env python3
"""Parse the Creative Voice File members (.SAM and BALDRIC.SFX).

The eight audio members inside the containers open with the literal
'Creative Voice File\\x1A', which is the published Creative Labs VOC header:
a 20-byte magic, a uint16 offset to the first data block, a uint16 version and
a uint16 version check.  After that comes a chain of typed blocks, each a
one-byte type and a three-byte little-endian length, and the walk either ends
on a terminator block at the file length or the hypothesis is wrong.

Block type 1 carries a sample-rate divisor and a codec byte; the sample rate
is 1000000 / (256 - divisor), which is how a VOC states its rate.

    python tools/voc.py _work/x/INTRO/024_SC_2B.SAM
    python tools/voc.py _work/x --all
"""
import os
import struct
import sys
from collections import Counter

MAGIC = b"Creative Voice File\x1a"
TYPES = {0: "terminator", 1: "sound data", 2: "sound continue",
         3: "silence", 4: "marker", 5: "ASCII text", 6: "repeat start",
         7: "repeat end", 8: "extended", 9: "sound data (new)"}
CODECS = {0: "8-bit unsigned PCM", 1: "4-bit ADPCM", 2: "2.6-bit ADPCM",
          3: "2-bit ADPCM"}


def parse(path, verbose=True):
    b = open(path, "rb").read()
    name = os.path.basename(path)
    if b[:20] != MAGIC:
        print(f"{name}: not a VOC ({b[:20]!r})")
        return None
    doff, ver, chk = struct.unpack_from("<HHH", b, 20)
    good = (~ver + 0x1234) & 0xFFFF == chk
    if verbose:
        print(f"=== {name}   {len(b)} bytes")
        print(f"    magic ok, data at {doff}, version "
              f"{ver >> 8}.{ver & 0xFF}, checksum 0x{chk:04X} "
              f"{'valid' if good else 'INVALID'}")
    p = doff
    total = 0
    rates = Counter()
    blocks = Counter()
    while p < len(b):
        t = b[p]
        if t == 0:
            blocks["terminator"] += 1
            p += 1
            break
        ln = b[p + 1] | (b[p + 2] << 8) | (b[p + 3] << 16)
        body = p + 4
        blocks[TYPES.get(t, f"type {t}")] += 1
        if t == 1:
            div, codec = b[body], b[body + 1]
            rate = 1000000 // (256 - div) if div != 256 else 0
            n = ln - 2
            total += n
            rates[(rate, codec)] += n
            if verbose:
                print(f"    block type 1 at {p}: {ln} bytes, divisor "
                      f"{div}, rate {rate} Hz, codec {codec} "
                      f"({CODECS.get(codec, '?')}), {n} samples")
        elif verbose:
            print(f"    block type {t} ({TYPES.get(t, '?')}) at {p}: "
                  f"{ln} bytes")
        p = body + ln
    ended = p == len(b)
    if verbose:
        print(f"    walk ends at {p} of {len(b)} "
              f"{'EXACT' if ended else 'MISMATCH'}")
        for (rate, codec), n in rates.items():
            print(f"    {n} samples at {rate} Hz = "
                  f"{n / rate:.2f} seconds")
        pcm = b[doff + 6:doff + 6 + total]
        if pcm:
            c = Counter(pcm)
            print(f"    PCM byte range {min(pcm)}..{max(pcm)}, mean "
                  f"{sum(pcm) / len(pcm):.1f}, most common "
                  f"{c.most_common(3)}")
            silent = sum(v for k, v in c.items() if 126 <= k <= 130)
            print(f"    {silent} of {len(pcm)} bytes within +/-2 of the "
                  f"0x80 midpoint ({silent / len(pcm) * 100:.1f} % silence)")
    r = list(rates)[0] if rates else (0, 0)
    if not ended and b[p:p + 20] == MAGIC:
        # BALDRIC.SFX is several complete VOC files concatenated head to tail
        n = 1
        q = p
        subs = []
        while q < len(b) and b[q:q + 20] == MAGIC:
            sub = b[q:]
            end = _voclen(sub)
            if end is None:
                break
            subs.append((q, end))
            q += end
            n += 1
        if verbose:
            print(f"    NOT one VOC: {len(subs) + 1} complete VOC files "
                  f"concatenated, covering {q} of {len(b)} bytes "
                  f"{'EXACT' if q == len(b) else 'MISMATCH'}")
            for i, (off, ln) in enumerate(subs, 1):
                print(f"      sub-VOC {i + 1} at {off}, {ln} bytes")
    return len(b), total, r[0], ended


def _voclen(b):
    """Length of the single VOC starting at offset 0 of b, or None."""
    if b[:20] != MAGIC:
        return None
    p = struct.unpack_from("<H", b, 20)[0]
    while p < len(b):
        t = b[p]
        if t == 0:
            return p + 1
        ln = b[p + 1] | (b[p + 2] << 8) | (b[p + 3] << 16)
        p += 4 + ln
    return None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = args[0] if args else "_work/x"
    if "--all" in sys.argv or os.path.isdir(root):
        rows = []
        for d, _, fs in os.walk(root):
            for f in sorted(fs):
                p = os.path.join(d, f)
                if open(p, "rb").read(20) == MAGIC:
                    rows.append((os.path.relpath(p, root),) +
                                tuple(parse(p, verbose=False)))
        print(f"{'member':<28} {'file':>8} {'samples':>9} {'rate':>7} "
              f"{'seconds':>8}  walk")
        for nm, sz, n, rate, ok in rows:
            print(f"{nm:<28} {sz:>8} {n:>9} {rate:>7} "
                  f"{n / rate if rate else 0:>8.2f}  "
                  f"{'exact' if ok else 'MISMATCH'}")
        print()
        print(f"{len(rows)} VOC members, {sum(r[1] for r in rows)} bytes, "
              f"{sum(r[2] for r in rows)} samples, "
              f"{sum(r[2] / r[3] for r in rows if r[3]):.2f} seconds total")
        print("distinct sample rates: " +
              ", ".join(f"{r} Hz x{n}" for r, n in
                        Counter(r[3] for r in rows).most_common()))
    else:
        parse(root)


if __name__ == "__main__":
    main()
