# The sprite bank, and the only real codec in the game

`BALDRIC.SPR` is 144,567 bytes — an odd number, in a container full of even
ones — and it is the single largest thing in `_BALDRIC.BNK` after the icon
banks. It is also the only member in the whole archive that is compressed with
anything more interesting than run-length encoding.

```
python tools/spr.py _work/x/BALDRIC/009_BALDRIC.SPR
```

## The layout

```
    record:   [uint16 len][uint16 w][uint16 h][len - 4 bytes of run-list]
    run-list: repeated  [uint16 skip][uint16 count][count pixel bytes]
```

Little-endian this time, unlike the level and music headers
([08](08-levels-tiles-and-code-blobs.md)) — the sprite bank was written by the
Pascal side, in the machine's own byte order, and the tools that produced the
maps and the music were not.

`skip` advances a destination cursor without writing anything, which is how
transparency is expressed; `count` is a literal run of one-byte palette
indices. There is no repeat code and no dictionary: the only thing being
compressed is empty space.

## Two chains that have to close at once

```
record chain: 165 records, ends at 144567 EXACT
run-lists that close exactly on their record end: 165 of 165
```

The record chain has to land exactly on the file length, and *separately* each
of the 165 run-lists has to land exactly on its own record's end. Two hundred
and thirty independent closing conditions, all satisfied. A wrong hypothesis
does not survive one of those, let alone both.

```
frame sizes:
  50 x 50   x115   (2500 pixels each)
  40 x 40   x50    (1600 pixels each)
```

**165 frames in exactly two sizes.** No third size, no odd one out. 115 frames
at 50 × 50 and 50 at 40 × 40, which is a character sprite and something smaller
— an enemy, a projectile, or the same character in a different state — sharing
one bank.

## The stride is 256, and the width field is not the stride

This is the one genuinely surprising number in the file.

```
cursor total per frame (skip + count summed):
  40x40: cursor 10240 = 256 x 40  (w*h would be 1600)   x50 frames
  50x50: cursor 12800 = 256 x 50  (w*h would be 2500)   x115 frames
```

For every one of the 165 frames, the skips and counts sum to **exactly 256 × h**
— never `w × h`, and never `(h − 1) × stride + w`, which is what you would get
if the cursor stopped at the last written pixel. The run-list walks 256 bytes
per row and h rows, for both frame widths, with no exceptions.

So the frames were encoded against a **256-byte row pitch** that has nothing to
do with their declared width. A 50-pixel-wide sprite is stored as fifty rows of
256, of which at most fifty columns are ever written. The declared `w` and `h`
are the bounding box for the blitter to clip against; the run-list is over a
fixed-pitch surface.

Two readings fit and the file cannot choose between them. The frames may have
been cut from a 256-pixel-wide artwork sheet by a tool that emitted runs in
sheet coordinates and never re-based them. Or the blitter's destination is a
256-byte-pitch off-screen buffer — the linker map has a `HIDDENPAGE` pointer
and a `COPYPAGE` procedure ([07](07-the-linker-map.md)) — and the encoder was
written to match it. Either way the consequence is the same and it is
measurable: **206 of every 256 bytes of cursor movement in a 50-wide frame are
skipped past and never touched.** That is why the skip values cluster in the
240s.

## What the compression actually buys

```
record lengths: min 34 max 1622 mean 874.2
run-list pairs total   12199
literal pixels total   94781
skipped pixels total   1889219
header + pair overhead 49786 bytes (34.4 % of the member)
if every frame were stored raw at w*h: 367500 bytes; the member is 144567 (0.393 x)
```

367,500 bytes of bounding box compress to 144,567 — **39.3 %** — and only
94,781 of those output bytes are actual pixels. The other 49,786 bytes, more
than a third of the member, are the six-byte record headers and the 12,199
four-byte skip/count pairs.

Put the other way: the sprites contain 94,781 opaque pixels inside 367,500
pixels of bounding box, so **25.8 % of the average frame is drawn and 74.2 % is
transparent**. For a character sprite in a 50 × 50 box that is about right —
the figure occupies a tall narrow region and the corners are empty — and it is
why a transparency-only codec was the right choice. There is nothing here for
an LZ compressor to find that a skip count does not already express, and a skip
count decodes in about six instructions.

The smallest record is 34 bytes: six of header and 28 of run-list, which is
seven skip/count pairs and no more than a handful of pixels. The largest is
1,622.

## One frame, decoded

The tool renders any frame as ASCII by replaying its run-list into a
256-pitch buffer and printing the first `w` columns of each row. Space is a
skipped pixel, `.` is a written pixel of colour 0, and the ramp runs upward
from there:

```
python tools/spr.py _work/x/BALDRIC/009_BALDRIC.SPR --art 0
```

```
frame 0: 50 x 50, 1087 bytes, 84 pairs, stride 256
  |                            .                     |
  |                 .         .                      |
  |               . .     ....                       |
  |               ..::.:.:...    .                   |
  |                 :.....:.......                   |
  |             ... ....::::                         |
  |             ....::..:..:                         |
  |              ........:.:                         |
  |               ......::......                     |
  |                ::::::...........                 |
  |                   :..............                |
  |            ..     ................               |
  |           ....   ..................              |
  |          .:::.  ...................              |
  |         ..::.......................              |
  |         .:..........................             |
  |           ..  .....................:..           |
  |           ..    ...................:..:          |
  |           ..    ..................:.....         |
  |            .    ....................::.          |
  |            ..  ......................            |
  |            ..  ..............::.                 |
  |            ..   ...........:::                   |
  |            .:    .......:::::                    |
```

Eighty-four skip/count pairs for a fifty-row frame, so most rows are a single
run with one skip on each side, and the frame is a coherent figure with a thin
vertical element on the left — a staff, matching the `ABANGSTICKL` /
`ABANGSTICKR` / `ABANGSTICKDOWN` animations in the symbol table
([07](07-the-linker-map.md)).

## How 165 frames maps onto 30 animations

The linker map's animation table sums to **152 bytes of frame indices** across
thirty named animations. 152 one-byte indices into a bank of 165 frames is a
near-perfect fit: almost every frame is used exactly once, with a dozen or so
either shared between animations or reserved.

That is the useful cross-check between the two files, and it is worth being
precise about what it does and does not establish. It establishes that the
animation arrays are byte-wide indices into this bank and not something else,
because 152 bytes indexing 165 frames works and 152 bytes indexing anything
much larger would not. It does not establish which frame belongs to which
animation, because the map gives addresses and lengths, not contents — the
frame indices themselves live in the executable's data segment, and the
executable that shipped is not the one the map describes.

## The other image banks are not this format

`BALDY.ICO` (77,864 bytes, 35 images), `REWARD.ICO` (115,248, 68 images) and
`CONFIG.ICO` (25,368, 7 images) are named like this file's cousins and are
structurally simpler: a plain chain of `[w][h][w*h raw bytes]` with no
compression at all ([10](10-screens-palettes-fonts.md)). The game compresses
its animated character and stores everything else flat, which is a sensible
place to spend the one codec anybody wrote.
