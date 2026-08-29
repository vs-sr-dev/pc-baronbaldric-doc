#!/usr/bin/env python3
"""Parse the two documented Windows 3.x formats in this DOS game:
BALDRIC.PIF (Program Information File) and BALDRIC.ICO (icon resource).

Both are published layouts, so every field here is read rather than guessed,
and the point of the exercise is that a PIF states the program name, the
window title, the working directory, the memory requirements and the video
and multitasking flags -- a dozen assertions that can be checked against the
rest of the archive.

    python tools/pifico.py _work/baron-baldric/BALDRIC.PIF
    python tools/pifico.py _work/baron-baldric/BALDRIC.ICO
"""
import struct
import sys


def s(b):
    return b.split(b"\x00")[0].decode("latin-1").rstrip()


def pif(b):
    print(f"file size                {len(b)}")
    print()
    print("-- standard section, 369 bytes --")
    print(f"0x000 reserved            0x{b[0]:02X}")
    print(f"0x001 checksum            0x{b[1]:02X}")
    print(f"0x002 window title        {s(b[2:32])!r}")
    mx, mn = struct.unpack_from("<HH", b, 0x20)
    print(f"0x020 max memory          {mx} KB")
    print(f"0x022 min memory          {mn} KB")
    print(f"0x024 program path        {s(b[0x24:0x63])!r}")
    print(f"0x063 ms-dos flags        0x{b[0x63]:02X}")
    print(f"0x064 default directory   {s(b[0x64:0x84])!r}")
    print(f"0x084 program parameters  {s(b[0x84:0xA5])!r}")
    print(f"0x0A5 screen exchange     0x{b[0xA5]:02X}")
    print(f"0x0A6 close on exit etc   0x{b[0xA6]:02X}")
    print(f"0x0A7 shortcut key scan   {b[0xA7]}")
    print(f"0x0A8 shortcut shift      0x{b[0xA8]:02X}")
    print(f"0x0A9 flags1              0x{b[0xA9]:02X}")
    print(f"0x0AA flags2              0x{b[0xAA]:02X}")
    print(f"0x0AB shortcut key        0x{b[0xAB]:02X}")
    print(f"0x0AC video/other flags   0x{b[0xAC]:02X}")
    print(f"0x0AD..0x170 rest         {b[0xAD:0x171].count(0)} zero bytes "
          f"of {0x171 - 0xAD}")
    print("      hex 0xA5..0xB0       " +
          " ".join(f"{x:02X}" for x in b[0xA5:0xB1]))

    print()
    print("-- extension sections --")
    p = 0x171
    total = 0x171
    while p + 22 <= len(b):
        name = s(b[p:p + 16])
        nxt, doff, dlen = struct.unpack_from("<HHH", b, p + 16)
        print(f"0x{p:03X} name {name!r:<20} next=0x{nxt:04X} "
              f"data=0x{doff:04X} len={dlen}")
        # the PIFEX header's "data" IS the 369-byte standard section, so it
        # must not be counted twice
        total += 22 + (dlen if not name.startswith("MICROSOFT") else 0)
        if dlen:
            d = b[doff:doff + dlen]
            print("      data " + " ".join(f"{x:02X}" for x in d[:64]))
            if name.startswith("WINDOWS 386"):
                w = struct.unpack_from("<12H", d, 0)
                print(f"      386: maxmem={w[0]} reqmem={w[1]} "
                      f"fgprio={w[2]} bgprio={w[3]} emsmax={w[4]} "
                      f"emsmin={w[5]} xmsmax={w[6]} xmsmin={w[7]}")
                print(f"      386: flags {w[8]:04X} {w[9]:04X} "
                      f"{w[10]:04X} {w[11]:04X}")
            if name.startswith("WINDOWS 286"):
                w = struct.unpack_from("<3H", d, 0)
                print(f"      286: xmsmin={w[0]} xmsmax={w[1]} "
                      f"flags=0x{w[2]:04X}")
        if nxt == 0xFFFF:
            break
        p = nxt
    print()
    print(f"369 + section headers + section data = {total} of {len(b)}  "
          f"{'EXACT' if total == len(b) else 'MISMATCH'}")


def ico(b):
    rt, ty, n = struct.unpack_from("<HHH", b, 0)
    print(f"file size                {len(b)}")
    print(f"ICONDIR reserved={rt} type={ty} count={n}")
    off = 6
    for i in range(n):
        w, h, nc, r1, planes, bpp, sz, ofs = struct.unpack_from(
            "<BBBBHHII", b, off + i * 16)
        print(f"  entry {i}: {w or 256} x {h or 256}, {nc or 256} colours, "
              f"planes {planes}, bpp {bpp}, {sz} bytes at {ofs}")
        hs, hw, hh, hp, hb, comp, isz = struct.unpack_from(
            "<IiiHHII", b, ofs)
        print(f"    BITMAPINFOHEADER size={hs} w={hw} h={hh} "
              f"(mask doubles it) planes={hp} bpp={hb} compression={comp} "
              f"image={isz}")
        pal = 1 << hb
        pofs = ofs + hs
        print(f"    palette {pal} entries at {pofs}")
        for j in range(pal):
            bl, g, r, a = b[pofs + j * 4:pofs + j * 4 + 4]
            print(f"      {j:>2}  #{r:02X}{g:02X}{bl:02X}  a={a}")
        xor = pofs + pal * 4
        rowb = (hw * hb + 31) // 32 * 4
        xlen = rowb * (hh // 2)
        andb = (hw + 31) // 32 * 4
        alen = andb * (hh // 2)
        print(f"    XOR mask {xlen} bytes at {xor} "
              f"({rowb} bytes/row x {hh // 2} rows)")
        print(f"    AND mask {alen} bytes at {xor + xlen} "
              f"({andb} bytes/row x {hh // 2} rows)")
        print(f"    6 + 16 + {hs} + {pal * 4} + {xlen} + {alen} = "
              f"{6 + 16 + hs + pal * 4 + xlen + alen}")
        used = set()
        for y in range(hh // 2):
            row = b[xor + y * rowb: xor + y * rowb + rowb]
            for by in row[:(hw * hb + 7) // 8]:
                used.add(by >> 4)
                used.add(by & 15)
        print(f"    distinct palette indices used in XOR mask: "
              f"{len(used)} -> {sorted(used)}")
        amask = b[xor + xlen: xor + xlen + alen]
        opaque = sum(bin(~x & 0xFF).count("1") for x in amask)
        print(f"    AND mask: {opaque} of {hw * (hh // 2)} pixels opaque")
        print()
        print("    XOR mask as ASCII art (bottom-up rows reversed):")
        for y in range(hh // 2 - 1, -1, -1):
            row = b[xor + y * rowb: xor + y * rowb + rowb]
            am = amask[y * andb: y * andb + andb]
            line = ""
            for x in range(hw):
                bit = (am[x // 8] >> (7 - x % 8)) & 1
                px = (row[x // 2] >> 4) if x % 2 == 0 else (row[x // 2] & 15)
                line += " " if bit else "0123456789ABCDEF"[px]
            print("      |" + line + "|")


def main():
    p = sys.argv[1]
    b = open(p, "rb").read()
    print(f"=== {p}")
    if p.lower().endswith(".pif"):
        pif(b)
    else:
        ico(b)


if __name__ == "__main__":
    main()
