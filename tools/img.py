#!/usr/bin/env python3
"""Geometry of every graphic member in the three containers, derived from the
data rather than guessed.

Three shapes turn up, and each is self-checking:

  chain   a run of images, each  [w:uint16][h:uint16][w*h bytes]  with one
          byte per pixel and no compression. The walk either ends exactly on
          the member length or the hypothesis is wrong.
  grid    a headerless array of fixed-size cells: the member length divides
          exactly by cell area. Fonts are 8 x 8, tiles are 16 x 16.
  rle     a full screen encoded as (value, count) byte pairs. The decode
          fills 64000 bytes = 320 x 200 and stops; a run that would overshoot
          is clipped, which is why some members decode a few bytes past.
  pal     768 bytes = 256 x RGB. Every component <= 63 means the six-bit VGA
          DAC rather than eight-bit colour.

    python tools/img.py _work/x
    python tools/img.py _work/x --art BALDRIC/003_BALDRIC.CHR:16:16:0
"""
import os
import struct
import sys
from collections import Counter

RLE_MEMBERS = (".INT", ".OPR", ".KEY")
CHAIN_MEMBERS = (".ICO", ".BBK")
GRID = {".FNT": (8, 8), ".CHR": (16, 16)}


def chain(b):
    p = 0
    out = []
    while p + 4 <= len(b):
        w, h = struct.unpack_from("<HH", b, p)
        if w == 0 or h == 0 or p + 4 + w * h > len(b):
            return out, p, False
        out.append((p, w, h))
        p += 4 + w * h
    return out, p, p == len(b)


def rle(b, cap=64000):
    out = bytearray()
    i = 0
    while i + 1 < len(b) and len(out) < cap:
        out += bytes([b[i]]) * b[i + 1]
        i += 2
    return out, i


def art(cells, w, h, idx, pal=None):
    ramp = " .:-=+*#%@"
    d = cells[idx * w * h:(idx + 1) * w * h]
    for y in range(h):
        row = d[y * w:(y + 1) * w]
        print("      |" + "".join(
            "." if v == 0 else ramp[min(9, 1 + v * 9 // 255)] for v in row)
            + "|")


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "_work/x"
    if "--art" in sys.argv:
        spec = sys.argv[sys.argv.index("--art") + 1]
        path, w, h, idx = spec.split(":")
        b = open(os.path.join(root, path), "rb").read()
        w, h, idx = int(w), int(h), int(idx)
        print(f"{path} cell {idx} of {len(b) // (w * h)}, {w} x {h}")
        art(b, w, h, idx)
        return

    for d in sorted(os.listdir(root)):
        dp = os.path.join(root, d)
        if not os.path.isdir(dp):
            continue
        print(f"=== {d}")
        for f in sorted(os.listdir(dp)):
            b = open(os.path.join(dp, f), "rb").read()
            up = f.upper()
            ext = "." + up.rsplit(".", 1)[-1] if "." in up else ""

            if ext == ".PAL" or up.endswith(".BWP"):
                n = len(b) // 3
                mx = max(b)
                grey = sum(1 for i in range(n)
                           if b[3 * i] == b[3 * i + 1] == b[3 * i + 2])
                print(f"  pal   {f:<22} {len(b):>7}  {n} entries  max={mx:>2}  "
                      f"{'6-bit VGA DAC' if mx <= 63 else '8-bit'}  "
                      f"{grey} greyscale entries")

            elif ext in RLE_MEMBERS:
                out, used = rle(b)
                print(f"  rle   {f:<22} {len(b):>7}  -> {len(out)} bytes "
                      f"({len(out) / 64000:.4f} x 320x200), consumed "
                      f"{used}/{len(b)}, ratio {len(b) / 64000:.3f}, "
                      f"{len(set(out))} distinct indices")

            elif ext in CHAIN_MEMBERS:
                ents, end, ok = chain(b)
                sizes = Counter((w, h) for _, w, h in ents)
                px = sum(w * h for _, w, h in ents)
                print(f"  chain {f:<22} {len(b):>7}  {len(ents)} images, "
                      f"end {end}/{len(b)} {'EXACT' if ok else 'MISMATCH'}, "
                      f"{px} pixels")
                print(f"        sizes: " + ", ".join(
                    f"{w}x{h} x{n}" for (w, h), n in sizes.most_common(8)))

            elif ext == ".FNT" and chain(b)[2]:
                ents, end, ok = chain(b)
                sizes = Counter((w, h) for _, w, h in ents)
                print(f"  chain {f:<22} {len(b):>7}  {len(ents)} glyphs, "
                      f"end {end}/{len(b)} EXACT, sizes: " + ", ".join(
                          f"{w}x{h} x{n}" for (w, h), n in sizes.most_common(4)))

            elif ext in GRID:
                cw, ch = GRID[ext]
                area = cw * ch
                n, rem = divmod(len(b), area)
                blank = sum(1 for i in range(n)
                            if not any(b[i * area:(i + 1) * area]))
                print(f"  grid  {f:<22} {len(b):>7}  {n} cells of {cw}x{ch} "
                      f"(remainder {rem}), {blank} all-zero, "
                      f"{len(set(b))} distinct indices")

            else:
                print(f"  ----  {f:<22} {len(b):>7}  not a graphic shape "
                      f"handled here")
        print()


if __name__ == "__main__":
    main()
