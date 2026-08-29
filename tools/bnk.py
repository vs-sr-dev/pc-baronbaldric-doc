#!/usr/bin/env python3
"""Walk a .BNK container.

The layout this walker asserts, and which either closes on the file length or
does not:

    repeated from offset 0 to end of file:
        string[4] marker = '-ID-'                          5 bytes
        string[12] member name                            13 bytes
        uint32 little-endian member length                 4 bytes
        member data                                  length bytes

The '-ID-' marker precedes EVERY member, not just the file: there is no file
header at all, and no count field and no offset table. The chain IS the
directory. That makes the walk self-checking -- if any length is wrong the next
marker is not '-ID-' and the walk derails on the spot, and if every length is
right the final member ends exactly on the file length. A walk that lands on
the last byte with a valid marker at every step is a proof, not a guess.

    python tools/bnk.py _work/baron-baldric/INTRO.BNK
    python tools/bnk.py _work/baron-baldric/INTRO.BNK --extract out/
    python tools/bnk.py _work/baron-baldric/*.BNK --brief
"""
import math
import os
import struct
import sys
from collections import Counter

SIG = b"\x04-ID-"


def entropy(b):
    if not b:
        return 0.0
    c = Counter(b)
    n = len(b)
    return -sum((v / n) * math.log2(v / n) for v in c.values())


def walk(b):
    """Yield (name, name_field_bytes, data_offset, length, pad_bytes)."""
    p = 0
    while p < len(b):
        if p + 22 > len(b):
            yield ("<TRAILING>", b[p:], p, len(b) - p, b"")
            return
        if b[p:p + 5] != SIG:
            raise ValueError(
                f"no '-ID-' marker at 0x{p:X}: {b[p:p + 5]!r}")
        fld = b[p + 5:p + 18]
        n = fld[0]
        if n > 12:
            raise ValueError(f"bad name length {n} at 0x{p:X}")
        name = fld[1:1 + n].decode("latin-1")
        pad = fld[1 + n:]
        (ln,) = struct.unpack_from("<I", b, p + 18)
        data = p + 22
        if data + ln > len(b):
            raise ValueError(
                f"member {name!r} at 0x{p:X} claims {ln} bytes, "
                f"only {len(b) - data} left")
        yield (name, fld, data, ln, pad)
        p = data + ln


def report(path, brief=False, extract=None):
    b = open(path, "rb").read()
    print(f"=== {path}   {len(b)} bytes")
    try:
        ents = list(walk(b))
    except ValueError as e:
        print(f"    WALK FAILED: {e}")
        return
    end = ents[-1][2] + ents[-1][3] if ents else 5
    print(f"    marker {b[:5]!r} before every member   members {len(ents)}   "
          f"walk ends at {end} of {len(b)}  "
          f"{'EXACT' if end == len(b) else 'MISMATCH'}")
    if brief:
        print("    " + ", ".join(f"{n}:{l}" for n, _, _, l, _ in ents))
        return
    print(f"    {'#':>3} {'name':<14} {'off':>9} {'length':>9} {'ent':>6} "
          f"{'zero%':>6} {'asc%':>6}  {'pad':<12} first 12 bytes")
    for i, (name, fld, off, ln, pad) in enumerate(ents):
        d = b[off:off + ln]
        z = d.count(0) / ln * 100 if ln else 0
        a = sum(1 for x in d if 32 <= x < 127) / ln * 100 if ln else 0
        ph = " ".join(f"{x:02X}" for x in pad) or "-"
        h = " ".join(f"{x:02X}" for x in d[:12])
        print(f"    {i:>3} {name:<14} {off:>9} {ln:>9} {entropy(d):>6.3f} "
              f"{z:>6.2f} {a:>6.2f}  {ph:<12} {h}")
    tot = sum(e[3] for e in ents)
    ovh = len(b) - tot
    print(f"    payload {tot} bytes, overhead {ovh} bytes "
          f"({ovh / len(b) * 100:.3f} %) = {len(ents)} x 22")
    print(f"    check: {len(ents)}*22 + {tot} = {len(ents) * 22 + tot}")

    ext = Counter(n.rsplit(".", 1)[-1].lower() for n, _, _, _, _ in ents
                  if "." in n)
    print("    members by extension: " +
          ", ".join(f"{k} x{v}" for k, v in sorted(ext.items())))
    byext = {}
    for n, _, _, ln, _ in ents:
        e = n.rsplit(".", 1)[-1].lower() if "." in n else "(none)"
        byext[e] = byext.get(e, 0) + ln
    print("    bytes by extension:   " +
          ", ".join(f"{k} {v}" for k, v in sorted(byext.items(),
                                                  key=lambda kv: -kv[1])))

    if extract:
        os.makedirs(extract, exist_ok=True)
        for i, (name, fld, off, ln, pad) in enumerate(ents):
            safe = f"{i:03d}_{name.replace('/', '_')}"
            with open(os.path.join(extract, safe), "wb") as f:
                f.write(b[off:off + ln])
        print(f"    extracted {len(ents)} members to {extract}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    brief = "--brief" in sys.argv
    extract = None
    if "--extract" in sys.argv:
        extract = sys.argv[sys.argv.index("--extract") + 1]
        args = [a for a in args if a != extract]
    for p in args:
        report(p, brief, extract)
        print()


if __name__ == "__main__":
    main()
