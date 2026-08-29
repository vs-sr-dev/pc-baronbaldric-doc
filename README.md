# pc-baronbaldric-doc

**Baron Baldric: A Grave Adventure (MS-DOS, Manaccom, 1992–93)** — measurements
of a thirteen-file, 2,036,866-byte installed game directory: what the files
are, how they are built, and the code that reproduces every figure.

No porting, no reverse-engineering toward a re-release, no assets. This is a
description of one game's files and the commands that produced the numbers.
Every offset quoted is an offset in the file on disk: **nothing in this archive
is packed or compressed at the executable level**, so there is no unpacked
image to disambiguate against.

→ Start at **[docs/00-predictions.md](docs/00-predictions.md)**, written before
a single file was opened, and
**[docs/13-prediction-scoring.md](docs/13-prediction-scoring.md)**, which scores
its forty-three predictions twenty-four hits, six misses and eleven mixed, plus
two right answers reached by arguments that turned out to be false. The misses
are the best pages here.

There is no shared checklist for the PC in this collection and there should not
be: "PC" spans thirty years, and a 1992 DOS platformer and a modern remaster
have nothing in common but the machine they end up on. Everything
platform-level therefore stays in this repository, written out in full rather
than referenced. The index of the family is
[pc-gamelist-doc](https://github.com/vs-sr-dev/pc-gamelist-doc).

---

## Before anything else: what this archive is

Somebody's installed `C:\BARON` directory, not an image of the shipped medium.
The game's own error screens name that directory; there is no installer, no
README, no manual and no order form; and `BALDRIC.CFG` — eleven bytes that
exist in no container — was written by whoever ran the setup program on their
own machine. Two more small files, `BALDRIC.HSC` and `BALDRIC.LSG`, are score
tables in a format that **no program in this archive writes**, and that is a
finding rather than a gap. Said once, in
[docs/01-what-this-archive-is.md](docs/01-what-this-archive-is.md), and then
not repeated.

`file_id.diz` is from 2012 and belongs to whoever packaged the folder. It is
treated as third-party metadata at the evidentiary level of a ZIP filename, and
each of its six claims is checked against the bytes: four hold, one is half
wrong, one is untestable.

---

## Twelve things this archive produced

**1. Every date in the folder is forty-eight years fast, and the shift is an
addition rather than a stuck bit.** Twelve of thirteen files are stamped 2040
or 2041 and one is stamped 2050; the raw MS-DOS year fields are 60, 61 and 70,
all of them legal values in a seven-bit field that spans 1980–2107. Subtracting
48 puts the build at **1992-11-29 → 1993-02-07**, and two independent strings
pin that number: a Borland runtime copyright reading `1983,92` (so the build
cannot predate 1992) and the game's own banner reading `(ver 1.0  Nov 1992)`.
Nineteen other values of N would have produced a plausible-looking window, and
none of them survives both strings.

**2. The lone 2050 outlier is the file that makes the mechanism decidable.**
Year fields 12 and 13 share no bits with 48, so for the eleven release files a
bitwise OR and an addition are indistinguishable. `BALDRIC.CFG`'s field is 70,
and 22 | 48 = 54, not 70. Getting 70 requires a carry. That test was written
down before any file was opened and it is the best prediction in the set.

**3. Nothing in the game reads a date.** Zero INT 21h/2Ah sites across all four
executables; the single 57h site is Turbo Pascal library code in the setup
program. The anti-tamper reading is dead, and this is the second DOS sample the
shared CD32 checklist has ever had — the first, at the opposite end of the same
field, is [pc-heroquest-doc, docs/03](https://github.com/vs-sr-dev/pc-heroquest-doc/blob/main/docs/03-the-1980-stamp.md).

**4. The container has no directory. The chain is the directory.** A five-byte
`-ID-` marker precedes **every** member, followed by a 13-byte Pascal
`string[12]` name and a four-byte length. No file header, no count, no offset
table. Eighty-eight members across three files, and all three walks land
**exactly** on the file length. Twenty-two bytes of overhead per member,
0.107 % of 1.8 MB.

**5. `BALDRIC.MAP` is the Turbo Pascal linker's map file, shipped by accident
inside the game's data container.** 16,770 bytes naming seven source files,
178 public symbols and the complete global state of the game — `ENERGY`,
`BONUS`, `SCORE`, `LIVES`, `FLINTS`, `TREASURE`, `LIGHTREMAINING`. Its `LEV`
variable is 3,516 bytes and every level file is 3,520 with a four-byte header;
its `DIGITS` variable is 640 bytes and `DIGIT.FNT` is 640 bytes. Two sizes
derived from a text file matching two derived from binary arithmetic.

**6. Thirty animations fall out of symbol spacing alone.** The publics from
`AWALKL` to `AWHISTLE` sit consecutively, so the gap between one and the next
is that animation's frame count: `AWALKL` 8, `ADIE` 8, `ACLIMB` 6, `AJUMPL` 4
— and `AFART` 8, `APICKNOSE` 8, `ASCRATCHBALLS` 10, `AEATSNOT` 6,
`AWHISTLE` 10. Roughly a third of the animation budget went on idle gags.

**7. And the map describes a build that did not ship.** Its image top is 45,072
bytes against the shipping executable's 91,360, and its stack segment lands
somewhere else entirely. The container is dated 1993-01-12 and the executable
1993-02-07, so the game **doubled in size in its last twenty-six days**.

**8. Nothing is packed, and the containers are the overlay mechanism.** All
four executables carry full relocation tables — 32, 1,997, 2,121 and 3,291 —
and `overlay past image = 0` four times over. `BALDRIC.EXE` is exactly 4,096
bytes with `e_maxalloc == e_minalloc == 102 paragraphs`, which is how Turbo
Pascal writes a program that constrains its own memory so it can `EXEC` a
child. It names `CONFIG.EXE`, `INTRO.EXE` and `_BALDRIC.EXE` in that order.
**That is what the underscore is for**: freeing the name the user types.

**9. The sprite codec encodes against a 256-byte row pitch that has nothing to
do with the sprite.** 165 frames in exactly two sizes, 115 at 50 × 50 and 50 at
40 × 40, each a `[skip][count][pixels]` run-list. For every single frame the
cursor total is **256 × h** — never `w × h` — so the frames were cut from a
256-wide surface and the width field is only a clipping box. 367,500 bytes of
bounding box compress to 144,567, of which just 94,781 are actual pixels.

**10. Ten of the eleven levels ship with a compiled machine-code trigger
table.** `HIT1.BIN` … `HIT10.BIN` open on `cmp cx,2` and end on `retf`: far-
callable 8086 subroutines loaded from the data container. Every one of the
**255 values they compare DX against falls inside 0..3499**, which is exactly
the 70 × 50 cell count of a level map. The eleventh level, which is
structurally unlike the other ten, has no blob.

**11. Forty-seven and three quarter seconds of digitised speech, and one
member that is twelve files.** Eight Creative VOC members, 368,489 bytes, all
8-bit unsigned PCM at 7,042 Hz — the rate you get from writing 114 into a VOC
time constant, not a rate anyone chooses. `BALDRIC.SFX` does not close as a
single VOC because it is **twelve complete VOC files concatenated head to
tail**, covering its 32,472 bytes exactly.

**12. Two extension collisions, both closed, and the real AdLib data was
somewhere else.** `.BNK` is also the AdLib instrument bank extension: no
`ADLIB-` signature in any of the three. `.HSC` is also the HSC-Tracker module
extension: an HSC instrument table alone is 1,536 bytes and this file is 240.
Both negatives are clean — and the eleven members that genuinely carry FM music
data open with a four-byte magic, `AmBk`, in a big-endian field order that
three other formats in this game share.

> **Since identified.** `AmBk` is the **AMOS memory-bank** magic, and the
> big-endian field order is the Amiga's. Both were settled by the sequel,
> [pc-mystictowers-doc](https://github.com/vs-sr-dev/pc-mystictowers-doc),
> whose container holds 46 `AmBk` members and 10 `AmSp` sprite banks that
> parse to completion. This paragraph and open questions
> [3](docs/12-open-questions.md) and [4](docs/12-open-questions.md) are left
> as they were written, with the resolution appended underneath each.


---

## The documents

| | |
|---|---|
| [00-predictions.md](docs/00-predictions.md) | Written before a single file was opened. Never edited. |
| [01-what-this-archive-is.md](docs/01-what-this-archive-is.md) | Thirteen files, the 2012 stranger, and the three files somebody left behind |
| [02-thirteen-dates.md](docs/02-thirteen-dates.md) | The histogram and the raw MS-DOS year fields, before any theory |
| [03-the-forty-eight-year-shift.md](docs/03-the-forty-eight-year-shift.md) | Pinning N, proving it is an addition, and the note for the CD32 checklist |
| [04-the-windows-layer.md](docs/04-the-windows-layer.md) | A PIF and an icon in a DOS game, both accounted for to the byte |
| [05-executables-and-the-boot-chain.md](docs/05-executables-and-the-boot-chain.md) | Four MZ headers, no packers, and why the game is called `_BALDRIC` |
| [06-the-bnk-container.md](docs/06-the-bnk-container.md) | One house format, eighty-eight members, and no index at all |
| [07-the-linker-map.md](docs/07-the-linker-map.md) | The build artefact that shipped, and everything it gives away |
| [08-levels-tiles-and-code-blobs.md](docs/08-levels-tiles-and-code-blobs.md) | Eleven 70 × 50 maps, 140 tiles, and ten compiled trigger tables |
| [09-sprites-and-the-run-list-codec.md](docs/09-sprites-and-the-run-list-codec.md) | 165 frames, two chains that close simultaneously, and a stride of 256 |
| [10-screens-palettes-fonts.md](docs/10-screens-palettes-fonts.md) | Mode 13h proved four ways, eleven 6-bit palettes, four fonts |
| [11-audio.md](docs/11-audio.md) | AdLib and Sound Blaster, eight VOC files, and an unidentified magic |
| [12-open-questions.md](docs/12-open-questions.md) | Eleven of them, each with what was already tried and what it returned — **two since closed and one narrowed** by the sequel |
| [13-prediction-scoring.md](docs/13-prediction-scoring.md) | 24 hits, 6 misses, 11 mixed, and two right answers reached by false arguments |
| [14-tools.md](docs/14-tools.md) | What each tool measures, and what came back empty |
| [15-leftovers.md](docs/15-leftovers.md) | The rest, and seven things worth doing next |

`notes/` holds the saved output of every tool run cited above, so any number in
`docs/` can be checked without having the game.

---

## Reproducing it

Python 3, standard library only, no dependencies.

The thirteen game files are **not in this repository** — no assets, no
executables, packed or unpacked. Put them in `_work/baron-baldric/` and the
tools will find them:

```
_work/baron-baldric/
    BALDRIC.CFG  BALDRIC.EXE  BALDRIC.HSC  BALDRIC.ICO  BALDRIC.LSG
    BALDRIC.PIF  CONFIG.BNK   CONFIG.EXE   INTRO.BNK    INTRO.EXE
    _BALDRIC.BNK _BALDRIC.EXE file_id.diz
```

Then:

```
python tools/dates.py   _work/baron-baldric --sweep 40 60 --shift 48
python tools/census.py  _work/baron-baldric
python tools/mzinfo.py  _work/baron-baldric/_BALDRIC.EXE
python tools/pifico.py  _work/baron-baldric/BALDRIC.PIF
python tools/pifico.py  _work/baron-baldric/BALDRIC.ICO
python tools/ports.py   _work/baron-baldric --all
python tools/dosapi.py  _work/baron-baldric --all

python tools/bnk.py _work/baron-baldric/CONFIG.BNK   --extract _work/x/CONFIG
python tools/bnk.py _work/baron-baldric/INTRO.BNK    --extract _work/x/INTRO
python tools/bnk.py _work/baron-baldric/_BALDRIC.BNK --extract _work/x/BALDRIC

python tools/img.py     _work/x
python tools/spr.py     _work/x/BALDRIC/009_BALDRIC.SPR --art 0
python tools/lev.py     _work/x/BALDRIC --draw 1
python tools/hitcode.py _work/x/BALDRIC
python tools/voc.py     _work/x --all
python tools/music.py   _work/x/BALDRIC
python tools/linkmap.py _work/x/BALDRIC/007_BALDRIC.MAP --exe _work/baron-baldric/_BALDRIC.EXE
python tools/runtime.py _work/baron-baldric _work/x/BALDRIC
```

Timestamps matter here, so copy the files in a way that preserves modification
times. The measurements in
[02](docs/02-thirteen-dates.md) and [03](docs/03-the-forty-eight-year-shift.md)
depend on them; everything else does not.

## Attribution, from the files

`Baron Baldric - "A Grave Adventure"  (ver 1.0  Nov 1992)` ·
`CTV-Link   (c) Copyright   Tony Ball   Robert Crane` ·
`Manaccom Pty Ltd, 9 Camford St, Milton 4064, QLD AUSTRALIA`

All three strings are in the shipped executables. None of them is in the
packager's description card.
