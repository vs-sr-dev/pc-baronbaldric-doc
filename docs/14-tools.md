# The tools, what each one measures, and what came back empty

Sixteen Python scripts, no dependencies beyond the standard library, all of
them reading files and printing numbers. Every figure quoted anywhere in `docs/` is
produced by one of these, and the saved output of every run is in
[`notes/`](../notes) so that the numbers can be checked without having the game.

Nothing here writes to the game files. `bnk.py --extract` is the only tool that
creates anything, and it writes to a directory you name.

## Setup

The thirteen game files live in `_work/baron-baldric/` and are not in this
repository ([the README explains why](../README.md#reproducing-it)). The
extracted container members live in `_work/x/`, produced by:

```
python tools/bnk.py _work/baron-baldric/CONFIG.BNK   --extract _work/x/CONFIG
python tools/bnk.py _work/baron-baldric/INTRO.BNK    --extract _work/x/INTRO
python tools/bnk.py _work/baron-baldric/_BALDRIC.BNK --extract _work/x/BALDRIC
```

Members are written as `NNN_NAME`, keeping the container's own ordering, which
is why every path in the notes looks like `_work/x/BALDRIC/009_BALDRIC.SPR`.

---

## `tools/dates.py` → [notes/dates.txt](../notes/dates.txt)

Modification, creation and access times for every file; the sixteen-bit MS-DOS
date and time words each would encode to; the raw seven-bit year field; a
histogram of distinct dates; timestamp collisions to the second; a sweep that
subtracts N years for a range of N; and the bit test that distinguishes an
addition from a bitwise OR.

```
python tools/dates.py _work/baron-baldric --sweep 40 60 --shift 48
```

**What came back empty:** nothing. Every column produced a result. The
creation-time column is the one that returns the same answer for all thirteen
files (2026-08-29), and that sameness is the finding.

## `tools/census.py` → [notes/census.txt](../notes/census.txt)

Size, SHA-1, Shannon entropy, zero and printable percentages, last non-zero
offset, distinct byte count, first 64 bytes, last 32 bytes, longest run of any
single value, and a pairwise shared-prefix comparison of every file against
every other.

**What it found that nothing else would have:** the shared-prefix table. It
reports 240 identical leading bytes for `BALDRIC.HSC` / `BALDRIC.LSG` (the
whole file), 17 for `INTRO.BNK` / `_BALDRIC.BNK` and 5 for `CONFIG.BNK`
against both — which is the first sign that the three containers share a
format, before any parser exists.

## `tools/strdump.py` → [notes/str-*.txt](../notes)

A `strings` replacement, because this shell has none. Prints runs of printable
bytes with offsets; `--pascal` prints only runs whose preceding byte equals the
run length, which is how Turbo Pascal string constants are found; `--grep`
filters by regex; `--high` accepts 0x80–0xFF as run members; `--accent` looks
specifically for a high byte with at least three ASCII letters on each side.

**This tool needed a second version, and the first one would have produced a
false result.** `--high` was written to answer "are there accented
characters?", and on a data file it does. On an *executable image* it does not:
accepting 0x80–0xFF as run members turns machine code into one enormous run,
and the census fills up with 0x8B, 0x89 and 0x8A — which are `mov` opcodes, at
counts of 223, 127 and 88 in `CONFIG.EXE`. Reading that as evidence of a
remapped glyph row would have been badly wrong.

`--accent` is the test that works. It requires a high byte to be surrounded by
at least three ASCII letters or spaces on each side, which real text does and
machine code essentially never does:

```
python tools/strdump.py _work/baron-baldric/_BALDRIC.EXE --accent
```

```
#   0xB3  3    0xB4  1    0xC3  1    0xDB  5    0xDF  1
    00015A34  [1E][DB]          [B4]  CPU  [C3]
    00016938    [1E][DC]        [B3]     V G A
```

**Eleven high bytes total, and every one of them is a CP437 box-drawing or
block character** — 0xB3 `│`, 0xB4 `┤`, 0xC0 `└`, 0xC1 `┴`, 0xC2 `┬`, 0xC3 `├`,
0xC4 `─`, 0xD9 `┘`, 0xDB `█`, 0xDC `▄`, 0xDF `▀`. They are the frames of the
`PROBLEM` / `SOLUTION` / `R A M` / `286 CPU` / `V G A` error boxes
([05](05-executables-and-the-boot-chain.md)), drawn in **text mode** with the
IBM line-drawing set — which is why the INT 10h scan finds mode 0x03 requested
twelve times per executable in a game that otherwise never leaves mode 13h.

**No accented character appears anywhere.** The same scan on `BALDRIC.EXE` and
on the container's text members returns nothing at all. English, ASCII
0x20–0x7A, one font family.

Also empty: `--grep "shareware|regist|order"` across all four executables
returns nothing at all ([13](13-prediction-scoring.md)).

Both runs are kept: [notes/highbytes.txt](../notes/highbytes.txt) is the
misleading `--high` output, committed so the failure is on the record, and
[notes/accents.txt](../notes/accents.txt) is the one that answers the
question.

## `tools/mzinfo.py` → [notes/mz.txt](../notes/mz.txt)

MZ header arithmetic, declared image against file size, overlay detection,
relocation table statistics, entry-point bytes, a seventeen-signature packer
scan and a 4 KiB-window entropy profile. Carried over unchanged from
[pc-heroquest-doc](https://github.com/vs-sr-dev/pc-heroquest-doc), which is
the only thing in this repository that came from elsewhere.

**What came back empty:** the packer scan, on all four executables — 17
signatures, 0 hits. The tool's own docstring says an empty scan proves nothing,
and it was right to: the evidence that nothing is packed is the relocation
counts (32, 1,997, 2,121, 3,291) and `overlay past image = 0`, not the absent
magics.

## `tools/pifico.py` → [notes/pif.txt](../notes/pif.txt), [notes/ico.txt](../notes/ico.txt)

Reads `BALDRIC.PIF` field by field against the published PIF layout, walks its
extension-section chain and checks that the section lengths account for the
file exactly; reads `BALDRIC.ICO` as an `ICONDIR`, prints its palette, checks
the size arithmetic and renders the XOR mask as ASCII.

Both files close exactly (545 = 545, 766 = 766).

## `tools/bnk.py` → [notes/bnk.txt](../notes/bnk.txt)

Walks a `.BNK` container: `-ID-` marker, `string[12]` name, `uint32` length,
data, repeat. Prints per-member offset, length, entropy, zero and ASCII
percentages, the uninitialised bytes in the tail of the name field, and the
first twelve bytes of data. Verifies that the walk ends exactly on the file
length and that member lengths plus 22 bytes each account for the file.
`--extract` writes members out.

**The first version of this tool was wrong**, and instructively so: it assumed
`-ID-` was a file signature appearing once. The walk derailed on the second
member of all three containers — and derailed *onto another `-ID-`*, which is
what showed that the marker precedes every member. A hypothesis that fails on
the second record is a better outcome than one that limps.

## `tools/img.py` → [notes/graphics.txt](../notes/graphics.txt)

Classifies every extracted member by shape and measures it: `[w][h][w*h]`
image chains, headerless fixed-size grids (fonts at 8 × 8, tiles at 16 × 16),
run-length-encoded full screens, and 768-byte palettes with a 6-bit range
check. Every chain either closes exactly on the member length or is reported as
a mismatch.

**What came back empty:** the 8-bit palette check. Eleven palettes, maximum
component exactly 63 in all of them, zero components above 63. A negative
result stated as a positive one.

## `tools/spr.py` → [notes/sprites.txt](../notes/sprites.txt)

Walks `BALDRIC.SPR`'s record chain and each record's skip/count run-list, both
of which have to close exactly; reports frame sizes, cursor totals, literal and
skipped pixel counts and overhead; `--art N` replays a frame into a buffer and
prints it.

The cursor-total column is the tool's reason for existing: it is what shows
that the stride is 256 rather than the frame width, and no other measurement in
this repository would have found that.

## `tools/lev.py` → [notes/levels.txt](../notes/levels.txt)

Splits each `LEV*.MAP` into header, 70 × 50 grid and sixteen-byte tail; counts
distinct tiles per level; finds tiles that are all-zero in the tile sets; cross-
checks that no level indexes past the end of a tile set; reports which tiles are
never used; `--draw N` prints a level as ASCII.

**What came back empty, twice:** `indices used that are past the end of the
tile set: []`, and `distinct 16-byte tails across all levels: 1`. Neither is a
failure; the first is a consistency proof and the second is the reason the tail
is an open question.

## `tools/hitcode.py` → [notes/hitcode.txt](../notes/hitcode.txt)

Counts specific fixed-length 8086 instruction encodings in the `HIT*.BIN`
members, extracts every value compared against DX, and tests those values
against the 3,500-cell level grid.

**It contains a test that does not work, and says so in its own output.** The
"on blank tile" column checks whether trigger cells sit on non-empty tiles;
they do so at exactly the rate chance predicts, and running one blob's cell
list against the wrong levels gives the same answer. The tool prints a NOTE
saying the column is not evidence, so that nobody reads it as one.

## `tools/voc.py` → [notes/audio.txt](../notes/audio.txt), [notes/audio-sfx.txt](../notes/audio-sfx.txt)

Parses Creative VOC files: magic, version and checksum, then the typed block
chain with its sample rates and codec bytes, ending on a terminator at the file
length. `--all` walks a directory and totals the durations. When a file does
*not* close, it checks whether another complete VOC begins where the first one
ended, which is how `BALDRIC.SFX` turned out to be twelve files.

## `tools/music.py` → [notes/music.txt](../notes/music.txt)

Reads the eleven `AmBk` headers as big-endian words, verifies that the fourth
word equals member length minus twelve for all eleven, and prints event-byte
distributions. Factorises `BALDRIC.INS` and prints it as 7 × 11.

**What it could not do:** identify the format. The tool measures and declines to
name ([12](12-open-questions.md)).

## `tools/linkmap.py` → [notes/linkmap-parsed.txt](../notes/linkmap-parsed.txt)

Parses `BALDRIC.MAP` as the Turbo Pascal linker map it is: segment table, unit
list, source filenames, publics by value, and the derived animation table from
symbol spacing. With `--exe`, compares the map's image top and stack segment
against the shipping executable's MZ header and reports that they do not match.

The raw file is committed as [notes/linkmap.txt](../notes/linkmap.txt), because
it is text that somebody else may want to read differently.

## `tools/ports.py` → [notes/ports.txt](../notes/ports.txt)

Scans for hardware port access, grouped by device, and **separates a reliable
signal from a noisy one**: `BA imm16` (mov dx, imm16) followed by a DX-form
`in`/`out` within 24 bytes is two specific opcodes in sequence and rarely a
false positive; the one-byte `E4`/`E5`/`E6`/`E7` forms are single opcode bytes
that occur constantly in data.

The first version of this tool merged both counts and reported 132 DMA
controller "hits" in `_BALDRIC.EXE`, which was noise. Splitting the columns
dropped that to 0 reliable hits and left the real findings — AdLib at 0x388,
Sound Blaster at 0x226/0x22A, the VGA DAC at 0x3C8/0x3C9 — standing on their
own.

**What came back empty and is quoted as a result:** no graphics-controller or
CRTC access anywhere, which is what excludes EGA planar writes and Mode X.

## `tools/dosapi.py` → [notes/dosapi.txt](../notes/dosapi.txt)

Finds `mov ah, imm8` or `mov ax, imm16` followed by `INT 21h` or `INT 10h`
within 40 bytes and reports which DOS and BIOS functions are reachable, with
three specifically called out: get system date, set system date, get/set file
date stamp.

**This tool exists to produce a zero**, and it did: 0 sites for AH=2Ah in all
four executables ([03](03-the-forty-eight-year-shift.md)). It also produced the
`AH=4Bh EXEC` hit in `BALDRIC.EXE` that confirms the boot chain, and the
absence of any `B8 13 00 CD 10` that made the video-mode question harder than
expected.

## `tools/runtime.py` → [notes/runtime.txt](../notes/runtime.txt)

Compares the loose `BALDRIC.CFG`, `.HSC` and `.LSG` against the container's own
copies, prints both record layouts, and factorises `DEMO2.RUN`.

---

## Things measured that produced nothing worth a chapter

- **Accented characters and alternate encodings.** The eleven high bytes that
  survive the `--accent` test are all CP437 box-drawing glyphs in the error
  screens. Not one accented letter in the archive. English only, one font
  family, ASCII 0x20–0x7A.
- **Copy protection.** No INT 13h used for a check, no manual-lookup string
  family, no serial-number prompt, no disk-geometry read.
- **Shareware apparatus.** No nag, no registration, no ordering screen, no
  price, no "unregistered" string. In 2,036,866 bytes.
- **Packers.** 17 signatures × 4 executables = 68 tests, 0 hits, and the header
  arithmetic independently confirms nothing is packed.
- **Overlays.** `overlay past image = 0` four times, `e_ovno = 0` four times,
  and no `.OVR` file. The Turbo Pascal overlay variables in the symbol table
  are `System` unit boilerplate present in every TP 6/7 program.
- **A build path.** No drive letter, no backslash, no directory in the linker
  map or in any executable.
- **A second language.** One font, one string set, no localisation table. The
  only non-English word in the archive is `Nom`, in a placeholder high-score
  entry.
