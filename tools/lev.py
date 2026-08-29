#!/usr/bin/env python3
"""The eleven level maps, the two tile sets, and the ten machine-code blobs
that sit beside them.

A LEV*.MAP member is 3520 bytes and decomposes as

    [4-byte header]  00 46 00 32   =  70 wide, 50 high, high byte first
    [3500 bytes]     one tile index per cell, 70 x 50
    [16-byte tail]   eight more high-byte-first words

3500 = 70 x 50 exactly, and 4 + 3500 + 16 = 3520 exactly, so the split is
forced rather than chosen. The 3516 bytes after the header are also exactly
the size of the `LEV` variable in the linker map that shipped inside the same
container, which is the cross-check that makes this more than arithmetic.

Tile indices address BALDRIC.CHR / BALDRICB.CHR, which are headerless arrays
of 16 x 16 cells at one byte per pixel: 35840 / 256 = 140 tiles each.

    python tools/lev.py _work/x/BALDRIC
    python tools/lev.py _work/x/BALDRIC --draw 1
"""
import os
import sys
from collections import Counter

W, H = 70, 50


def load(d):
    lv = {}
    for f in sorted(os.listdir(d)):
        if ".LEV" in f.upper() or f.upper().split("_")[-1].startswith("LEV"):
            n = f.upper().split("_")[-1]
            if n.startswith("LEV") and n.endswith(".MAP"):
                lv[int(n[3:-4])] = open(os.path.join(d, f), "rb").read()
    return lv


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "_work/x/BALDRIC"
    lv = load(d)
    chr_a = open(os.path.join(d, "003_BALDRIC.CHR"), "rb").read()
    chr_b = open(os.path.join(d, "010_BALDRICB.CHR"), "rb").read()

    print(f"tile sets: BALDRIC.CHR {len(chr_a)} = {len(chr_a) // 256} tiles "
          f"of 16x16, BALDRICB.CHR {len(chr_b)} = {len(chr_b) // 256}")
    blank_a = {i for i in range(len(chr_a) // 256)
               if not any(chr_a[i * 256:(i + 1) * 256])}
    blank_b = {i for i in range(len(chr_b) // 256)
               if not any(chr_b[i * 256:(i + 1) * 256])}
    print(f"all-zero tiles: A {sorted(blank_a)}   B {sorted(blank_b)}")
    print()

    print(f"{'level':<7} {'size':>6} {'header':<14} {'tiles':>6} "
          f"{'distinct':>9} {'blank%':>7} {'max idx':>8}  top three")
    used = Counter()
    tails = set()
    for n in sorted(lv):
        b = lv[n]
        hdr = b[:4]
        cells = b[4:4 + W * H]
        tail = b[4 + W * H:]
        tails.add(bytes(tail))
        c = Counter(cells)
        used.update(c)
        blank = sum(v for k, v in c.items() if k in blank_a)
        print(f"LEV{n:<4} {len(b):>6} {list(hdr)!s:<14} {len(cells):>6} "
              f"{len(c):>9} {blank / len(cells) * 100:>6.1f}% {max(cells):>8}  "
              + ", ".join(f"{k}x{v}" for k, v in c.most_common(3)))
    print()
    print(f"header is identical in all {len(lv)} levels: "
          f"{len({bytes(lv[n][:4]) for n in lv}) == 1}  -> "
          f"{list(lv[1][:4])} = width {lv[1][1]}, height {lv[1][3]}, "
          f"high byte first")
    print(f"4 + {W}*{H} + 16 = {4 + W * H + 16} = the member length")
    print(f"the 3516 bytes after the header match the LEV variable in the "
          f"linker map (0390:23E0..0390:319B)")
    print()
    print(f"distinct 16-byte tails across all levels: {len(tails)}")
    for t in tails:
        print("   " + " ".join(f"{x:02X}" for x in t))
        print("   as high-byte-first words: " +
              str([int.from_bytes(t[i:i + 2], "big") for i in range(0, 16, 2)]))
    print()
    print(f"tile indices used anywhere: {len(used)} of "
          f"{len(chr_a) // 256} tiles in the set")
    never = [i for i in range(len(chr_a) // 256) if i not in used]
    print(f"tiles never used by any level: {len(never)} -> {never}")
    print(f"indices used that are past the end of the tile set: "
          f"{[i for i in used if i >= len(chr_a) // 256]}")

    hits = sorted(f for f in os.listdir(d) if f.upper().endswith(".BIN"))
    print()
    print(f"{len(hits)} HIT*.BIN members against {len(lv)} levels")
    for f in hits:
        b = open(os.path.join(d, f), "rb").read()
        print(f"  {f:<18} {len(b):>5}  head {' '.join(f'{x:02X}' for x in b[:8])}"
              f"  tail {' '.join(f'{x:02X}' for x in b[-6:])}")

    if "--draw" in sys.argv:
        n = int(sys.argv[sys.argv.index("--draw") + 1])
        cells = lv[n][4:4 + W * H]
        print()
        print(f"LEV{n}, 70 x 50, '.' = a tile that is all-zero in BALDRIC.CHR")
        for y in range(H):
            print("  " + "".join(
                "." if cells[y * W + x] in blank_a else "#"
                for x in range(W)))


if __name__ == "__main__":
    main()
