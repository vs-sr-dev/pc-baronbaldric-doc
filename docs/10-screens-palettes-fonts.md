# One video mode, eleven palettes, four fonts, and thirteen full screens

The startup gate says what the machine has to be:

> *This program only runs on a computer with a VGA card (256K) or better.*

There is no EGA path in this archive, no CGA path and no second asset set. One
target, and everything below is consistent with it.

```
python tools/img.py _work/x
```

## The mode, established without the instruction that sets it

No executable contains the byte sequence `B8 13 00 CD 10` — the canonical
"set mode 13h" — and searching for `B8 13 00` anywhere finds six occurrences in
`_BALDRIC.EXE` and none in the other three. That is because the mode is a
parameter: the linker map names `SETMODE` as a procedure in the `EXTRAS` unit
([07](07-the-linker-map.md)), so Turbo Pascal compiled it as
`mov al,[bp+n]; mov ah,0; int 10h` and the literal never appears.

Four independent measurements close the question anyway.

**Every full-screen image decodes to exactly 64,000 bytes**, which is
320 × 200 at one byte per pixel, and there is nothing else that number is.

**Every palette is 768 bytes with a maximum component of exactly 63.**

```
  pal   BALDRIC.PAL     768  256 entries  max=63  6-bit VGA DAC
  pal   CONFIG.PAL      768  256 entries  max=63  6-bit VGA DAC
  pal   SCP1..SCP6.PAL  768  256 entries  max=63  6-bit VGA DAC   (x6)
  pal   SCPOPS.PAL      768  256 entries  max=63  6-bit VGA DAC
  pal   BYE.PAL         768  256 entries  max=63  6-bit VGA DAC
  pal   BALDRIC.BWP     768  256 entries  max=63  6-bit VGA DAC
```

256 entries of RGB, six bits per component. Eleven files, 8,448 bytes, and the
maximum over all of them is 63 — not 62, not 64. That is the VGA DAC's range
written directly, with no scaling step anywhere.

**The DAC ports are written and the planar ports are not.**

```
python tools/ports.py _work/baron-baldric --all
```

```
_BALDRIC.EXE   VGA DAC        strong 6   0x3C8 pel write index x3, 0x3C9 pel data x3
               VGA retrace    strong 9   0x3DA input status 1 x9
               sequencer/GC   strong 2   0x3C4 sequencer index x2
```

Three `0x3C8` / `0x3C9` pairs — palette upload, which is what `LOADPAL`,
`PALFADEDOWN` and `PALFADEUP` in the map's `PAL` unit are for — and nine
retrace waits. The graphics controller (`0x3CE`/`0x3CF`) and the CRTC
(`0x3D4`/`0x3D5`) are never touched, which rules out both EGA-style planar
writes and the CRTC reprogramming that Mode X requires. Two hits on the
sequencer index remain unexplained and are logged in
[12-open-questions.md](12-open-questions.md).

**The back buffer is in main memory, not in video RAM.** The map has
`HIDDENPAGE` as a four-byte pointer and `COPYPAGE` as a procedure. Mode X
exists to page-flip inside the adapter; a pointer plus a copy routine is
mode 13h with a 64,000-byte RAM buffer.

## The eleven palettes, and how much they share

Comparing every palette against the game's own, entry by entry:

```
  SCP1.PAL     55 of 256 entries differ from BALDRIC.PAL
  SCP2.PAL     53          SCP3.PAL     63          SCP4.PAL     63
  SCP5.PAL     63          SCP6.PAL     53          SCPOPS.PAL   53
  CONFIG.PAL   53          BYE.PAL      40
  BALDRIC.BWP 245
```

**About 200 of the 256 entries are the same in every palette in the game.** The
first three entries are literally identical across nine of the eleven files:
black, `(60,48,40)`, and then the scene colour. So the artists worked with a
fixed core palette — sprites, interface, text, the character — and swapped
roughly fifty to sixty slots per scene. That is why the intro can hold six
different-looking scenes with one sprite set, and it is a deliberate discipline
rather than an accident: six independently drawn palettes do not agree on 200
entries by chance.

`BALDRIC.BWP` is the exception at 245 differences, and the reason is in the
data: **all 256 of its entries are grey**, with red = green = blue in every
one. It is a monochrome version of the game palette, and the game names it
alongside `baldric.pal` in the same string block. A greyscale palette in a game
with a lamp that runs down ([07](07-the-linker-map.md)'s `LIGHTREMAINING`,
`LIGHTCOUNTON`, `LIGHTCOUNTTO`, `TWINKLELIGHTS`) is a strong hint about what
happens when the light goes out — but it is a hint, and the measurement is
just: 256 grey entries.

## Thirteen run-length-encoded full screens

The `.INT`, `.OPR` and `.KEY` members are all the same format: pairs of
`[value][count]` bytes, decoded into a 64,000-byte buffer, stopping when it is
full.

```
  rle   BALDRIC.OPR   36196  -> 64000 bytes (1.0000 x 320x200), consumed 36194/36196, ratio 0.566
  rle   BALDRIC.KEY   36440  -> 64251                          consumed 36440/36440, ratio 0.569
  rle   GRAPH.INT     53994  -> 64251                          consumed 53994/53994, ratio 0.844
  rle   CONFIG.INT    11628  -> 64153                          consumed 11628/11628, ratio 0.182
  rle   SC2B.INT      33362  -> 64000                          ratio 0.521
  rle   SC6B.INT      26552  -> 64000                          ratio 0.415
  rle   SCB1.INT      23946  -> 64233                          ratio 0.374
  rle   SCB2.INT      33296  -> 64000                          ratio 0.520
  rle   SCB3.INT      26842  -> 64000                          ratio 0.419
  rle   SCB4.INT      26490  -> 64000                          ratio 0.414
  rle   SCB5.INT      42706  -> 64000                          ratio 0.667
  rle   SCB6.INT      27176  -> 64000                          ratio 0.425
  rle   SCBOPS.INT    23770  -> 64000                          ratio 0.371
```

**Eight of the thirteen land on 64,000 exactly, consuming every input byte.**
The other five overshoot by between 153 and 251 — always less than 256, always
on the final run — which is the signature of a decoder that fills a fixed
buffer and stops mid-run rather than one that is told how much to write. Both
behaviours are the same decoder; the difference is whether the encoder happened
to end on a boundary.

Compression ratios run from 0.182 to 0.844. `CONFIG.INT` at 0.182 is the setup
screen — large flat areas of one colour. `GRAPH.INT` at 0.844 is the worst, and
0.844 for a run-length coder means detailed art with few horizontal runs.

`BALDRIC.OPR` and `BALDRIC.KEY` are worth naming, because they look like data
and are pictures. Both are 320 × 200 screens of about 0.567 ratio, both are
opened by name in `_BALDRIC.EXE`, and both begin with a long run of colour
0x29. Two full-screen help pages — instructions and controls — drawn as art
rather than typeset, which is how you get a nicely lettered help screen in 1993
without shipping a text renderer.

## Four fonts, one of them shaded

```
  grid  BALDFNT.FNT    5824  91 cells of 8x8, 2 distinct indices    (in INTRO.BNK and _BALDRIC.BNK)
  grid  BFONT2.FNT     5824  91 cells of 8x8, 2 distinct indices    (in INTRO.BNK and _BALDRIC.BNK)
  grid  FLAT.FNT       5824  91 cells of 8x8, 6 distinct indices    (in CONFIG.BNK)
  chain BALDRIC.FNT    6120  90 glyphs, [w][h] headers, 8x8 each    (in _BALDRIC.BNK)
  grid  DIGIT.FNT       640  10 cells of 8x8, 3 distinct indices    (in _BALDRIC.BNK)
```

5,824 / 64 = **91 glyphs of 8 × 8 at one byte per pixel**, headerless. Rendering
glyph 33 gives a capital `A` and glyph 65 gives a lower-case `a`, so the set
starts at ASCII 0x20 and 91 glyphs covers **0x20 through 0x7A** — space to `z`,
with full lower case and no accented characters anywhere:

```
  glyph 33 -> 0x41 'A'        glyph 65 -> 0x61 'a'
    |...##...|                  |........|
    |..####..|                  |........|
    |..####..|                  |..####..|
    |.##..##.|                  |.....##.|
    |.######.|                  |...####.|
    |##....##|                  |.##..##.|
    |##....##|                  |..###.##|
```

**`BALDFNT.FNT` and `BFONT2.FNT` are two-colour** — every pixel is 0 or 1 — so
the ink colour is whatever palette index 1 happens to be in the current
palette, which is `(60,48,40)` in nine of the eleven palettes.

**`FLAT.FNT`, the setup program's font, uses six indices**, 0 through 5, and the
extra four are a bevel:

```
  'A' in FLAT.FNT, showing pixel values
    |0 0 0 4 3 0 0 0|
    |0 0 4 3 2 1 0 0|
    |0 0 3 2 1 1 0 0|
    |0 3 2 0 0 1 2 0|
    |0 2 1 1 1 2 3 0|
    |2 1 0 0 0 0 4 5|
    |1 1 0 0 0 0 5 5|
```

A lit edge on one side and a shadow on the other. The configuration program got
the nicer font, which is the sort of thing that happens when the setup screen is
the first thing a buyer sees.

**`BALDRIC.FNT` is the odd one**: 6,120 bytes, and it is not a grid at all — it
is a `[w][h][w*h]` chain of **90 glyphs**, each declaring itself 8 × 8. One
glyph fewer than the other three and four bytes of header per glyph that never
vary. Same format as the image banks below, applied to a font.

**`DIGIT.FNT`** is ten 8 × 8 cells and uses exactly three indices — `0x04`
background, `0x48` highlight, `0x1B` shadow — so the score digits are drawn
opaque, background and all, straight over whatever is behind them. Its 640
bytes match the `DIGITS` variable in the linker map to the byte
([07](07-the-linker-map.md)), which is how we know these are the digits and not
some other ten glyphs.

## The image banks

Three members named `.ICO` have nothing to do with the Windows icon in the
directory ([04](04-the-windows-layer.md)) — a second extension collision, in a
folder that already had one. They are plain chains of
`[uint16 w][uint16 h][w*h raw bytes]`, uncompressed, and all three close
exactly:

```
  chain REWARD.ICO   115248  68 images, EXACT
  chain BALDY.ICO     77864  35 images, EXACT
  chain CONFIG.ICO    25368   7 images, EXACT
```

`REWARD.ICO` is 68 images and reads like a catalogue: **twenty-two at 32 × 22,
eighteen at 32 × 32, nine at 48 × 48, eight at 48 × 43**, six at 48/32 × 38,
two at 16 × 48 — and then one at **192 × 160** at the very end. Rows of
same-sized objects are collectables; the single large image is the picture they
are collected into.

`BALDY.ICO` is the interface: four 16 × 16, one **320 × 12** — full screen
width, twelve pixels tall, which is a status bar — ten at 64 × 44, three at
48 × 48, a 214 × 93 panel and assorted odds. A 320-wide image in a 320-wide
mode is not ambiguous.

`CONFIG.ICO` is seven images for one screen: three at 12 × 13 (a cursor or a
tick, used three times), two at 96 × 52, one at 212 × 52 and one at 92 × 42.
That is 25,368 bytes of interface furniture for a program that writes eleven
bytes of settings ([01](01-what-this-archive-is.md)).

## The intro's scene artwork

`INTRO.BNK`'s six `.BBK` members are the same uncompressed `[w][h]` chain,
and their geometry says what the intro is made of:

```
  chain SC1.BBK    12352   8 images: 48x37, 16x7, 32x29, 96x20, 96x30 x2, 96x9, 96x10
  chain SC2.BBK   121656  14 images: 96x110 x7, 80x60 x5, 96x80, 320x50
  chain SC3.BBK    40864  12 images: 48x56 x7, 64x65 x4, 80x67
  chain SC4.BBK   199516  19 images: 96x104 x11, 96x123 x6, 80x105, 96x108
  chain SC5.BBK    62728  18 images: 48x80 x13, 48x48 x4, 64x55
  chain SC6.BBK    35328  16 images: 48x20 x8, 16x20 x4, 64x41, 96x41, 96x39, 320x50
```

Six scenes, 87 images, 472,444 bytes. The pattern is unmistakable: each scene
has one dominant frame size repeated seven, eleven or thirteen times — **those
are animation cels**, played over a static run-length-encoded backdrop of the
same number (`SCB1.INT` … `SCB6.INT`) under a matching palette (`SCP1.PAL` …
`SCP6.PAL`). `SC4` is the biggest scene at 199,516 bytes and has eleven
96 × 104 cels plus six at 96 × 123.

Two scenes carry a **320 × 50** image: `SC2` and `SC6`. Full screen width, a
fifth of the screen height, at the start and near the end — a title band and a
closing band.

So the intro is six scenes, each a still backdrop with one or two animated
elements composited over it, plus a spoken track ([11](11-audio.md)). Six
palettes, six backdrops, six cel sets and seven sound files, named in three
parallel series that line up one to one. It is a slide show with moving parts,
which in 1993 on two floppies was an entirely reasonable thing for a megabyte
to be.
