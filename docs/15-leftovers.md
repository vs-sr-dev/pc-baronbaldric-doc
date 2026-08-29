# Leftovers, and what to do next

Things that were measured, are true, and did not earn a chapter.

## DEMO2.RUN

363 bytes in `_BALDRIC.BNK`, named as a Pascal string constant in
`_BALDRIC.EXE` — the only member whose name is stored in upper case at the call
site while everything around it is lower case.

```
python tools/runtime.py _work/baron-baldric _work/x/BALDRIC
```

```
    363 / 3  = 121 remainder 0   <-- exact
    363 / 11 = 33  remainder 0   <-- exact
    distinct byte values: 27, max 105
    byte histogram: [(0,201), (4,32), (8,28), (1,18), (10,15), (2,14), (5,11), (9,8)]
       0  10 00 00 00 02 00 04 02 00 00 01 00 0A 00 00 08 04 00 0A 00 00 08 09 00
      24  0A 00 00 08 0D 00 09 00 00 08 00 00 0A 00 00 04 03 00 14 00 00 08 08 00
```

Twenty-seven distinct byte values in 363 bytes, 201 of them zero, nothing above
105. 363 factors as 3 × 121 and as 11 × 33. A recorded attract-mode input
playback is the obvious reading — the name says `RUN`, the `2` says there was a
`DEMO1` — and 121 records of three bytes would fit a
(duration, input, something) triple. Nothing here proves it, and there is no
`DEMO1.RUN` in the archive to compare against.

## The two tile sets differ by eight tiles

`BALDRIC.CHR` and `BALDRICB.CHR` are both 35,840 bytes, both 140 tiles of
16 × 16. Set A has ten all-zero tiles (99, 119, 128–135); set B has two (99 and
131). So set B fills in eight slots that A leaves blank, and both agree that
tile 99 — the one every level uses for empty space — is empty.

Neither set is a recolour of the other; they are different data. What decides
which one a level uses is not visible in the container.

## Six tiles are drawn and never used

Tiles 71, 72, 78, 91, 92 and 94 exist in both sets and appear in none of the
eleven levels. No level ever indexes past 139 either, so the set is complete and
slightly over-provisioned. Six unused tiles out of 140 is the residue of a
tile set that was finished before the levels were.

## The container's packing order is alphabetical, and the padding proves it

The uninitialised bytes in the tail of each name field carry the previous
name's tail ([06](06-the-bnk-container.md)), so the order in which the packing
tool saw the files is readable from the garbage. In all three containers the
members are in ASCII order by name, with `DT0`…`DT9` sorting between
`DIGIT.FNT` and `HIT1.BIN` and `HIT10.BIN` sorting before `HIT2.BIN`. A
directory glob, sorted, fed straight into the packer.

## The intro's file series line up one to one

Six backdrops (`SCB1`–`SCB6`), six palettes (`SCP1`–`SCP6`), six cel sets
(`SC1`–`SC6`) and seven sound files (`SC_2A`, `SC_2B`, `SC_3`, `SC_4`, `SC_5`,
`SC_6A`, `SC_6B`), plus a seventh backdrop and palette called `SCBOPS` and
`SCPOPS`. Scene 1 gets no audio; scenes 2 and 6 get two clips each. `OPS` is
not a number and does not fit the series — a title or credits screen with its
own palette is the reading, and it is a reading.

## `_BALDRIC.EXE` opens `baldric.hsc` three times and `baldric.lsg` twice

Five separate string constants for two filenames, at offsets 0x34F9, 0x7CA2 and
0xB75A for the scores and 0xC61D and 0xCA13 for the saved game. Turbo Pascal
does not pool identical string literals, so five call sites means five places in
the source that named the file. Next to one of them, at 0xCA2F, sits
`Level - ` — the only user-facing gameplay text in the whole executable.

## The launcher was compiled two years before the game it launches

`Portions Copyright (c) 1983,90 Borland` in `BALDRIC.EXE` against `1983,92` in
the other three. The launcher's 1,024-byte stack and 1,632-byte fixed heap are
also unlike anything else in the folder. Whoever wrote it wrote it once, it
worked, and it was never rebuilt when the toolchain moved on — which is exactly
what a four-kilobyte program that calls `EXEC` three times deserves.

## The apology screen has two spelling mistakes

`A system malfunction has occured!` and `will help by writting down the
following message`. Both survive into all three large executables, so they were
in a shared unit and nobody proofread it. There is a third in the Sound Blaster
diagnostic: `A problem has been encounted initializing your Sound Blaster
device.`

## The file that is not the game is the only one with a sane date

`file_id.diz`, 2012, 216 bytes, 100 % printable. It is the only file in the
folder that a normal `dir` would show a believable date for, and it is the only
one that has nothing to do with the product ([01](01-what-this-archive-is.md)).

---

# What to do next

Ordered by how much they would add against how much work they are.

**1. Find another file whose first four bytes are `AmBk`.** This is the single
highest-value lead in the repository and it costs one search. Eleven members
here use that magic; the format is not the AdLib Visual Composer bank, not
HSC-Tracker, and not anything the executables name. Four ASCII bytes are
searchable across any collection, and identifying it would also probably
explain why the level headers and the score records are big-endian
([12, questions 3 and 4](12-open-questions.md)).

**2. Find a second copy of this game.** Two questions collapse at once. If
another copy carries the same forty-eight-year offset, the shift travels with
the release; if it carries correct 1992–93 dates, the shift is an accident of
this lineage and question 9 is answered. And if it carries either of the two
high-score formats, question 1 is answered.

**3. Find any other Manaccom or CTV-Link title.** `CTV-Link`, `Tony Ball` and
`Robert Crane` appear in three of the four executables. The `.BNK` container
here is a general-purpose named archive with no game-specific fields in it at
all, which is exactly the shape of house tooling that gets reused. If a second
title uses it, the format stops being a curiosity and becomes a small engine.

**4. Disassemble the three `baldric.hsc` call sites.** The only way to settle
which high-score format the shipping executable actually writes, and therefore
whether the two loose 240-byte files are release files or somebody else's.
Turbo Pascal output is unusually readable and the call sites are located.

**5. Decode the `AmBk` event stream against the OPL2.** `MUSIC.DTA`'s first
byte never exceeds 5 and its second never exceeds 46; `BALDRIC.INS` is seven
eleven-byte records, which is the OPL2 instrument size. Writing those seven
patches into an emulated OPL2 and replaying the event stream would either
produce music or produce noise, and either answer is worth having.

**6. Render the run-length screens and the image banks to PNG.** Everything
needed is in `tools/img.py` and the palettes are 6-bit VGA; it is thirty lines
more. Deliberately not done here, because this repository contains no images
and adding a renderer that produces them would change what it is.

**7. Work out what the sixteen-byte level tail means.** It is identical in all
eleven levels, which means it cannot be solved by comparison inside this
archive and needs either an editor or another game's level file.

## What is deliberately not here

No assets, no images, no executables, no extracted container members. The
`notes/` directory holds the saved output of every tool run, which is what lets
a reader check any number in `docs/` without having the game — and
`notes/linkmap.txt` is the one file in `notes/` that is a verbatim copy of
something from inside the archive, because it is 16 KB of the developers' own
plain text and reproducing it in a summary would have been worse than
committing it.
