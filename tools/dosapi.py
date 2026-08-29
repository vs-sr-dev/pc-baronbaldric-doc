#!/usr/bin/env python3
"""Which DOS and BIOS services the executables call, with an eye on one
specific question: does anything in this game read a date?

A shareware expiry fence or an anti-tamper check has to ask the system what
day it is, which on MS-DOS means INT 21h function 2Ah (get system date) or
function 57h (get/set a file's date stamp). Both are reached by loading AH
and issuing INT 21h, so the measurement is `B4 xx` (mov ah, imm8) or
`B8 xx xx` (mov ax, imm16) followed by `CD 21` within a short window.

The same scan reports the video mode set through INT 10h function 00h, which
is how 320x200x256 either is or is not requested.

    python tools/dosapi.py _work/baron-baldric --all
"""
import os
import sys
from collections import Counter

DOS = {
    0x09: "print $-string", 0x25: "set interrupt vector",
    0x2A: "GET SYSTEM DATE", 0x2B: "set system date",
    0x2C: "get system time", 0x35: "get interrupt vector",
    0x3C: "create file", 0x3D: "open file", 0x3E: "close file",
    0x3F: "read file", 0x40: "write file", 0x41: "delete file",
    0x42: "seek", 0x44: "ioctl", 0x48: "allocate memory",
    0x49: "free memory", 0x4A: "resize memory block",
    0x4B: "EXEC (load and run a program)", 0x4C: "terminate",
    0x4D: "get child return code", 0x56: "rename",
    0x57: "GET/SET FILE DATE STAMP",
}
BIOS10 = {0x00: "set video mode", 0x0F: "get video mode",
          0x10: "palette / DAC", 0x13: "write string"}


def scan(b, intno):
    """(function number -> count) for `mov ah,imm8` or `mov ax,imm16`
    followed by CD <intno> within 40 bytes."""
    out = Counter()
    ax = Counter()
    for i in range(len(b) - 2):
        fn = None
        if b[i] == 0xB4:
            fn = b[i + 1]
            w = b[i + 2:i + 42]
        elif b[i] == 0xB8:
            fn = b[i + 2]
            w = b[i + 3:i + 43]
            axv = b[i + 1] | (b[i + 2] << 8)
        else:
            continue
        for j in range(len(w) - 1):
            if w[j] == 0xCD and w[j + 1] == intno:
                out[fn] += 1
                if b[i] == 0xB8:
                    ax[axv] += 1
                break
    return out, ax


def report(path):
    b = open(path, "rb").read()
    print(f"=== {os.path.basename(path)}  {len(b)} bytes")
    n21 = b.count(b"\xcd\x21")
    n10 = b.count(b"\xcd\x10")
    n13 = b.count(b"\xcd\x13")
    n16 = b.count(b"\xcd\x16")
    n33 = b.count(b"\xcd\x33")
    print(f"    raw INT byte pairs: 21h x{n21}  10h x{n10}  13h x{n13}  "
          f"16h x{n16}  33h x{n33}")
    fn, _ = scan(b, 0x21)
    print(f"    INT 21h functions reachable from a nearby mov ah/ax: "
          f"{len(fn)} distinct")
    for f, c in sorted(fn.items()):
        name = DOS.get(f)
        if name:
            print(f"        AH={f:02X}h  {name:<32} x{c}")
    for want, label in ((0x2A, "get system date"),
                        (0x57, "get/set file date stamp"),
                        (0x2B, "set system date")):
        print(f"    {label:<26} AH={want:02X}h: "
              f"{fn.get(want, 0)} sites   "
              f"{'PRESENT' if fn.get(want) else 'not found'}")
    f10, ax10 = scan(b, 0x10)
    print(f"    INT 10h functions: " +
          (", ".join(f"AH={f:02X}h x{c}" for f, c in sorted(f10.items())[:12])
           or "none"))
    modes = [(v & 0xFF, c) for v, c in ax10.items() if (v >> 8) == 0x00]
    print(f"    video modes requested via AX=00xxh: " +
          (", ".join(f"0x{m:02X} x{c}" for m, c in sorted(modes)) or "none"))
    print(f"    INT 13h (raw disk) sites: {n13}"
          + ("   <-- worth a look" if n13 else "   <-- no disk-level check"))
    print()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    t = args[0] if args else "_work/baron-baldric"
    if os.path.isdir(t):
        for f in sorted(os.listdir(t)):
            if f.upper().endswith(".EXE"):
                report(os.path.join(t, f))
    else:
        report(t)


if __name__ == "__main__":
    main()
