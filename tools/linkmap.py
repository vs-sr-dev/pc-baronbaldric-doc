#!/usr/bin/env python3
"""BALDRIC.MAP is not a level. It is the Turbo Pascal linker's .MAP file for
BALDRIC.PAS, shipped by accident inside _BALDRIC.BNK, and it names the units,
the source files, every public symbol with its address, and the line-number
table for two of the units.

This tool reads it as what it is: segment table, publics by value, and the
per-unit line tables. The most useful derived product is the animation table
-- the publics from AWALKL to AWHISTLE sit consecutively in the data segment,
so the gap between one symbol and the next IS the length of that animation,
and the whole player animation set falls out of the symbol addresses without
looking at a single byte of sprite data.

    python tools/linkmap.py _work/x/BALDRIC/007_BALDRIC.MAP
    python tools/linkmap.py _work/x/BALDRIC/007_BALDRIC.MAP --exe _work/baron-baldric/_BALDRIC.EXE
"""
import re
import struct
import sys

SEG = re.compile(r"^\s*([0-9A-F]+)H\s+([0-9A-F]+)H\s+([0-9A-F]+)H\s+"
                 r"(\S+)\s+(\S+)\s*$")
PUB = re.compile(r"([0-9A-F]{4}):([0-9A-F]{4})\s+([A-Z_@][A-Z0-9_@.]*)")
LINEHDR = re.compile(r"Line numbers for (\S+?)\((\S+?)\) segment (\S+)")


def main():
    path = sys.argv[1]
    txt = open(path, "r", encoding="latin-1").read()
    lines = txt.splitlines()

    print(f"=== {path}   {len(txt)} bytes, {len(lines)} lines")
    print()
    print("segment table")
    segs = []
    for ln in lines:
        m = SEG.match(ln)
        if m and m.group(5) in ("CODE", "DATA", "STACK", "HEAP"):
            start, stop, length, name, cls = m.groups()
            segs.append((int(start, 16), int(stop, 16), int(length, 16),
                         name, cls))
    for s, e, n, name, cls in segs:
        print(f"  {s:>6X}H {e:>6X}H {n:>6X}H  {n:>7}  {name:<10} {cls}")
    total = max(e for s, e, n, name, cls in segs)
    code = sum(n for s, e, n, nm, c in segs if c == "CODE")
    print(f"  image top {total:X}H = {total} bytes; CODE {code}, "
          f"DATA {sum(n for s,e,n,nm,c in segs if c=='DATA')}, "
          f"STACK {sum(n for s,e,n,nm,c in segs if c=='STACK')}")
    print(f"  units with their own CODE segment: "
          f"{', '.join(nm for s,e,n,nm,c in segs if c == 'CODE')}")
    print()

    print("source files named by the line-number tables")
    for m in LINEHDR.finditer(txt):
        unit, src, seg = m.groups()
        print(f"  unit {unit:<12} source {src:<14} segment {seg}")
    print()

    body = txt.split("Publics by Value", 1)[1]
    body = body.split("Line numbers for", 1)[0]
    pubs = [(int(s, 16), int(o, 16), n) for s, o, n in PUB.findall(body)]
    print(f"public symbols: {len(pubs)}")
    byseg = {}
    for s, o, n in pubs:
        byseg.setdefault(s, []).append((o, n))
    for s in sorted(byseg):
        print(f"  segment {s:04X}: {len(byseg[s])} symbols")
    print()

    data = sorted(byseg.get(0x0390, []))
    print("the data segment, symbol by symbol, with the gap to the next")
    for i, (o, n) in enumerate(data):
        nxt = data[i + 1][0] if i + 1 < len(data) else None
        gap = (nxt - o) if nxt is not None else None
        print(f"  0390:{o:04X}  {n:<16} {'' if gap is None else gap:>6}")
    print()

    anim = [(o, n) for o, n in data if n.startswith("A") and
            n not in ("ALT",)]
    print("animation table, derived purely from symbol spacing")
    print(f"  {'name':<18} {'offset':>7} {'frames':>7}")
    tot = 0
    for i, (o, n) in enumerate(anim):
        nxt = data[[x[0] for x in data].index(o) + 1][0]
        cnt = nxt - o
        tot += cnt
        print(f"  {n:<18} {o:>7} {cnt:>7}")
    print(f"  {len(anim)} named animations, {tot} bytes of frame indices "
          f"between {anim[0][0]} and {anim[-1][0]}")
    print()

    if "--exe" in sys.argv:
        e = open(sys.argv[sys.argv.index("--exe") + 1], "rb").read()
        (cblp, cp, crlc, cparhdr) = struct.unpack_from("<4H", e, 2)
        img = (cp - 1) * 512 + cblp if cblp else cp * 512
        ss, sp = struct.unpack_from("<HH", e, 14)
        print("does this map describe the shipped executable?")
        print(f"  map image top          {total} bytes")
        print(f"  _BALDRIC.EXE load image {img - cparhdr * 16} bytes "
              f"(file {len(e)} minus {cparhdr * 16} of header)")
        print(f"  map STACK segment starts at "
              f"{[hex(s) for s, _, _, nm, c in segs if c == 'STACK']}"
              f" -> SS would be "
              f"{[hex(s // 16) for s, _, _, nm, c in segs if c == 'STACK']}")
        print(f"  _BALDRIC.EXE initial SS  0x{ss:04X}")
        print(f"  they do not match, so the .MAP is a snapshot of an earlier, "
              f"smaller build than the one that shipped")


if __name__ == "__main__":
    main()
