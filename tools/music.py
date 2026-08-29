#!/usr/bin/env python3
"""The eleven 'AmBk' members and the 77-byte instrument file.

MUSIC.DTA and DT0..DT9 all open with the four ASCII bytes `AmBk` followed by
eight bytes of header and an eight-character name field. The header's last
word, read high byte first, is the length of everything after the twelve-byte
header -- which closes on the member length for all eleven members, and is
the reason the field order is claimed to be big-endian rather than assumed.
The same high-byte-first order turns up in the level headers, so it is a house
convention and not a one-off.

The body is a stream of two-byte events. This tool does not claim to know what
the two bytes mean; it measures their distributions, which is what a claim
would have to be built on.

BALDRIC.INS is 77 bytes = 7 x 11, and 11 bytes is the size of the standard
OPL2 instrument definition (two operators of five registers plus the
feedback/connection byte).

    python tools/music.py _work/x/BALDRIC
"""
import os
import sys
from collections import Counter


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "_work/x/BALDRIC"
    names = [f for f in sorted(os.listdir(d))
             if open(os.path.join(d, f), "rb").read(4) == b"AmBk"]
    print(f"members whose first four bytes are 'AmBk': {len(names)}")
    print()
    print(f"{'member':<18} {'size':>7} {'w1':>6} {'w2':>6} {'w3':>6} "
          f"{'w4=len':>7} {'12+len':>7}  name      events")
    bodies = {}
    for f in names:
        b = open(os.path.join(d, f), "rb").read()
        w = [int.from_bytes(b[4 + 2 * i:6 + 2 * i], "big") for i in range(4)]
        nm = b[12:20].decode("latin-1")
        body = b[20:]
        bodies[f] = body
        print(f"{f:<18} {len(b):>7} {w[0]:>6} {w[1]:>6} {w[2]:>6} "
              f"{w[3]:>7} {12 + w[3]:>7}  {nm!r:<10} {len(body) // 2}")
    print()
    print("the fourth header word equals (member length - 12) for "
          f"{sum(1 for f in names if int.from_bytes(open(os.path.join(d, f), 'rb').read()[10:12], 'big') == os.path.getsize(os.path.join(d, f)) - 12)}"
          f" of {len(names)} members")
    print()

    for f in names:
        body = bodies[f]
        a = Counter(body[0::2])
        c = Counter(body[1::2])
        print(f"{f:<18} events {len(body) // 2:>5}  "
              f"byte A range {min(a)}..{max(a)} ({len(a)} distinct)  "
              f"byte B range {min(c)}..{max(c)} ({len(c)} distinct)")
    print()
    print("byte-A histogram of MUSIC.DTA (the long one):")
    f = [n for n in names if "MUSIC" in n.upper()][0]
    for k, v in sorted(Counter(bodies[f][0::2]).items()):
        print(f"  {k:>3}  x{v}")
    print()
    print("byte-B histogram of MUSIC.DTA, top 20:")
    for k, v in Counter(bodies[f][1::2]).most_common(20):
        print(f"  {k:>3} (0x{k:02X})  x{v}")
    print()
    rest = Counter()
    for f in names:
        if "MUSIC" not in f.upper():
            rest.update(bodies[f][0::2])
    print("byte-A histogram across DT0..DT9:")
    for k, v in sorted(rest.items()):
        print(f"  {k:>3}  x{v}")

    ins = [f for f in os.listdir(d) if f.upper().endswith(".INS")]
    if ins:
        b = open(os.path.join(d, ins[0]), "rb").read()
        print()
        print(f"{ins[0]}: {len(b)} bytes")
        for n in (11, 13, 7, 16):
            q, r = divmod(len(b), n)
            print(f"  {len(b)} / {n} = {q} remainder {r}"
                  + ("   <-- exact" if r == 0 else ""))
        print("  as 7 records of 11 bytes (the OPL2 instrument size):")
        for i in range(len(b) // 11):
            print(f"    {i}  " + " ".join(f"{x:02X}"
                                          for x in b[i * 11:(i + 1) * 11]))


if __name__ == "__main__":
    main()
