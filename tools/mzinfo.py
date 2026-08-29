#!/usr/bin/env python3
"""MZ header arithmetic, relocation table, overlay detection, packer signature
scan and entry-point disassembly bytes for DOS executables.

Everything here is derived from the file; nothing is assumed from the
extension. The packer scan is deliberately reported as "N magics, M hits"
because a scan that finds nothing proves nothing -- the header arithmetic and
the entropy of the region past the entry point are the real evidence.

    python tools/mzinfo.py _work/hero-quest/QUEST.EXE
"""
import math
import struct
import sys
from collections import Counter

# Signatures as they appear in the packed image, with the region they live in.
MAGICS = [
    (b"LZ09",              "LZEXE 0.90"),
    (b"LZ91",              "LZEXE 0.91"),
    (b"PKLITE",            "PKLITE (banner)"),
    (b"PKlite",            "PKLITE (banner, mixed case)"),
    (b"RB",                "EXEPACK (rb marker at ip-2)"),
    (b"diet",              "DIET"),
    (b"TINYPROG",          "TINYPROG"),
    (b"PROPACK",           "Rob Northen PROPACK"),
    (b"WWPACK",            "WWPACK"),
    (b"aPLib",             "aPLib"),
    (b"UPX!",              "UPX"),
    (b"$Id: LZO",          "LZO"),
    (b"COMPACK",           "COMPACK"),
    (b"KVM",               "Knowledge Dynamics"),
    (b"AIN",               "AIN"),
    (b"Copyright (C) 1990-1992 PKWARE", "PKLITE copyright"),
    (b"Fabrice Bellard",   "LZEXE author"),
]


def entropy(b):
    if not b:
        return 0.0
    c = Counter(b)
    n = len(b)
    return -sum((v / n) * math.log2(v / n) for v in c.values())


def main(path):
    b = open(path, "rb").read()
    print(f"file                 {path}")
    print(f"file size            {len(b)}")
    sig = b[:2]
    print(f"signature            {sig!r}")
    if sig not in (b"MZ", b"ZM"):
        print("not an MZ image")
        return

    (e_magic, e_cblp, e_cp, e_crlc, e_cparhdr, e_minalloc, e_maxalloc,
     e_ss, e_sp, e_csum, e_ip, e_cs, e_lfarlc, e_ovno) = struct.unpack_from(
        "<14H", b, 0)

    hdr = e_cparhdr * 16
    # image size in bytes as declared by the header
    if e_cblp == 0:
        img = e_cp * 512
    else:
        img = (e_cp - 1) * 512 + e_cblp
    overlay = len(b) - img

    print()
    print(f"e_cblp   bytes on last page   {e_cblp:>6}  0x{e_cblp:04X}")
    print(f"e_cp     pages of 512         {e_cp:>6}  0x{e_cp:04X}")
    print(f"e_crlc   relocations          {e_crlc:>6}  0x{e_crlc:04X}")
    print(f"e_cparhdr header paragraphs   {e_cparhdr:>6}  = {hdr} bytes")
    print(f"e_minalloc paragraphs         {e_minalloc:>6}  = {e_minalloc*16} bytes")
    print(f"e_maxalloc paragraphs         {e_maxalloc:>6}  = {e_maxalloc*16} bytes")
    print(f"e_ss:e_sp  initial stack      {e_ss:04X}:{e_sp:04X}")
    print(f"e_csum   checksum             {e_csum:>6}  0x{e_csum:04X}")
    print(f"e_cs:e_ip  entry point        {e_cs:04X}:{e_ip:04X}")
    print(f"e_lfarlc reloc table offset   {e_lfarlc:>6}  0x{e_lfarlc:04X}")
    print(f"e_ovno   overlay number       {e_ovno:>6}")
    print()
    print(f"declared image size  {img}")
    print(f"actual file size     {len(b)}")
    print(f"overlay past image   {overlay}"
          + ("   <-- data appended past the load image" if overlay > 0 else ""))
    print(f"load image (no hdr)  {img - hdr}")
    print(f"header bytes         {hdr}")

    # entry point file offset
    ep = hdr + e_cs * 16 + e_ip
    print()
    print(f"entry point file off 0x{ep:X} ({ep})")
    if 0 <= ep < len(b):
        print("entry bytes          " + " ".join(f"{x:02X}" for x in b[ep:ep + 32]))
    else:
        print("entry point lies outside the file")

    # relocations
    print()
    if e_crlc:
        rel = []
        for i in range(e_crlc):
            o = e_lfarlc + i * 4
            if o + 4 > len(b):
                break
            off, seg = struct.unpack_from("<HH", b, o)
            rel.append((seg, off))
        segs = Counter(s for s, _ in rel)
        print(f"relocations read     {len(rel)} of {e_crlc}")
        print(f"distinct reloc segs  {len(segs)}")
        print(f"highest reloc seg    0x{max(segs):04X}" if segs else "")
        print(f"first 8              " +
              ", ".join(f"{s:04X}:{o:04X}" for s, o in rel[:8]))
    else:
        print("relocations          none (0) -- a packed image or a .COM-alike")

    # packer magics
    print()
    hits = []
    for m, name in MAGICS:
        i = b.find(m)
        while i != -1:
            hits.append((i, m, name))
            i = b.find(m, i + 1)
    print(f"packer magic scan    {len(MAGICS)} signatures, {len(hits)} hits")
    for off, m, name in hits[:40]:
        print(f"  0x{off:06X}  {m!r:<34} {name}")
    if not hits:
        print("  none -- which proves nothing on its own; see the entropy below")

    # entropy profile in 4 KiB windows
    print()
    print("entropy profile, 4096-byte windows")
    w = 4096
    for i in range(0, len(b), w):
        chunk = b[i:i + w]
        mark = ""
        if i <= ep < i + w:
            mark = "  <-- entry point"
        if i <= hdr < i + w and i != 0:
            mark += "  <-- end of header"
        print(f"  0x{i:06X}  {len(chunk):>5}  {entropy(chunk):.3f}{mark}")
    print(f"  whole file          {entropy(b):.3f}")

    # zero runs
    print()
    longest = cur = 0
    at = pos = 0
    for i, x in enumerate(b):
        if x == 0:
            if cur == 0:
                pos = i
            cur += 1
            if cur > longest:
                longest, at = cur, pos
        else:
            cur = 0
    print(f"longest zero run     {longest} bytes at 0x{at:X}")
    print(f"zero bytes total     {b.count(0)} ({b.count(0)/len(b)*100:.2f} %)")


if __name__ == "__main__":
    main(sys.argv[1])
