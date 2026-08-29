# The .BNK container: one format, eighty-eight members, no directory

1,806,704 bytes in three files, 88.70 % of the installation, and no
subdirectories on the disk. So either the containers carry their own directory
or the offsets are hard-coded in the programs that read them. Neither, as it
turns out.

## The format, and why the walk is a proof

Every member is preceded by a twenty-two-byte record:

```
    string[4]  marker = '-ID-'                     5 bytes
    string[12] member name                        13 bytes
    uint32     member length, little-endian        4 bytes
    member data                             length bytes
```

The `-ID-` marker sits in front of **every member**, not once at the head of
the file. There is no file header at all: no magic, no version, no member
count, no offset table. The chain *is* the directory, and a reader has to walk
from byte zero to find anything.

That makes the hypothesis self-checking in a way that leaves no room for a
lucky guess. If any length field were misread, the next twenty-two-byte record
would not begin with `-ID-` and the walk would derail on the spot; if every
length is right, the final member has to end exactly on the file length. Both
conditions have to hold simultaneously, for every member, in all three files:

```
python tools/bnk.py _work/baron-baldric/CONFIG.BNK \
                    _work/baron-baldric/INTRO.BNK \
                    _work/baron-baldric/_BALDRIC.BNK
```

```
=== CONFIG.BNK    43676 bytes   members  4   walk ends at   43676 of   43676  EXACT
=== INTRO.BNK   1090307 bytes   members 31   walk ends at 1090307 of 1090307  EXACT
=== _BALDRIC.BNK 672721 bytes   members 53   walk ends at  672721 of  672721  EXACT
```

**Eighty-eight members, three exact closes.** The name field is a Turbo Pascal
`string[12]`, which is one length byte plus twelve characters — exactly the
width of an 8.3 filename with its dot. Names shorter than twelve leave
uninitialised bytes in the tail of the field, and those bytes are visibly
garbage from whatever the packing tool had in its string buffer a moment
earlier:

```
      # name                 off    length   pad
      0 BALDFNT.FNT           22      5824   8D
      1 SC1.BBK             5868     12352   2E 46 4E 54 8D
      2 SC2.BBK            18242    121656   2E 46 4E 54 8D
     16 SCP1.PAL          742782       768   4E 54 54 8D
```

`2E 46 4E 54` is `.FNT` — the tail of the previous member's name, still sitting
in the buffer. The tool that built these containers wrote a fixed-width field
over a Pascal string without clearing it, and the residue lets you read the
packing order off the padding.

## Overhead

```
CONFIG.BNK     payload 43588 bytes, overhead 88 bytes (0.201 %) = 4 x 22
INTRO.BNK      payload 1089625,     overhead 682 bytes (0.063 %) = 31 x 22
_BALDRIC.BNK   payload 671555,      overhead 1166 bytes (0.173 %) = 53 x 22
```

Twenty-two bytes per member and nothing else. 1,936 bytes of structure across
1.8 MB — 0.107 % — which is about as cheap as a named container gets, and is
the direct consequence of having no index: an offset table for eighty-eight
members would have cost more than the markers do.

The cost is paid at read time instead. To reach `BALDY.ICO`, the last member of
`_BALDRIC.BNK`, a reader must walk fifty-two records and seek past 594,835
bytes. On a 1993 hard disk that is a sequence of seeks rather than a single
one, and it explains why the three programs each get their own container:
`CONFIG.EXE` never has to walk past the four members it needs.

## The extension collision, closed

`.BNK` is also the AdLib instrument bank extension, and the collision has to be
closed rather than waved at. An AdLib bank opens with a version byte pair
followed by the six-byte ASCII signature `ADLIB-` at offset 0x02. These files
open with `04 2D 49 44 2D` — a Pascal `string[4]` containing `-ID-`:

```
CONFIG.BNK     0000  04 2D 49 44 2D 0A 43 4F 4E 46 49 47 2E 50 41 4C  |.-ID-.CONFIG.PAL|
INTRO.BNK      0000  04 2D 49 44 2D 0B 42 41 4C 44 46 4E 54 2E 46 4E  |.-ID-.BALDFNT.FN|
_BALDRIC.BNK   0000  04 2D 49 44 2D 0B 42 41 4C 44 46 4E 54 2E 46 4E  |.-ID-.BALDFNT.FN|
```

No `ADLIB-` signature in any of the three, at offset 2 or anywhere else. The
sizes settle it independently: an AdLib bank of 1,090,307 bytes would hold tens
of thousands of FM patches, which is not a thing anyone shipped.

**These are program data banks, named for the program they belong to.** Every
`.BNK` has an `.EXE` with the same stem, and the pairing is the naming
convention: `CONFIG.BNK` is what `CONFIG.EXE` reads.

There *is* real AdLib-shaped data in this game, and it is inside these
containers rather than being them — eleven members whose first four bytes are
`AmBk`, plus a 77-byte instrument file. That is [11](11-audio.md).

## What is inside each one

```
CONFIG.BNK   4 members
      # name              length    ent  zero%   asc%
      0 CONFIG.PAL           768  4.730  23.18  46.74
      1 FLAT.FNT            5824  1.622  66.83   0.00
      2 CONFIG.INT         11628  3.442  12.09   1.71
      3 CONFIG.ICO         25368  2.046   7.53   0.03
    bytes by extension: ico 25368, int 11628, fnt 5824, pal 768
```

The setup program's container is a palette, a font, one full-screen picture and
a set of seven interface graphics. Forty-three kilobytes to draw one screen,
which is what a 43 KB container for a program that persists eleven bytes of
state was always going to turn out to be
([01](01-what-this-archive-is.md)).

```
INTRO.BNK   31 members
    members by extension: bbk x6, fnt x2, int x9, pal x7, sam x7
    bytes by extension:   bbk 472444, sam 336017, int 264140, fnt 11648, pal 5376
```

Six scene backdrops, nine full-screen pictures, seven palettes, two fonts and
**seven digitised sound files**. This one member is 53.53 % of the whole
installation on its own, and the byte census answers the obvious question
about where a megabyte goes in 1993: **472,444 bytes of scene artwork
(43.4 %), 336,017 bytes of digitised audio (30.8 %), 264,140 bytes of
run-length-encoded full screens (24.2 %)** and 17,024 bytes of fonts and
palettes. The art is in [10](10-screens-palettes-fonts.md) and the audio in
[11](11-audio.md).

```
_BALDRIC.BNK   53 members
    members by extension: bin x10, bwp x1, chr x2, dta x1, fnt x4, hsc x1,
                          ico x2, ins x1, int x1, key x1, lsg x1, map x12,
                          opr x1, pal x2, run x1, sfx x1, spr x1
    bytes by extension:   ico 193112, spr 144567, chr 71680, map 55490,
                          int 53994, key 36440, opr 36196, sfx 32472,
                          fnt 18408, bin 10539, dta 9000, (none) 6800,
                          pal 1536, bwp 768, run 363, hsc 105, ins 77, lsg 8
```

Seventeen distinct extensions in one container: sprite banks, tile sets, level
maps, palettes, fonts, machine-code blobs, music, a digitised sound file, a
recorded demo, a default high-score table — and one member with no extension at
all repeated ten times (`DT0` … `DT9`).

## The member names are the source tree

Cross-referencing the eighty-eight names against the string tables of the four
executables produces a complete match in one direction: **every filename any
executable names is a member of some container.**

```
python tools/strdump.py _work/baron-baldric/_BALDRIC.EXE --min 5 --pascal
```

```
000033B9  baldric.sfx      0000A17E  baldric.pal      0000AB5E  Baldric.chr
00003560  Baldric.spr      0000A87D  baldric.opr      0000AB6A  Baldricb.chr
0000356C  bfont2.fnt       0000A891  Baldric.opr      0000ABA5  Baldy.ico
00003656  DEMO2.RUN        0000A89D  baldric.key      0000ABAF  Music.dta
00008018  graph.int        00008022  baldric.key      0000ABB9  baldric.ins
0000B8AB  reward.ico       0000B8B6  Baldric.spr      0000C578  bye.pal
```

Note the inconsistent capitalisation — `baldric.spr` at one call site and
`Baldric.spr` at another, `Baldric.opr` and `baldric.opr` twelve bytes apart —
which is what happens when the lookup is case-insensitive and two people are
typing. The container stores every name upper-cased, so it never mattered.

Three names appear in the executables that are *not* member names:
`baldric.cfg`, `baldric.hsc` and `baldric.lsg` are opened as loose files in the
game directory. `baldric.hsc` and `baldric.lsg` also exist as container
members, so the game ships a default and writes over it —
except that the two formats do not match, which is the puzzle in
[01](01-what-this-archive-is.md).

And one member is named by nothing at all. `BALDRIC.MAP` is 16,770 bytes,
95.36 % printable ASCII, and no string in any of the four executables opens
it. It is the best thing in the archive, and it gets
[the next chapter](07-the-linker-map.md) to itself.

## Compression: there is none

The prediction was RLE inside the members, on general grounds
([00, P4.5](00-predictions.md)), and that turned out to be half right in a way
worth stating precisely. **The container does not compress anything.** Member
lengths are stored raw and copied verbatim; the walk arithmetic proves it,
because a compressed member would need a second length field and there is only
one.

What compression exists is *inside individual members*, chosen per format:
thirteen members are run-length-encoded full screens
([10](10-screens-palettes-fonts.md)) and one is a skip/literal sprite bank
([09](09-sprites-and-the-run-list-codec.md)); the level maps and tile sets are
[08](08-levels-tiles-and-code-blobs.md). Everything else — tiles, fonts,
palettes, maps, audio, machine code — is stored as-is. The long zero runs in
the census are the giveaway:

```
INTRO.BNK      longest zero run  9573 bytes at 0x034D6D
_BALDRIC.BNK   longest zero run  2252 bytes at 0x01188E
```

A 9,573-byte run of zeroes does not survive any compressor. This is a container
that concatenates files and writes their names down, and that is all it does.
