# Open questions

Each one has the measurement that would settle it, and — the part that saves
the next person time — **what was already tried and what it returned**.

---

## 1. Who wrote the two loose 240-byte score files?

`BALDRIC.HSC` and `BALDRIC.LSG` in the game directory are byte-identical, 240
bytes, ten records of 24: a Turbo Pascal `string[11]` reading `EMPTY` plus
twelve bytes of payload. The container's own defaults are **105 and 8 bytes**
with a 21-byte record and a big-endian score
([01](01-what-this-archive-is.md)). Two mutually incompatible formats in one
folder.

**Tried and failed:**

- Literal search for `EMPTY`, `Empty`, `empty`, `\x05EMPTY` and `Name/Nom`
  across all four executables and all 88 container members. `Name/Nom` hits
  once — inside the container's own `BALDRIC.HSC`, which is where it came from.
  **`EMPTY` occurs nowhere in the archive except in the two loose files
  themselves.**
- Search for the twelve-byte payload `02 00 00 04 00 00 0A 00 00 00 00 00` and
  for the whole 24-byte record, in all four executables and all 88 members.
  **Not found, anywhere.**
- Timestamp check: both are stamped 1992-12-26 04:02:28 under the shift, which
  is *inside* the build window and *before* both `_BALDRIC.BNK` (1993-01-12)
  and `_BALDRIC.EXE` (1993-02-07).

**What would settle it:** a second copy of this game — a different release, a
different version, or the same title from another distributor — carrying either
format. Or any other Manaccom / CTV-Link title, since the two formats may
belong to two different programs built from the same source tree. Failing that,
disassembling `_BALDRIC.EXE`'s three references to `baldric.hsc` and finding
the record size it actually writes; that is a genuine reverse-engineering job
and out of scope here.

---

## 2. Is `BALDRIC.EXE` being exactly 4,096 bytes a coincidence?

`e_cblp = 0` and `e_cp = 8`, so the MZ header declares eight full 512-byte
pages and the file is exactly that. The last non-zero byte is at 4,082.

**Tried and failed:** comparing against the other three executables, whose
`e_cblp` values are 288, 416 and 112 — so the Turbo Pascal linker manifestly
does *not* round images up to a page boundary in general. That rules out
"padding by policy" and leaves either a one-in-512 coincidence or something
about this specific program. Checking whether the thirteen trailing zero bytes
are code, initialised data or slack requires knowing where the data segment
ends, which the shipping executable does not say and the linker map
([07](07-the-linker-map.md)) describes a different build of.

**What would settle it:** any other Turbo Pascal 6.0 launcher of similar shape,
to see how often the image lands on a page boundary. One file cannot answer a
question about a distribution.

---

## 3. Why is the tooling big-endian?

Four independent formats written by these developers put sixteen-bit values
most-significant byte first, on a little-endian machine, compiled by a
little-endian compiler:

| format | field | bytes |
|---|---|---|
| `LEV*.MAP` header | 70 × 50 | `00 46 00 32` |
| `LEV*.MAP` tail | eight words | `00 10 00 10 …` |
| `AmBk` music header | payload length | `23 1C` = 8,988 |
| packaged high-score record | score | `00 00 00 50` = 80 |

And one does not: `BALDRIC.SPR` is little-endian throughout
([09](09-sprites-and-the-run-list-codec.md)), as are the `[w][h]` image chains
and the container's own length fields.

So the split is not "this shop wrote big-endian" — it is **the Pascal side
wrote little-endian and some other toolchain wrote big-endian**, and the game
byte-swaps on load.

**Tried and failed:** looking for a name, a path or a tool banner in any of the
big-endian files. `AmBk` members carry an eight-byte name field and all eleven
say `Work`. The level files carry no strings at all. The linker map names seven
`.PAS` source files and no external tools.

**What would settle it:** identifying `AmBk` (question 4). A level editor and a
music editor written on a 68000 machine would explain all four cases at once,
and that is a hypothesis, not a finding.

---

## 4. What is `AmBk`?

Eleven members — `MUSIC.DTA` and `DT0` … `DT9` — open with those four ASCII
bytes, followed by four big-endian words of which the fourth is the payload
length, an eight-byte name field reading `Work`, and a two-byte event stream
([11](11-audio.md)).

**Tried and failed:**

- The AdLib Visual Composer bank format is excluded: it carries a version byte
  pair and the ASCII signature `ADLIB-` at offset 2, and no member has it.
- The HSC-Tracker format is excluded on size and on the same signature test.
- Searching all four executables for the literal `AmBk`: **not present.** The
  loader does not compare against the magic, so the magic is the *writer's*,
  not the reader's — which is why the identification has to come from outside.
- Structural analysis got as far as: `MUSIC.DTA`'s first event byte never
  exceeds 5 (six values, matching an OPL2's six melodic voices when three
  channels go to percussion) and its second never exceeds 46; the ten `DT`
  files use a wider range in both and are all exactly 680 bytes.

**What would settle it:** any other file with the same magic, from any program.
Four ASCII bytes are a searchable thing.

---

## 5. Do `DT0`…`DT9` correspond to `LEV1`…`LEV10`?

There are ten `DT` members, ten `HIT*.BIN` blobs and eleven levels. The `HIT`
files are numbered 1–10 and clearly per-level ([08](08-levels-tiles-and-code-blobs.md)).
The `DT` files are numbered 0–9.

**Tried and failed:** nothing in the container ordering resolves it — the `DT`
members sit between `DIGIT.FNT` and `HIT1.BIN` in packing order, which is
alphabetical and says nothing. All ten are the same size with identical
headers, so there is no length signal either.

**What would settle it:** the string table would, if `_BALDRIC.EXE` built the
name `DT` + digit at runtime, but it does not — there is no `DT` literal in any
executable, which means the names are constructed and the base index is in
code.

---

## 6. What are the eight words in the level tail?

Every `LEV*.MAP` ends with sixteen identical bytes, the same in all eleven
levels: `00 10 00 10 00 00 00 00 00 14 00 10 01 2C 00 F0`, which read
high-byte-first are **16, 16, 0, 0, 20, 16, 300, 240**.

**Tried and failed:** comparing across levels — they are identical, so there is
no variance to correlate against anything. Correlating 300 and 240 with the
geometry (70 tiles × 16 pixels = 1,120 wide, 50 × 16 = 800 tall, on a 320 × 200
screen) produces suggestive but unfalsifiable readings. 16 and 16 look like a
tile-sized start offset; 300 and 240 do not divide by 16.

**What would settle it:** a level editor, or a level file from a different game
using the same format with different values.

---

## 7. Why does the sprite codec use a 256-byte stride?

Every one of the 165 frames in `BALDRIC.SPR` has a skip-plus-count total of
exactly 256 × h, regardless of whether its declared width is 50 or 40
([09](09-sprites-and-the-run-list-codec.md)).

**Tried and failed:** testing the alternatives. `w × h` does not fit any frame.
`(h − 1) × stride + w` — the total if the cursor stopped at the last written
pixel — does not fit either. 320, the screen width, does not fit. The value is
256 for both frame sizes, so it is not derived from the frame at all.

**What would settle it:** knowing whether `HIDDENPAGE` points at a 256-pitch
buffer. The linker map gives the symbol and its size (a four-byte pointer) but
not what it points at, and the map describes a build that is not the one that
shipped.

---

## 8. Two sequencer-port writes in `_BALDRIC.EXE`

The reliable port scan finds `0x3C4` (VGA sequencer index) twice in
`_BALDRIC.EXE` and nowhere else. Everything else about the video path says
plain mode 13h ([10](10-screens-palettes-fonts.md)): no graphics controller, no
CRTC, a RAM back buffer and a linear 64,000-byte screen.

**Tried and failed:** the scan reports the `mov dx, imm16` site, not what is
written to the port afterwards. Two sites is too few to be a Mode X setup,
which needs the CRTC as well, and too many to dismiss.

**What would settle it:** disassembling around the two sites. Writing sequencer
register 4 is the standard way to leave chained mode, but it is also what a
routine that *restores* the adapter on exit would do.

---

## 9. What produced the forty-eight-year shift, and where?

The shift is established as constant and as an addition
([03](03-the-forty-eight-year-shift.md)). Its cause is not.

**Tried and failed:**

- **The cheap test does not apply.** On the previous DOS sample there was a
  ZIP, and comparing each entry's local file header date against its central
  directory date eliminated the container in one pass. This folder arrived
  loose; there is no second copy of any timestamp to compare against.
- NTFS creation times: all thirteen are the moment this copy was written to
  this disk, so the modification times travelled with the files and were not
  generated here.
- Anti-tamper: zero INT 21h/2Ah sites in all four executables, and the single
  57h site is Turbo Pascal library code in the setup program. Nothing in this
  game reads a date.

Two readings survive and this archive cannot separate them: a build machine
whose clock was forty-eight years fast for the whole ten weeks *and* still
forty-eight years fast in December 2002 when `BALDRIC.CFG` was written, or a
downstream tool that added 48 to the year field of every file in the directory
at once. The second explains the 2002 file better; neither is identified.

**What would settle it:** the original archive, if one exists, with its
container timestamps intact. Or a second copy of this game from a different
source, to see whether the shift travels with the files or with this particular
lineage.

---

## 10. Where was it built?

The linker map names seven source files — `BALDRIC.PAS`, `PAL.PAS`,
`SPRITES.PAS`, `MAP.PAS`, `EXTRAS.PAS`, `KEYHOOK.PAS`, `ALLOCS.PAS` — and not
one path, drive letter or directory. **Tried and failed:** searching the map
and all four executables for `:\`, for drive-letter patterns and for any string
containing a backslash. Nothing. The build machine leaves no trace.

---

## 11. What genre is it, from the files alone?

`file_id.diz` says "Action". The archive supports "a platformer" — eleven
70 × 50 tile maps with ladders and platforms, thirty named animations including
`AJUMPL`, `AFALLR`, `ACLIMB` and `ADIE`, a `LIVES` counter, a `SCORE` and a
`TREASURE` — but every one of those is an inference from a name, and names are
what the author chose to call things, not what the game does.

This is written down not because it matters much but because it is the honest
limit of the method. **Nothing in this repository has run the game.** Every
statement here is about bytes.
