# Eleven levels, 140 tiles, and ten blobs of machine code

`_BALDRIC.BNK` carries twelve members whose names end in `.MAP`. Eleven are
levels; the twelfth is the linker's own map file and belongs to
[07](07-the-linker-map.md). This chapter is the eleven, the two tile sets they
index into, and the ten binaries that sit alongside them.

```
python tools/lev.py _work/x/BALDRIC
```

## The level format is forced, not chosen

Every `LEV*.MAP` member is 3,520 bytes and opens with the same four bytes:

```
LEV1   hdr=[0, 70, 0, 50]   ...   LEV11  hdr=[0, 70, 0, 50]
header is identical in all 11 levels: True
```

Read high byte first, that is **70 wide by 50 high**. 70 × 50 = 3,500, and
4 + 3,500 + 16 = 3,520 exactly, so the member splits into a four-byte header, a
one-byte-per-cell grid, and a sixteen-byte tail with nothing left over. There
is no other split of 3,520 that puts a 70 × 50 grid in it.

The confirmation comes from a different file entirely. The linker map's data
segment ([07](07-the-linker-map.md)) contains:

```
  0390:23E0  LEV                3516
  0390:319C  MAPX                  2
  0390:319E  MAPY                  2
```

**`LEV` is 3,516 bytes, and 3,520 − 4 = 3,516.** The loader reads the
four-byte header and then reads everything else straight into one global array.
A size derived from arithmetic on a data file and a size derived from symbol
spacing in a text file agree to the byte, and neither knew about the other.

## The header words are big-endian, and so is everything else this shop wrote

`00 46 00 32` is 70 and 50 only if the high byte comes first. On a
little-endian machine, compiled by a little-endian compiler, that is a choice
somebody made. It is not a one-off:

| where | bytes | high-byte-first reading |
|---|---|---|
| `LEV*.MAP` header | `00 46 00 32` | 70, 50 |
| `LEV*.MAP` tail | `00 10 00 10 …` | 16, 16, 0, 0, 20, 16, 300, 240 |
| `AmBk` music header ([11](11-audio.md)) | `… 23 1C` | 8,988 = member length − 12 |
| packaged high-score record ([01](01-what-this-archive-is.md)) | `00 00 00 50` | 80 |

Four independent formats, one convention. Somebody's tooling wrote sixteen-bit
values most-significant byte first and the Pascal side swapped them on load.
*Why* is not answerable from the files and is written up in
[12-open-questions.md](12-open-questions.md).

## The sixteen-byte tail is the same in all eleven levels

```
distinct 16-byte tails across all levels: 1
   00 10 00 10 00 00 00 00 00 14 00 10 01 2C 00 F0
   as high-byte-first words: [16, 16, 0, 0, 20, 16, 300, 240]
```

Eleven different levels, one identical tail. Whatever those eight words are —
a start position, a scroll limit, a default — they were never edited per
level, which means either the game overrides them or the level editor wrote a
constant. Two of the values, 300 and 240, are suggestive next to a 70-tile-wide
map of 16-pixel tiles (1,120 pixels) on a 320-pixel screen, and suggestive is
all they are. This goes to open questions as well.

## What the levels look like

```
level     size header          tiles  distinct  blank%  max idx  top three
LEV1      3520 [0, 70, 0, 50]   3500        89   72.2%      139  99x2528, 30x94, 97x72
LEV2      3520 [0, 70, 0, 50]   3500        97   71.0%      139  99x2486, 82x72, 30x71
LEV3      3520 [0, 70, 0, 50]   3500       103   69.2%      139  99x2423, 97x87, 30x72
LEV4      3520 [0, 70, 0, 50]   3500       100   71.2%      139  99x2492, 30x86, 15x65
LEV5      3520 [0, 70, 0, 50]   3500       106   70.7%      139  99x2473, 30x65, 15x62
LEV6      3520 [0, 70, 0, 50]   3500       114   71.2%      137  99x2413, 15x57, 16x42
LEV7      3520 [0, 70, 0, 50]   3500       111   70.6%      137  99x2400, 97x88, 88x54
LEV8      3520 [0, 70, 0, 50]   3500       113   71.5%      139  99x2421, 30x88, 88x56
LEV9      3520 [0, 70, 0, 50]   3500       114   70.5%      137  99x2397, 97x64, 30x40
LEV10     3520 [0, 70, 0, 50]   3500       104   73.4%      139  99x2496, 15x75, 30x52
LEV11     3520 [0, 70, 0, 50]   3500        33    3.0%      114  0x3175, 97x171, 99x106
```

Ten levels look alike: about a hundred distinct tiles each, around 71 % of the
grid filled with tile 99 — which is all zero in the tile set, so it is empty
space — and a tile vocabulary that grows steadily from 89 distinct in level 1 to
114 in levels 6 and 9. **The levels get visually richer as they go**, which is
what a team that is still drawing tiles while building levels produces.

**LEV11 is not one of them.** 33 distinct tiles instead of a hundred, and its
dominant cell is tile 0 rather than tile 99 — 3,175 cells of it, 90.7 % of the
grid, against 106 cells of the usual empty tile. Whatever LEV11 is, it is drawn
against a different background and uses a fifth of the vocabulary. It has no
machine-code blob of its own either. The straightforward reading is an ending
or bonus screen; the measurable statement is that it is structurally unlike the
other ten.

Rendering level 1 with `#` for any non-empty tile shows a platform maze with a
solid border, ladders, and a repeating decorative row top and bottom:

```
python tools/lev.py _work/x/BALDRIC --draw 1
```

```
  ....##############################################################....
  ....###....#........#............#......#........................#....
  ....#.#.........#...#............#...............................#....
  ....#...........#...#.#....#..##.#..........#.........#...###....#.#..
  ..#.#...............##############.........##...##############...#....
  ....#.........................##..........###................#...#..##
  ##..#...#..#....#.............##..........#.#...............##...#....
  ....#########...#.......................###.#..............##....#.#..
```

## The tile sets

```
tile sets: BALDRIC.CHR 35840 = 140 tiles of 16x16, BALDRICB.CHR 35840 = 140
all-zero tiles: A [99, 119, 128, 129, 130, 131, 132, 133, 134, 135]
                B [99, 131]
```

35,840 / 256 = **140 tiles of 16 × 16 at one byte per pixel**, headerless, in
both sets. There are two sets of the same size and they are not the same data:
set A has ten blank slots and set B has two, so set B fills in eight tiles that
A leaves empty. `_BALDRIC.EXE` names both — `Baldric.chr` and `Baldricb.chr` —
at adjacent string offsets, twelve bytes apart, so the choice between them is
made in one place.

Tile 99 being blank in *both* sets is the cross-check that the map's dominant
value really is empty space rather than a coincidence of numbering.

```
tile indices used anywhere: 134 of 140 tiles in the set
tiles never used by any level: 6 -> [71, 72, 78, 91, 92, 94]
indices used that are past the end of the tile set: []
```

**Six of the 140 tiles are drawn and never placed**, and no level ever indexes
past the end of the set. A tile set with six unused entries and no out-of-range
references is a set that was finished before the levels were, and then trimmed
by nobody.

## Ten blobs of 8086 machine code, one per level

`HIT1.BIN` … `HIT10.BIN`, 10,539 bytes in total, are not data. They open on an
instruction:

```
python tools/hitcode.py _work/x/BALDRIC
```

```
  024_HIT1.BIN       head 83 F9 02 75 58   tail 60 B1 05 B4 00 CB
  025_HIT10.BIN      head 83 F9 02 74 03   tail 02 B1 00 EB 00 CB
  ...
```

`83 F9 02` is `cmp cx, 2`. `75 58` is `jne +0x58`. `81 FA D7 00` a few bytes
later is `cmp dx, 0x00D7`. Every one of the ten ends with `CB` — **`retf`, a
far return** — preceded by `B1 xx` (`mov cl, imm8`) and `B4 00`
(`mov ah, 0`).

So each blob is a **far-callable subroutine, loaded from the data container and
called with arguments in CX and DX, returning a value in CL**. Roughly 30 % of
each blob's bytes are accounted for by six instruction encodings alone, and the
rest is the near jumps between the cases.

The counts:

```
member               size  cmp dx  cmp cx  mov cl  mov ah  jmp near  retf
024_HIT1.BIN          556      16       2      11      12        20     1
026_HIT2.BIN          818      20       2      22      19        33     1
027_HIT3.BIN          659      15       2      19      20        28     1
028_HIT4.BIN         1104      30       2      20      22        42     1
029_HIT5.BIN         1336      28       2      28      28        52     2
030_HIT6.BIN         1295      26       2      24      24        51     2
031_HIT7.BIN         1090      29       2      26      26        52     2
032_HIT8.BIN         1039      28       2      20      22        47     2
033_HIT9.BIN         1502      41       2      27      26        66     1
025_HIT10.BIN        1140      26       2      21      21        42     3
```

Exactly two `cmp cx` sites in every single blob — a two-way mode switch,
identical across all ten — and then between fifteen and forty-one `cmp dx`
cases.

### DX is a cell index into the level

This is the part that ties the chapter together. Collect every value each blob
compares DX against and check it against the 3,500-cell grid:

```
  blob           level    values  < 3500    max  on blank tile  level blank%
  024_HIT1.BIN   LEV1         16      16   2643             14         72.2%
  026_HIT2.BIN   LEV2         20      20   2498             11         71.0%
  ...
  033_HIT9.BIN   LEV9         41      41   2723             23         70.5%
  total 255 distinct dx values, 255 of them below 3500 (100.0 %)
```

**All 255 of them, across ten independently compiled blobs, fall inside
0..3499.** The largest anywhere is 2,723, which is row 38 of 50. If DX were an
unconstrained sixteen-bit quantity there would be no reason for that; the grid
has exactly 3,500 cells and the case labels respect it.

So each blob is the per-level trigger table: *given cell N and mode CX, what
happens?* The return values are small and mostly zero:

```
values loaded into CL across all ten blobs: [(0,165), (1,11), (2,11), (3,10),
                                             (4,10), (5,8), (7,1), (9,1), (11,1)]
```

Nine distinct outcomes, with zero — presumably "nothing here" — as the default
in 165 of the 218 sites.

### The test that did not work, reported as such

The obvious follow-up is that the trigger cells should sit on interesting
tiles. They do not, in any measurable sense:

```
  024_HIT1.BIN   LEV1   16 cells, 14 on a blank tile   (level is 72.2 % blank)
```

Fourteen of sixteen against an expectation of 11.6 is not a signal, and running
`HIT1`'s cell list against the *wrong* levels gives 9 to 11 of 16 — the same
ballpark. **This test discriminates nothing** and is reported so that nobody
runs it again expecting it to. The `< 3500` column is the evidence; the tile
lookup is not.

### Why compile ten of these instead of writing one interpreter

The alternative — a data table of (cell, action) pairs walked by Pascal code —
would be smaller and simpler. Ten hand-generated or tool-generated code blobs
of a kilobyte each, totalling 10.5 KB, buys one thing: **speed on a 286**, which
is the machine the game demands at startup
([05](05-executables-and-the-boot-chain.md)). A compare-and-jump chain in
machine code beats an interpreted table walk called once per collision test per
frame, and in 1993 that mattered enough to be worth the build step.

There are ten blobs and eleven levels, and LEV11 — the structurally odd one —
is the one without a blob. It needs no triggers, which fits everything else
about it.

## The counting, in one place

Eleven `LEV*.MAP`, ten `HIT*.BIN`, ten `DT0`–`DT9` music members
([11](11-audio.md)). **Ten of everything except the levels, of which there are
eleven.** The tenfold structures are indexed 1–10 (`HIT`) and 0–9 (`DT`), so
whether `DT0` belongs to level 1 or is a title tune cannot be settled from the
names, and is not settled here.
