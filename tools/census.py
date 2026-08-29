#!/usr/bin/env python3
"""Per-file census: size, SHA-1, Shannon entropy, zero and printable
percentages, the last non-zero offset, the first sixteen bytes, and a byte
histogram summary. Also reports byte-identical files and shared prefixes,
which is how "are these three containers the same format" gets a first answer
before any structure is parsed.

    python tools/census.py _work/baron-baldric
    python tools/census.py _work/baron-baldric --prefix 64
"""
import hashlib
import math
import os
import sys
from collections import Counter


def entropy(b):
    if not b:
        return 0.0
    c = Counter(b)
    n = len(b)
    return -sum((v / n) * math.log2(v / n) for v in c.values())


def longest_run(b, val):
    best = cur = 0
    at = pos = 0
    for i, x in enumerate(b):
        if x == val:
            if cur == 0:
                pos = i
            cur += 1
            if cur > best:
                best, at = cur, pos
        else:
            cur = 0
    return best, at


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "_work/baron-baldric"
    npfx = 64
    if "--prefix" in sys.argv:
        npfx = int(sys.argv[sys.argv.index("--prefix") + 1])

    blobs = {}
    for nm in sorted(os.listdir(root)):
        p = os.path.join(root, nm)
        if os.path.isfile(p):
            blobs[nm] = open(p, "rb").read()

    total = sum(len(b) for b in blobs.values())
    print(f"{'name':<14} {'size':>8} {'pct':>6} {'entropy':>7} {'zero%':>6} "
          f"{'ascii%':>6} {'lastnz':>8} {'distinct':>8} sha1")
    for nm, b in blobs.items():
        e = entropy(b)
        zero = b.count(0) / len(b) * 100
        pr = sum(1 for x in b if 32 <= x < 127 or x in (9, 10, 13))
        lastnz = max((i for i, x in enumerate(b) if x), default=-1)
        print(f"{nm:<14} {len(b):>8} {len(b)/total*100:>5.2f}% {e:>7.3f} "
              f"{zero:>6.2f} {pr/len(b)*100:>6.2f} {lastnz:>8} "
              f"{len(set(b)):>8} {hashlib.sha1(b).hexdigest()}")

    print()
    print(f"files                {len(blobs)}")
    print(f"total bytes          {total}")
    for ext in (".BNK", ".EXE"):
        g = {k: v for k, v in blobs.items() if k.upper().endswith(ext)}
        s = sum(len(v) for v in g.values())
        print(f"{ext:<4} x{len(g):<15} {s:>9} bytes  {s/total*100:.2f} %")

    print()
    print("byte-identical files")
    by = {}
    for nm, b in blobs.items():
        by.setdefault(hashlib.sha1(b).hexdigest(), []).append(nm)
    dups = [v for v in by.values() if len(v) > 1]
    print("  " + ("none" if not dups else "; ".join(", ".join(v) for v in dups)))

    print()
    print(f"first {npfx} bytes of every file")
    for nm, b in blobs.items():
        h = b[:npfx]
        for i in range(0, len(h), 16):
            row = h[i:i + 16]
            hx = " ".join(f"{x:02X}" for x in row)
            tx = "".join(chr(x) if 32 <= x < 127 else "." for x in row)
            lab = f"{nm:<14}" if i == 0 else " " * 14
            print(f"{lab} {i:04X}  {hx:<47}  |{tx}|")

    print()
    print("shared byte prefixes between every pair (how many leading bytes match)")
    names = list(blobs)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = blobs[names[i]], blobs[names[j]]
            n = 0
            for x, y in zip(a, b):
                if x != y:
                    break
                n += 1
            if n >= 2:
                print(f"  {names[i]:<14} {names[j]:<14} {n:>6} bytes")

    print()
    print("longest run of a single value, and the top five byte values")
    for nm, b in blobs.items():
        c = Counter(b)
        top = ", ".join(f"0x{v:02X}x{n}" for v, n in c.most_common(5))
        lz, at = longest_run(b, 0)
        print(f"  {nm:<14} zero-run {lz:>7} at 0x{at:06X}   {top}")

    print()
    print("tail: last 32 bytes of each file")
    for nm, b in blobs.items():
        t = b[-32:]
        hx = " ".join(f"{x:02X}" for x in t)
        tx = "".join(chr(x) if 32 <= x < 127 else "." for x in t)
        print(f"  {nm:<14} {hx}  |{tx}|")


if __name__ == "__main__":
    main()
