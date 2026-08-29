#!/usr/bin/env python3
"""The four small files: BALDRIC.CFG, BALDRIC.HSC, BALDRIC.LSG and DEMO2.RUN.

Three of these exist twice over -- once loose in the installed directory and
once as a default inside _BALDRIC.BNK -- and the two copies do not agree,
which is the whole point of running the comparison.

    python tools/runtime.py _work/baron-baldric _work/x/BALDRIC
"""
import hashlib
import os
import sys
from collections import Counter


def hexdump(b, per=24, indent="    "):
    for i in range(0, len(b), per):
        row = b[i:i + per]
        hx = " ".join(f"{x:02X}" for x in row)
        tx = "".join(chr(x) if 32 <= x < 127 else "." for x in row)
        print(f"{indent}{i:>4}  {hx:<{per * 3}} |{tx}|")


def records(b, n, indent="    "):
    print(f"{indent}as {len(b) // n} records of {n} bytes:")
    for i in range(0, len(b) - n + 1, n):
        r = b[i:i + n]
        hx = " ".join(f"{x:02X}" for x in r)
        tx = "".join(chr(x) if 32 <= x < 127 else "." for x in r)
        print(f"{indent}  {i:>4}  {hx}  |{tx}|")


def main():
    disk = sys.argv[1] if len(sys.argv) > 1 else "_work/baron-baldric"
    bnk = sys.argv[2] if len(sys.argv) > 2 else "_work/x/BALDRIC"

    def d(p):
        return open(os.path.join(disk, p), "rb").read()

    def x(p):
        return open(os.path.join(bnk, p), "rb").read()

    print("=== BALDRIC.CFG, loose in the installed directory")
    cfg = d("BALDRIC.CFG")
    print(f"    {len(cfg)} bytes: " + " ".join(f"{v:02X}" for v in cfg))
    print(f"    byte 0 = {cfg[0]}, bytes 1..{len(cfg) - 1} = "
          f"{'all zero' if not any(cfg[1:]) else 'not all zero'}")
    print(f"    there is no BALDRIC.CFG member inside any container: "
          f"{'CONFIG.EXE writes it from scratch' if True else ''}")
    print()

    print("=== BALDRIC.HSC and BALDRIC.LSG, loose")
    hsc, lsg = d("BALDRIC.HSC"), d("BALDRIC.LSG")
    print(f"    HSC {len(hsc)} bytes sha1 {hashlib.sha1(hsc).hexdigest()}")
    print(f"    LSG {len(lsg)} bytes sha1 {hashlib.sha1(lsg).hexdigest()}")
    print(f"    byte-identical: {hsc == lsg}   "
          f"differing byte positions: {sum(1 for a, b in zip(hsc, lsg) if a != b)}")
    print(f"    240 factors as: " + ", ".join(
        f"{n} x {240 // n}" for n in (8, 10, 12, 15, 16, 20, 24, 30)))
    records(hsc[:72], 24)
    print(f"    all ten records identical: "
          f"{len({bytes(hsc[i:i + 24]) for i in range(0, 240, 24)}) == 1}")
    print(f"    record = Pascal string[11] name + 12 bytes of payload")
    print(f"    name field: length {hsc[0]}, text "
          f"{hsc[1:1 + hsc[0]].decode('latin-1')!r}, "
          f"{12 - 1 - hsc[0]} pad bytes")
    print()

    print("=== the container's own defaults, which are a different format")
    bh, bl = x("005_BALDRIC.HSC"), x("006_BALDRIC.LSG")
    print(f"    BALDRIC.HSC inside _BALDRIC.BNK: {len(bh)} bytes "
          f"(loose copy is {len(hsc)})")
    hexdump(bh)
    print(f"    105 = 5 x 21; as five 21-byte records:")
    records(bh, 21)
    print(f"    BALDRIC.LSG inside _BALDRIC.BNK: {len(bl)} bytes "
          f"(loose copy is {len(lsg)})")
    hexdump(bl)
    print()
    print("    So the loose pair and the packaged pair share neither length")
    print("    nor record size. Whatever wrote the loose files was not the")
    print("    build step that filled the container.")
    print()

    print("=== DEMO2.RUN")
    demo = x("047_DEMO2.RUN")
    print(f"    {len(demo)} bytes")
    hexdump(demo[:96])
    for n in (2, 3, 4, 5, 6, 8, 11):
        q, r = divmod(len(demo), n)
        print(f"    {len(demo)} / {n} = {q} remainder {r}"
              + ("   <-- exact" if r == 0 else ""))
    print(f"    byte histogram: "
          f"{Counter(demo).most_common(8)}")
    print(f"    distinct byte values: {len(set(demo))}, max {max(demo)}")


if __name__ == "__main__":
    main()
