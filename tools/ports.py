#!/usr/bin/env python3
"""Which hardware the executables actually touch.

There are no driver files in this archive, so every device the game supports
is either linked into an executable or absent. The measurement is the x86
instruction that loads a port number: `BA imm16` (mov dx, imm16) immediately
before an `EC/ED` (in) or `EE/EF` (out), plus the short forms `E4/E5/E6/E7`
that carry an 8-bit port in the opcode itself.

A hit is evidence; a miss is also evidence, but weaker, which is why the
counts are printed for every port whether or not they are zero. Ports are
grouped by device so that "no Sound Blaster" and "no Mode X" are statements
with numbers attached rather than assertions.

    python tools/ports.py _work/baron-baldric/_BALDRIC.EXE
    python tools/ports.py _work/baron-baldric --all
"""
import os
import sys
from collections import Counter

GROUPS = [
    ("AdLib / OPL2", {0x388: "register select", 0x389: "data"}),
    ("Sound Blaster", {0x226: "DSP reset (base 220)", 0x22A: "DSP read",
                       0x22C: "DSP write", 0x22E: "read status",
                       0x236: "DSP reset (base 230)", 0x23C: "DSP write",
                       0x246: "DSP reset (base 240)", 0x24C: "DSP write",
                       0x256: "DSP reset (base 250)", 0x25C: "DSP write",
                       0x266: "DSP reset (base 260)"}),
    ("DMA controller", {0x00: "ch0 addr", 0x01: "ch0 count",
                        0x02: "ch1 addr", 0x03: "ch1 count",
                        0x0A: "mask", 0x0B: "mode", 0x0C: "clear ff",
                        0x83: "page ch1", 0x81: "page ch2",
                        0x82: "page ch3"}),
    ("PC speaker / PIT", {0x40: "timer 0", 0x42: "timer 2",
                          0x43: "timer control", 0x61: "speaker gate"}),
    ("VGA DAC", {0x3C6: "pel mask", 0x3C7: "pel read index",
                 0x3C8: "pel write index", 0x3C9: "pel data"}),
    ("VGA sequencer / GC (planar, Mode X)",
     {0x3C4: "sequencer index", 0x3C5: "sequencer data",
      0x3CE: "graphics ctrl index", 0x3CF: "graphics ctrl data",
      0x3D4: "CRTC index", 0x3D5: "CRTC data"}),
    ("VGA status / retrace", {0x3DA: "input status 1", 0x3BA: "mono status"}),
    ("EGA-only", {0x3C2: "misc output", 0x3CC: "misc read"}),
    ("Game port", {0x201: "joystick"}),
    ("Keyboard", {0x60: "data", 0x64: "status"}),
    ("PIC", {0x20: "master command", 0x21: "master mask",
             0xA0: "slave command", 0xA1: "slave mask"}),
]

IN8 = {0xE4, 0xE5}
OUT8 = {0xE6, 0xE7}
INDX = {0xEC, 0xED}
OUTDX = {0xEE, 0xEF}


def scan(b):
    """Return (strong, weak) Counters of port -> hits.

    strong = `BA imm16` (mov dx, imm16) with a dx-form in/out within 24
    bytes. Two specific opcodes in sequence; noise here is rare.

    weak = the one-byte-immediate forms E4/E5/E6/E7. These are single opcode
    bytes, so ANY occurrence of 0xE4..0xE7 in data, in a relocation table or
    in the middle of a longer instruction counts as a hit. On a 104 KB image
    that is hundreds of false positives and the counts must not be read as
    port accesses. They are printed only so that a genuinely absent device
    cannot hide behind a scan that was never run.
    """
    strong = Counter()
    weak = Counter()
    for i, x in enumerate(b[:-1]):
        if x in IN8 or x in OUT8:
            weak[b[i + 1]] += 1
    for i in range(len(b) - 3):
        if b[i] == 0xBA:
            port = b[i + 1] | (b[i + 2] << 8)
            w = b[i + 3:i + 27]
            if any(y in INDX or y in OUTDX for y in w):
                strong[port] += 1
    return strong, weak


def report(path):
    b = open(path, "rb").read()
    strong, weak = scan(b)
    print(f"=== {os.path.basename(path)}  {len(b)} bytes")
    print(f"    mov dx,imm16 + in/out sites: {sum(strong.values())}   "
          f"(the reliable signal)")
    print(f"    E4/E5/E6/E7 opcode bytes:    {sum(weak.values())}   "
          f"(mostly noise on an image this size -- see the docstring)")
    for label, ports in GROUPS:
        ns = sum(strong.get(p, 0) for p in ports)
        nw = sum(weak.get(p, 0) for p in ports)
        mark = "" if ns else "   <-- no reliable hit"
        print(f"    {label:<38} strong {ns:>3}  weak {nw:>4}{mark}")
        for p, name in sorted(ports.items()):
            if strong.get(p):
                print(f"        0x{p:03X}  {name:<24} x{strong[p]}")
    known = {p for _, g in GROUPS for p in g}
    other = [(p, n) for p, n in strong.items() if p not in known]
    other.sort(key=lambda t: -t[1])
    print(f"    reliable hits on ports not in any group: {len(other)}")
    for p, n in other[:16]:
        print(f"        0x{p:04X} x{n}")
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
