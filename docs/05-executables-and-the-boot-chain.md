# Four executables, none of them packed, and a launcher of exactly 4,096 bytes

`BALDRIC.EXE` 4,096 · `CONFIG.EXE` 54,560 · `INTRO.EXE` 64,928 ·
`_BALDRIC.EXE` 104,560. Three of them have a container with the same stem;
one does not, and that one is the smallest and the one the user types.

```
python tools/mzinfo.py _work/baron-baldric/_BALDRIC.EXE
```

## The headers, side by side

| field | BALDRIC.EXE | CONFIG.EXE | INTRO.EXE | _BALDRIC.EXE |
|---|---|---|---|---|
| file size | 4,096 | 54,560 | 64,928 | 104,560 |
| `e_cblp` bytes on last page | 0 | 288 | 416 | 112 |
| `e_cp` pages of 512 | 8 | 107 | 127 | 205 |
| **declared image** | **4,096** | **54,560** | **64,928** | **104,560** |
| **overlay past image** | **0** | **0** | **0** | **0** |
| `e_crlc` relocations | 32 | 1,997 | 2,121 | 3,291 |
| `e_cparhdr` header | 160 B | 8,016 B | 8,512 B | 13,200 B |
| load image | 3,936 | 46,544 | 56,416 | 91,360 |
| `e_minalloc` | 102 par = 1,632 B | 2,457 par = 39,312 B | 2,465 par = 39,440 B | 3,445 par = 55,120 B |
| `e_maxalloc` | **102 par = 1,632 B** | 32,000 par = 512,000 B | 32,000 par = 512,000 B | 36,875 par = 590,000 B |
| `e_ss:e_sp` | 011C:**0400** | 10F6:**4000** | 1367:**4000** | 1FC3:**4000** |
| `e_cs:e_ip` | 0000:0095 | 0000:0823 | 0000:25CF | 0000:9BCF |
| `e_lfarlc` | 0x001C | 0x001C | 0x001C | 0x001C |

Four things fall out of that table before any string is read.

**Nothing is packed.** Every one of the four carries a full relocation table —
32, 1,997, 2,121 and 3,291 entries — and a packed image has zero relocations
because the stub relocates the payload itself after decompressing it. The
declared image size equals the file size to the byte in all four cases, so
there is no appended payload either. This was predicted the other way round
([00, P3.3 and P3.4](00-predictions.md)): a 1993 floppy release with a
megabyte of assets looked like exactly the kind of product that would have run
LZEXE over its executables, and it did not. The magic scan agrees, and on its
own would have proved nothing:

```
packer magic scan    17 signatures, 0 hits
  none -- which proves nothing on its own; see the entropy below
```

The relocation counts are the evidence; the empty scan is a footnote.

**Nothing has an overlay.** `overlay past image = 0` four times over, and
`e_ovno = 0`. The containers are the overlay mechanism: code stays resident and
data is streamed from `.BNK` files
([06](06-the-bnk-container.md)). Turbo Pascal's overlay system is *linked in* —
`OVRCODELIST`, `OVRHEAPSIZE`, `OVRHEAPORG` and six more of its variables are in
the symbol table ([07](07-the-linker-map.md)) — but those live in the `System`
unit of every Turbo Pascal 6 and 7 program whether overlays are used or not, so
their presence is not evidence. The absence of any `.OVR` file, and of any
overlay past the image, is.

**All four are Turbo Pascal.** Three signatures agree. The entry point in every
one is a run of `9A` far calls — Turbo Pascal's unit-initialisation chain:

```
_BALDRIC.EXE entry bytes  9A 00 00 BB 14  9A 0D 00 59 14  9A 9F 31 35 11  ...
```

The runtime error table is present in all four (`Runtime error `, ` at `, and
the numbered list from `Invalid DOS function code` through
`Overlay manager not installed`), and so is the copyright string
(`Portions Copyright (c) 1983,90 Borland` in the launcher, `1983,92` in the
other three — the evidence that dates the build in
[03](03-the-forty-eight-year-shift.md)).

**The stack sizes split the launcher off from the rest.** `e_sp` is 0x4000 —
16,384 bytes — in the three large programs and 0x0400 — 1,024 — in
`BALDRIC.EXE`. In Turbo Pascal that number is the first argument of the `{$M}`
directive, so this is the source code showing through the header.

## Why BALDRIC.EXE is exactly 4,096 bytes, and what that does and does not mean

The round number was the first thing worth explaining and the prediction about
it was wrong ([00, P3.2](00-predictions.md)): the guess was that the file
contained less than 4,096 bytes of content and had been padded to the boundary.
It has not been.

`e_cblp = 0` and `e_cp = 8` means the image is exactly eight 512-byte pages
with no partial last page, so the header *declares* 4,096, and the file *is*
4,096. The last non-zero byte is at offset 4,082, leaving thirteen zero bytes,
but those are inside the declared image — they are data that happens to be
zero, not slack. The header is 160 bytes (ten paragraphs, enough for 32
relocations at four bytes each plus the 28-byte header) and the load image is
3,936; 160 + 3,936 = 4,096.

The other three executables all have a non-zero `e_cblp`, so the linker
manifestly does not round up in general. Whether 4,096 here is coincidence — a
1-in-512 chance that the image landed on a page boundary — or the result of
something else cannot be settled from one file, and that is recorded in
[12-open-questions.md](12-open-questions.md) with what was tried.

## The real reason the launcher is small: it is built to get out of the way

The header field that matters is not the size, it is `e_maxalloc`.

```
BALDRIC.EXE    e_minalloc 102 paragraphs    e_maxalloc 102 paragraphs
CONFIG.EXE     e_minalloc 2457              e_maxalloc 32000
INTRO.EXE      e_minalloc 2465              e_maxalloc 32000
_BALDRIC.EXE   e_minalloc 3445              e_maxalloc 36875
```

MS-DOS gives a program every free paragraph up to `e_maxalloc`, and the default
is 0xFFFF — take everything. The three large programs ask for 512,000 and
590,000 bytes, which on a 640 KB machine is "all of it". `BALDRIC.EXE` asks for
**1,632 bytes and not one paragraph more**, with minimum equal to maximum.

That is how you write a program whose job is to run another program. Constrain
your own allocation and the rest of conventional memory stays free for the
child. In Turbo Pascal it is `{$M 1024, heap, heap}` with the two heap figures
equal, and the header is showing it.

And the launcher does exactly that:

```
python tools/dosapi.py _work/baron-baldric/BALDRIC.EXE
```

```
    AH=4Bh  EXEC (load and run a program)    x1
    AH=4Dh  get child return code            x1
    AH=4Ch  terminate                        x1
```

One `EXEC`, one "how did the child exit", one terminate. There is no other
program in the folder that calls 4Bh.

## The boot chain, from the string table

`BALDRIC.EXE` is 4,096 bytes and contains five printable strings of interest,
in this order:

```
python tools/strdump.py _work/baron-baldric/BALDRIC.EXE --min 4
```

```
000000A0  Baron Baldric - "A Grave Adventure"  (ver 1.0  Nov 1992)
000000DA  CONFIG.EXE                                  <-- pascal string[]
000000E5  Do you wish to continue running the game?  (Y)es or (N)o
0000011F  INTRO.EXE                                   <-- pascal string[]
00000129  _BALDRIC.EXE                                <-- pascal string[]
```

Three program names, length-prefixed as Turbo Pascal string constants, laid out
in the order they are used, with the banner first and a yes/no prompt sitting
between the setup program and the intro. Together with the single `EXEC` call
and the `4Dh` return-code check, the chain reads:

1. The user types `BALDRIC` (or double-clicks the PIF, which names
   `BALDRIC.EXE` — [04](04-the-windows-layer.md)).
2. The banner prints.
3. `CONFIG.EXE` runs — necessarily, since it is the first name in the table and
   the one that writes `baldric.cfg`.
4. *"Do you wish to continue running the game? (Y)es or (N)o"* — the prompt
   that lets you configure and stop, which is why it sits where it does.
5. `INTRO.EXE` runs.
6. `_BALDRIC.EXE` runs.

**And that is what the underscore is for.** MS-DOS filenames are 8.3 and case
does not exist; `BALDRIC.EXE` is the name a user will type, so the game itself
cannot have it. Prefixing an underscore is the cheapest way to free the obvious
name for the launcher while keeping the game's own name recognisable in a
directory listing. It is a naming decision, not a compression convention and
not a Microsoft-style `.EX_` compressed-file marker — the file is a perfectly
ordinary unpacked MZ image whose first two bytes are `MZ`.

The launcher also does real file work — `3Ch` create, `3Dh` open, `3Eh` close,
`3Fh` read, `40h` write, `42h` seek — which is more than a shell needs, and
six `25h` set-interrupt-vector calls, which is the Turbo Pascal runtime
installing its own handlers. What it does *not* do is touch hardware:

```
python tools/ports.py _work/baron-baldric/BALDRIC.EXE
```

```
    mov dx,imm16 + in/out sites: 4   (the reliable signal)
    AdLib / OPL2         strong 0   Sound Blaster  strong 0
    VGA DAC              strong 0   VGA sequencer  strong 0
    INT 10h functions: none
```

No video mode set, no sound port, no palette. The launcher prints a line of
text and starts other programs.

## What the three large programs have in common

They are near-identical in shape: same 16 KB stack, same `e_lfarlc`, same
1992 runtime, same "give me everything" memory request, and a shared
sixteen-byte tail. They also share the same error-screen furniture — a
`PROBLEM` / `SOLUTION` / `SWITCH` box drawn with the same strings in each —
three system-requirement gates:

```
python tools/strdump.py _work/baron-baldric/CONFIG.EXE --min 20
```

```
   R A M      There is not enough free memory available to run this program.
    286       This program only runs on an AT computer.
              This means you must have a 286 CPU or better.
    V G A     This program only runs on a computer with a VGA card (256K) or better.
```

**A 286 and a VGA card with 256 KB, checked at startup, with a documented
override switch** (*"Type ... to disable this check"*, with a warning that says
only use this if you do have the hardware). There is no EGA path and no CGA
path anywhere in this archive; there is one video target and the program
refuses to start without it. That closes the mode question from the
requirements side, and [10](10-screens-palettes-fonts.md) closes it from the
data side.

Each of them also carries an apology screen for its own bugs, which is a period
detail worth quoting once:

```
   PROBLEM     A system malfunction has occured!
               This is due to an unforeseen programming error.
   SOLUTION    We apologize for the problem and hope that you
               will help by writting down the following
               message and sending it to us so that we will not
               make the same mistake again.
   MESSAGE
   ADDRESS
```

The address it prints is in the same string table as the company name:
`Manaccom Pty Ltd`, `9 Camford St, Milton 4064, QLD AUSTRALIA`. Two spelling
mistakes (`occured`, `writting`) survived into the shipping build of all three
programs.

Those boxes are drawn in **text mode**, not in the game's graphics mode, and
the evidence is the only place in the entire archive where a byte above 0x7F
appears inside real text:

```
python tools/strdump.py _work/baron-baldric/_BALDRIC.EXE --accent
```

```
#   0xB3  3    0xB4  1    0xC3  1    0xDB  5    0xDF  1
    00015A34  [1E][DB]          [B4]  CPU  [C3]
    00016938    [1E][DC]        [B3]     V G A
```

Eleven high bytes per executable, and every one of them is a CP437 line-drawing
or block character — 0xB3 `│`, 0xB4 `┤`, 0xC3 `├`, 0xC4 `─`, 0xD9 `┘`,
0xDB `█`, 0xDC `▄`, 0xDF `▀`. That is why the INT 10h scan reports mode
**0x03** requested twelve times in each of the three large programs
([10](10-screens-palettes-fonts.md) covers the graphics mode they spend the
rest of their lives in): before a program can tell you it needs a VGA card, it
has to be in a mode that works without one.
