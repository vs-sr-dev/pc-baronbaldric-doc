#!/usr/bin/env python3
"""The ten HIT*.BIN members are 8086 machine code, loaded as data and called.

This is not a disassembler. It counts the specific instruction encodings that
make the shape of these blobs legible, all of which are fixed-length and
unambiguous in the 8086 encoding:

    83 F9 ib        cmp cx, imm8            (sign-extended)
    81 FA iw        cmp dx, imm16
    83 FA ib        cmp dx, imm8
    B1 ib           mov cl, imm8
    B4 ib           mov ah, imm8
    E9 iw           jmp near
    75 ib / 74 ib   jne / je short
    CB              retf
    EB ib           jmp short

A blob that is a compare-and-return dispatch table will be almost entirely
those, and the count of `cmp dx` sites is the number of cases it handles.

    python tools/hitcode.py _work/x/BALDRIC
"""
import os
import sys
from collections import Counter


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "_work/x/BALDRIC"
    files = sorted(f for f in os.listdir(d) if f.upper().endswith(".BIN"))
    print(f"{'member':<18} {'size':>6} {'cmp dx':>7} {'cmp cx':>7} "
          f"{'mov cl':>7} {'mov ah':>7} {'jmp near':>9} {'retf':>5} "
          f"{'covered':>8}")
    tot = 0
    for f in files:
        b = open(os.path.join(d, f), "rb").read()
        tot += len(b)
        cmpdx = sum(1 for i in range(len(b) - 3)
                    if b[i] == 0x81 and b[i + 1] == 0xFA)
        cmpdx8 = sum(1 for i in range(len(b) - 2)
                     if b[i] == 0x83 and b[i + 1] == 0xFA)
        cmpcx = sum(1 for i in range(len(b) - 2)
                    if b[i] == 0x83 and b[i + 1] == 0xF9)
        movcl = sum(1 for i in range(len(b) - 1) if b[i] == 0xB1)
        movah = sum(1 for i in range(len(b) - 1) if b[i] == 0xB4)
        jmpn = sum(1 for i in range(len(b) - 2) if b[i] == 0xE9)
        retf = b.count(b"\xcb")
        # crude coverage: bytes consumed if we assume the blob is only these
        cov = (cmpdx * 4 + cmpdx8 * 3 + cmpcx * 3 + movcl * 2 + movah * 2 +
               jmpn * 3 + retf)
        print(f"{f:<18} {len(b):>6} {cmpdx + cmpdx8:>7} {cmpcx:>7} "
              f"{movcl:>7} {movah:>7} {jmpn:>9} {retf:>5} "
              f"{cov / len(b) * 100:>7.1f}%")
    print()
    print(f"{len(files)} members, {tot} bytes total")
    print()
    print("every member starts with the same three bytes and ends with retf:")
    for f in files:
        b = open(os.path.join(d, f), "rb").read()
        print(f"  {f:<18} head {' '.join(f'{x:02X}' for x in b[:5])}"
              f"   tail {' '.join(f'{x:02X}' for x in b[-6:])}")
    print()
    print("the dx values each blob compares against (its case labels):")
    for f in files:
        b = open(os.path.join(d, f), "rb").read()
        vals = []
        for i in range(len(b) - 3):
            if b[i] == 0x81 and b[i + 1] == 0xFA:
                vals.append(b[i + 2] | (b[i + 3] << 8))
            elif b[i] == 0x83 and b[i + 1] == 0xFA:
                vals.append(b[i + 2])
        vals = sorted(set(vals))
        print(f"  {f:<18} {len(vals):>3} distinct, "
              f"range {min(vals)}..{max(vals)}: {vals[:14]}"
              + (" ..." if len(vals) > 14 else ""))
    print()
    cl = Counter()
    for f in files:
        b = open(os.path.join(d, f), "rb").read()
        for i in range(len(b) - 1):
            if b[i] == 0xB1:
                cl[b[i + 1]] += 1
    print(f"values loaded into CL across all ten blobs (the return codes): "
          f"{sorted(cl.items())}")

    # Are the dx values cell indices into a 70 x 50 level map?
    print()
    print("dx values tested against the 70 x 50 = 3500-cell level grid")
    lev = {}
    for f in os.listdir(d):
        u = f.upper().split("_")[-1]
        if u.startswith("LEV") and u.endswith(".MAP"):
            lev[int(u[3:-4])] = open(os.path.join(d, f), "rb").read()[4:3504]
    blank = {i for i in range(140)
             if not any(open(os.path.join(d, "003_BALDRIC.CHR"),
                             "rb").read()[i * 256:(i + 1) * 256])}
    allv = 0
    inr = 0
    print(f"  {'blob':<14} {'level':<7} {'values':>7} {'< 3500':>7} "
          f"{'max':>6} {'on blank tile':>14} {'level blank%':>13}")
    for f in files:
        n = int(f.upper().split("HIT")[1].split(".")[0])
        b = open(os.path.join(d, f), "rb").read()
        v = set()
        for i in range(len(b) - 3):
            if b[i] == 0x81 and b[i + 1] == 0xFA:
                v.add(b[i + 2] | (b[i + 3] << 8))
            elif b[i] == 0x83 and b[i + 1] == 0xFA:
                v.add(b[i + 2])
        v = sorted(v)
        allv += len(v)
        inr += sum(1 for x in v if x < 3500)
        m = lev.get(n)
        onb = sum(1 for x in v if x < 3500 and m[x] in blank) if m else 0
        pct = (sum(1 for c in m if c in blank) / len(m) * 100) if m else 0
        print(f"  {f:<14} LEV{n:<4} {len(v):>7} "
              f"{sum(1 for x in v if x < 3500):>7} {max(v):>6} "
              f"{onb:>14} {pct:>12.1f}%")
    print(f"  total {allv} distinct dx values, {inr} of them below 3500 "
          f"({inr / allv * 100:.1f} %)")
    print("  NOTE: the 'on blank tile' column is NOT evidence. Around 71 % of")
    print("  every level is the blank tile anyway, so hitting it at that rate")
    print("  is what chance predicts. The decisive column is '< 3500'.")


if __name__ == "__main__":
    main()
