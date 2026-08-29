# BALDRIC.MAP is the linker's map file, and it shipped inside the game

`_BALDRIC.BNK` contains a member called `BALDRIC.MAP`, 16,770 bytes, 95.36 %
printable ASCII. Nothing in any of the four executables opens it: the game
reads eleven files whose names end in `.MAP`, and they are `LEV1.MAP` through
`LEV11.MAP` ([08](08-levels-tiles-and-code-blobs.md)). This twelfth one is
never asked for.

It is the Turbo Pascal linker's `.MAP` output for `BALDRIC.PAS`, packed into
the shipping data container by a build script that globbed for `*.MAP` and did
not look closely.

```
python tools/linkmap.py _work/x/BALDRIC/007_BALDRIC.MAP --exe _work/baron-baldric/_BALDRIC.EXE
```

It is the single most informative file in the archive. A linker map gives up
the segment layout, the unit list, the source filenames and every public symbol
with its address — and because Turbo Pascal lays global variables out
consecutively in one data segment, **the gap between one symbol and the next is
the size of that variable.** The whole of the game's global state falls out of
a text file, without disassembling anything.

## The segment table

```
       0H   1291H   1292H     4754  BALDRIC    CODE
    12A0H   18B3H    614H     1556  CRT        CODE
    18C0H   1CBBH    3FCH     1020  PAL        CODE
    1CC0H   20AAH    3EBH     1003  SPRITES    CODE
    20B0H   238AH    2DBH      731  MAP        CODE
    2390H   2659H    2CAH      714  EXTRAS     CODE
    2660H   2797H    138H      312  KEYHOOK    CODE
    27A0H   27CAH     2BH       43  DOS        CODE
    27D0H   2867H     98H      152  ALLOCS     CODE
    2870H   38F9H   108AH     4234  SYSTEM     CODE
    3900H   7001H   3702H    14082  DATA       DATA
    7010H   B00FH   4000H    16384  STACK      STACK
    B010H   B010H      0H        0  HEAP       HEAP
```

Ten code segments totalling 14,519 bytes, a 14,082-byte data segment and a
16 KB stack. `CRT`, `DOS` and `SYSTEM` are Borland's own units. The other seven
are the game:

```
  unit BALDRIC      source BALDRIC.PAS    segment BALDRIC
  unit PAL          source PAL.PAS        segment PAL
  unit SPRITES      source SPRITES.PAS    segment SPRITES
  unit MAP          source MAP.PAS        segment MAP
  unit EXTRAS       source EXTRAS.PAS     segment EXTRAS
  unit KEYHOOK      source KEYHOOK.PAS    segment KEYHOOK
  unit ALLOCS       source ALLOCS.PAS     segment ALLOCS
```

**Seven source files, named.** A palette unit, a sprite unit, a tile-map unit, a
grab-bag called `EXTRAS`, a keyboard interrupt hook, an allocator, and the main
program. That is the architecture of the game in one line each, and the
smallest of them, `DOS`, is 43 bytes — two procedures, `GETINTVEC` and
`SETINTVEC`, which is Turbo Pascal's `Dos` unit reduced by the linker to the
two things this program actually calls.

The 16,384-byte stack matches `e_sp = 0x4000` in the shipping executable's MZ
header ([05](05-executables-and-the-boot-chain.md)), which is the first sign
that this map and that executable are related.

## But it is not the map of the executable that shipped

```
does this map describe the shipped executable?
  map image top           45072 bytes
  _BALDRIC.EXE load image 91360 bytes
  map STACK segment starts at 0x7010 -> SS would be 0x701
  _BALDRIC.EXE initial SS  0x1FC3
```

45,072 against 91,360 — the shipping build is a little over twice as large —
and the stack segment lands in a completely different place. The map is a
**snapshot of an earlier, smaller build**.

The timestamps agree with that reading and put a bound on it. Under the
forty-eight-year shift ([03](03-the-forty-eight-year-shift.md)),
`_BALDRIC.BNK` was written on **1993-01-12** and `_BALDRIC.EXE` on
**1993-02-07**. So the map is a picture of `BALDRIC.PAS` as it stood on or
before 12 January 1993, and the game grew by another forty-six kilobytes of
image in the twenty-six days that followed. That is a lot of work for
twenty-six days, and it is the clearest thing this archive says about how the
project ended.

## The public symbols, and what they give away

178 public symbols across ten segments, 118 of them in the data segment. Sorted
by address, with the gap to the next symbol as the size:

```
  0390:00E6  TWINKLELIGHTS      1
  0390:00E7  GAMEOVER           1
  0390:00E8  ENERGY             4
  0390:00EC  BONUS              4
  0390:00F0  SCORE              4
  0390:00F4  LIVES              4
  0390:00F8  FLINTS             4
  0390:00FC  TREASURE           4
  0390:0100  COUNT              2
  0390:0102  HOHUM              2
  0390:0104  LOOP               2
  0390:0106  LIGHTCOUNTON       2
  0390:0108  LIGHTCOUNTTO       2
```

`ENERGY`, `BONUS`, `SCORE`, `LIVES`, `FLINTS`, `TREASURE` — six four-byte
longints, which is the entire player state of a 1993 platformer laid out in
order. `LIGHTREMAINING`, `LIGHTCOUNTON`, `LIGHTCOUNTTO` and `TWINKLELIGHTS`
say the character carries a light source that runs down; `FLINTS` says what
refills it. `HOHUM` is a two-byte counter with a name that suggests an idle
timer, and the animation list below has an entry to match.

The procedure names are equally direct. `LOADPAL`, `PALFADEDOWN`, `PALFADEUP`
in the `PAL` unit; `LOADICONS`, `ICON`, `LOADFRAMES`, `PUTSPRITE` in
`SPRITES`; `WHATCHAR`, `PUTCHAR`, `COPYPAGE`, `LOADMAP`, `LOADCHRS`, `DRAWMAP`
in `MAP`; `FATALERROR`, `ROPEN`, `LOADSCREEN`, `SETMODE`, `LOADDIGITS`,
`WRITENUM`, `BOXFILL` in `EXTRAS`; `UNHOOKKEY` in `KEYHOOK`. And in the main
program, `DESKTOP`, `UPDATE`, `INIT`, `DONE`, `USERINPUT`, `INITSPRITES`,
`DEATH`, `NICK`, `DRAWSCORES` and `STOPCHAR`.

`SETMODE` is why no executable contains the byte sequence `B8 13 00 CD 10`: the
video mode is a parameter, not a literal ([10](10-screens-palettes-fonts.md)).

## Four sizes that check against four files

This is where the map stops being a curiosity and becomes a measuring
instrument. Four data-segment variables have sizes that match container members
exactly:

| symbol | size from symbol spacing | container member | member size |
|---|---|---|---|
| `LEV` (0390:23E0) | **3,516** | `LEV1.MAP` … `LEV11.MAP` | 3,520 = 4-byte header + **3,516** |
| `DIGITS` (0390:3220) | **640** | `DIGIT.FNT` | **640** |
| `FP` (0390:31A0) | **128** | — | a Turbo Pascal `file` record is 128 bytes |
| `INPUT`, `OUTPUT` | **256** each | — | a Pascal `string[255]` is 256 bytes |

`LEV` is 3,516 bytes and every level file is 3,520 with a four-byte header, so
the loader reads the header and then reads the rest straight into the variable.
`DIGITS` is 640 bytes and `DIGIT.FNT` is 640 bytes — ten 8 × 8 glyphs at one
byte per pixel, the score digits, loaded whole. Those two matches are what
turns the level-format arithmetic in [08](08-levels-tiles-and-code-blobs.md)
from a plausible split into a checked one.

`FRAMES` is 5,600 bytes and `SL` is 210; neither matches a member size, and the
sprite bank has 165 frames ([09](09-sprites-and-the-run-list-codec.md)), so
`FRAMES` is a pointer array with room to spare rather than the sprite data
itself.

## Thirty animations, from symbol spacing alone

The data segment opens with a block of symbols whose names all start with `A`,
running consecutively from offset 2 to offset 154. Each one is the start of an
array of frame indices, so **the distance to the next symbol is the number of
frames in that animation**:

```
  AWALKL              8      APICKUPOBJECT       6      ABANGUPL            1
  AWALKR              8      AFALLDOWN           4      ASTARTLIGHT         8
  ACOUGHL             6      AJUMPL              4      ACLIMB              6
  ACOUGHR             6      AFALLL              2      ADIE                8
  ABANGSTICKL         6      ALANDL              4      APIVOTR             4
  ABANGSTICKR         5      AJUMPR              4      APIVOTL             4
  ASMILE              1      AFALLR              2      AWHISTLE           10
  AEATSNOT            6      ALANDR              4
  APICKNOSE           8      ABANGR              1
  AFART               8      ABANGL              1
  ASCRATCHBALLS      10      ABANGUPR            1
  ABANGSTICKDOWN      6
```

Thirty named animations, 152 bytes of frame indices, and `CURRENTACTION` — one
byte — sitting immediately after the last of them at offset 154.

Twelve of the thirty are locomotion and combat: walk left and right at eight
frames each, jump/fall/land as three-part sequences per direction, a two-frame
fall, `ACLIMB` at six, `APIVOTR`/`APIVOTL` at four each, `ADIE` at eight, and a
family of `ABANG` one-frame poses for hitting things in four directions with a
stick. `ASTARTLIGHT` at eight frames is the lamp being lit, which ties the
animation table back to `LIGHTREMAINING` and `FLINTS`.

The other eighteen are idle animations, and they are the reason the sprite bank
is 165 frames for a game with eleven levels: `ASMILE`, `ACOUGHL`, `ACOUGHR`,
`AWHISTLE` at ten frames, `AEATSNOT`, `APICKNOSE`, `AFART` and
`ASCRATCHBALLS` at ten. Roughly a third of the animation budget of this game
went on things the character does when the player stops pressing keys, and the
list tells you exactly what kind of humour it was going for without anyone
having to run it.

## The interrupt table, and one detail about the machine

At the end of the data segment sits a block of twenty-one four-byte saved
interrupt vectors:

```
  SAVEINT00  SAVEINT02  SAVEINT1B  SAVEINT21  SAVEINT23  SAVEINT24
  SAVEINT34  SAVEINT35  SAVEINT36  SAVEINT37  SAVEINT38  SAVEINT39
  SAVEINT3A  SAVEINT3B  SAVEINT3C  SAVEINT3D  SAVEINT3E  SAVEINT3F
  SAVEINT75
```

Interrupts 00h (divide by zero), 02h (NMI), 1Bh (Ctrl-Break), 21h, 23h, 24h
(DOS critical error) and 75h (the coprocessor's IRQ 13) are Turbo Pascal's
standard save-and-restore set. The twelve consecutive vectors **34h through
3Fh** are the 8087 emulator's, and `TEST8087` is one byte further up the
segment.

So this program was compiled with floating-point emulation linked in, and takes
the trouble to save and restore all twelve emulator vectors around itself.
Whether it uses floating point for anything is not answerable from a map file;
that it was built to survive being run on a machine without a coprocessor is.

## What the map does not contain

There is no `Debug information` section, no local symbol table and no line
numbers for `KEYHOOK`, `DOS` or `SYSTEM` — the line-number tables cover
`BALDRIC`, `PAL`, `SPRITES`, `MAP`, `EXTRAS`, `KEYHOOK` and `ALLOCS` only,
which is the seven units with source in the project. `BALDRIC.PAS`'s table runs
to line 628.

And nowhere in the file is there a path. The map names `BALDRIC.PAS` and six
other bare filenames and never a drive or a directory, so it says nothing about
the machine it was built on. That is a genuine dead end and it is recorded as
one in [12-open-questions.md](12-open-questions.md).
