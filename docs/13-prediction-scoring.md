# Scoring the predictions

[docs/00-predictions.md](00-predictions.md) was written from the directory
listing alone and has not been edited since. This page marks it. The wrong ones
are the point of the exercise and they are given more room than the right ones.

**Forty-three predictions: twenty-four hits, six misses, eleven mixed, and two
right answers reached by arguments that turned out to be false.** The pattern
is consistent enough to be worth naming up front: **the model was well calibrated about structure and
badly calibrated about media.** Every prediction about how the container, the
executables and the boot chain would be organised came out right or nearly
right. Every prediction about what the bytes would turn out to *be* — packed or
not, speech or not, shareware or not — came out wrong.

---

## The best prediction in the set

**P1.3 — "If N = 48 holds, the corruption is an addition, not a bit-set."**

Written before any file was opened, with the discriminating test named in
advance: an OR with 48 reproduces year fields 60 and 61 from 12 and 13, but
turns 22 into 54 and not 70, so `BALDRIC.CFG` alone can tell the two apart.

```
  field  60 = 0111100   base  12 = 0001100   base|48 =  60   OR works
  field  61 = 0111101   base  13 = 0001101   base|48 =  61   OR works
  field  70 = 1000110   base  22 = 0010110   base|48 =  54   OR FAILS
```

Exactly as specified, on the exact file specified, with the exact arithmetic
specified. It also correctly identified in advance that the one file that
looked like noise would be the one that made the question decidable
([03](03-the-forty-eight-year-shift.md)).

The neighbouring prediction **P1.2** — that N is 48 — was right, and the
honesty attached to it was right too: the sweep found **nineteen** values of N
that land in a plausible DOS year, exactly as the prediction warned, and the
tiebreaker had to come from a copyright string and a version banner rather than
from any date.

---

## Right, and for the right reason

| # | prediction | outcome |
|---|---|---|
| P0.1 | at least one `.diz` claim contradicted or unsupported | **hit** — year is half wrong, genre untestable |
| P0.2 | the year is the `.diz`'s most likely error, and an embedded copyright will beat it | **hit** — `(ver 1.0 Nov 1992)` beat "1993" |
| P1.1 | a single constant shift, not twelve independent errors | **hit** |
| P1.5 | `BALDRIC.CFG` is the only genuinely player-written file | **hit** |
| P1.6 | the shift happened upstream of this disk | **hit** — all thirteen NTFS creation times are 2026 |
| P2.1 | PIF = 369 + 22 + 22 + 6 + 22 + 104 = 545 | **hit to the byte** |
| P2.2 | the PIF names `BALDRIC.EXE`, not `_BALDRIC.EXE` | **hit** |
| P2.3 | the PIF window title is the first primary-source product name | **hit** — `Baldric` |
| P2.5 | ICO = 6 + 16 + 40 + 64 + 512 + 128 = 766, one 32 × 32 at 16 colours | **hit to the byte** |
| P2.6 | both Windows files sit mid-window, an afterthought | **hit** |
| P3.1 | `BALDRIC.EXE` is a launcher and the underscore frees the typed name | **hit** — three program names, one `EXEC`, `e_maxalloc == e_minalloc` |
| P3.5 | the compiler is Borland, not Microsoft | **hit** — Turbo Pascal, and the predicted `Runtime error ` signature is exactly what identified it |
| P3.6 | *betting against myself:* no overlay, the containers are the mechanism | **hit** — `overlay past image = 0` in all four |
| P4.1 | not AdLib instrument banks; no `ADLIB-` signature | **hit** |
| P4.2 | the three containers share one house format | **hit** |
| P4.4 | entries are named, 8.3-width field | **hit** — Pascal `string[12]`, 13 bytes |
| P5.3 | the loose score file is ten records of twenty-four bytes | **hit**, exactly |
| P5.5 | `CONFIG.EXE` is mostly presentation; `CONFIG.BNK` is few large entries | **hit** — four members, 25 KB of them one image bank |
| P6.2 | palettes are 6-bit VGA DAC, every component ≤ 63 | **hit** — eleven palettes, maximum exactly 63 |
| P6.3 | the audio driver is linked into the executables, not in a file | **hit** |
| P6.6 | plain ASCII, no accents, no remapped row | **hit** — 91 glyphs covering 0x20–0x7A; the only high bytes embedded in text are eleven CP437 box-drawing glyphs in the error screens |
| P8.1 | this sample and the HeroQuest one are different phenomena sharing a field | **hit** |

---

## Right answer, wrong argument

These are worth more than the clean hits, because in both cases the reasoning
that produced the right answer was false, and it would have produced a wrong
answer on the next archive.

**P6.8 — "There is no copy protection, because shareware does not protect
itself; it wants to be copied."**

There is no copy protection: no INT 13h raw disk access used for a check, no
manual-lookup string family, nothing. The conclusion is correct.

The argument is nonsense, because **this is not shareware**. There is no nag
screen, no registration text, no order form, no price and no "unregistered
version" string anywhere in 2 MB. It is a retail product that installs into
`C:\BARON` and prints a publisher's postal address only when it crashes
([01](01-what-this-archive-is.md)). Plenty of 1993 retail games *did* carry
manual lookups. The right answer came out of a premise that was simply untrue,
and on a different title the same reasoning would have produced a confident
miss.

**P6.1 — "Video is VGA mode 13h, 320 × 200 × 256, with no EGA path. *Measure:*
`B8 13 00 CD 10` in the executables."**

The conclusion is right. The named measurement **failed**: that byte sequence
occurs nowhere in any of the four executables, because `SETMODE` takes the mode
as a parameter and Turbo Pascal never emits the literal
([07](07-the-linker-map.md)). The answer had to be reached four other ways —
every full screen decoding to exactly 64,000 bytes, every palette maxing at 63,
the DAC ports written while the CRTC and graphics controller are not, and a
startup gate that says *"VGA card (256K) or better"*.

Predicting the conclusion and predicting the test are separate skills, and this
one got the first and not the second.

---

## Mixed

**P1.4 — `.HSC` and `.LSG` are shipped defaults, not player files.** The
reasoning ("two files of identical length with an identical timestamp to the
second is what a build step produces") holds up, and the timestamp evidence
supports it. But the prediction assumed the game wrote them, and the search for
the literal `EMPTY` and for the twelve-byte payload found **nothing in any
executable or container member**. So they are release files by every available
sign and by no positive proof, and the container's own defaults are a
completely different format. Confidence was too high; direction was right.

**P1.7 — nothing in the code reads a date.** True for INT 21h/2Ah — zero sites
in all four programs. Not quite true for 57h: `CONFIG.EXE` has one, which is
Turbo Pascal's `Dos` unit compiling `GetFTime`/`SetFTime`. The prediction said
"this finds nothing"; it found one library artefact in the one program that is
not the game.

**P2.4 — the 386 section declares full-screen exclusive, and the two memory
requests disagree.** The disagreement is real and dramatic: 128 KB in the
standard section against 512 KB required in the 386 section, for a program
whose own MZ header asks DOS for 55 KB minimum. The "full-screen exclusive"
half was **not measured**, because decoding the 386 flag words from memory
rather than a table is exactly the guess this repository refuses to make. Half
scored, half declined.

**P3.7 — the memory model is large or compact, not small.** Ill-posed: Turbo
Pascal has no memory models in the C sense. The nearest measurement — nineteen
distinct relocation segments across 3,291 relocations, a 55,120-byte minimum
allocation and a 590,000-byte maximum — says "far everything", which is what
the prediction was reaching for. But the question as asked does not apply to
the program that was found.

**P4.3 — there is a directory at the head, count-then-entries.** Wrong on
shape, right on method. There is **no directory and no count**: a `-ID-` marker
sits in front of every member and the chain is the index
([06](06-the-bnk-container.md)). But the "free oracle" the prediction named —
check whether offset + length lands on the next offset, and whether the last
lands on the file length — is exactly the test that cracked it, and it closed
on the byte three times over.

**P4.5 — the payloads are RLE-compressed; entropy between 4.5 and 7.0.** The
entropy came in at 5.540 for `INTRO.BNK` and 4.988 for `_BALDRIC.BNK`, inside
the predicted band. Run-length encoding does exist here — thirteen full screens
use it. **And the reason the entropy is in that band has nothing to do with
either.** The containers compress nothing at all; most members are raw
eight-bit paletted art, which lands in that entropy range naturally. The number
was right for a reason the prediction did not contain, which is the definition
of a lucky number.

**P4.6 — `INTRO.BNK` is full-screen artwork, not audio, and holds more than
seventeen frames.** More than seventeen: yes, thirty-one members. Artwork
dominant: yes, 69 % by bytes. "Not audio and not speech": no — 30.8 % of it is
recorded voice.

**P5.1 — `.HSC` is high scores, `.LSG` is a saved game, and neither is
HSC-Tracker.** The HSC-Tracker exclusion is clean and closes on size alone. The
high-score reading is confirmed by the container's copy, which has names and
scores in it. **`.LSG` as a saved game is not supported**: the loose `.LSG` is
byte-identical to the loose `.HSC`, so it is a second copy of the same score
table, and the container's `.LSG` is eight bytes.

**P5.4 — `BALDRIC.CFG` is eleven one-byte fields with byte 0 the sound
device.** The shape is right — one byte set, ten zero. The semantics are
**unresolved**, and cannot be resolved from this archive: the prediction's
measurement was to cross-reference against the option list `CONFIG.EXE`
presents as strings, and `CONFIG.EXE` presents its options as *pictures*
(`CONFIG.ICO`, seven images, 25 KB) rather than as text. The test was well
chosen for a program that does not exist.

**P6.5 — sprite geometry from directory entry lengths factoring as w × h.**
Worked better than predicted for the image banks, which carry explicit
`[w][h]` headers rather than needing to be factored. Failed completely for
`BALDRIC.SPR`, whose member length is odd and whose per-frame geometry is in
per-record headers behind a compression layer.

**P6.7 — there is a shareware nag or ordering screen naming the publisher and a
postal address.** The publisher and postal address are there —
`Manaccom Pty Ltd`, `9 Camford St, Milton 4064, QLD AUSTRALIA` — but on a crash
report screen, not an order form. There is no nag, no ordering screen and no
price, because the premise was wrong.

---

## Misses

**P3.2 — the 4,096 bytes are padding; the declared image is smaller.** No. The
MZ header declares exactly 4,096 (`e_cblp = 0`, `e_cp = 8`) and the file is
exactly 4,096. Thirteen trailing zero bytes exist but are inside the declared
image. The other three executables all have a non-zero `e_cblp`, so the linker
does not round up in general, and whether this is a one-in-512 coincidence is
now an open question rather than a resolved one.

**P3.3 — `_BALDRIC.EXE` and `INTRO.EXE` are packed, by the same tool.**
Comprehensively wrong. All four executables carry full relocation tables — 32,
1,997, 2,121 and 3,291 entries — and a packed image has zero. Nothing in this
archive is packed. The prediction's own caveat ("if a magic scan comes back
empty that proves nothing") was correct and irrelevant: the header arithmetic
settled it in the other direction.

**P3.4 — the packer is LZEXE 0.91 or PKLITE.** Moot, and wrong by
construction.

**P4.7 — there is no digitised speech.** The worst miss in the set, and it was
flagged in advance as "the prediction most likely to blow up". There are
**eight VOC members totalling 368,489 bytes and forty-seven and three quarter
seconds of eight-bit PCM**, and one of those eight is twelve concatenated VOC
files. The predicted test (a byte histogram clustered at 0x80, or a literal
`Creative Voice File\x1A`) would have found it instantly; the prediction just
pointed the wrong way.

**P5.2 — `.HSC` and `.LSG` are not identical and differ in more than ten
bytes.** They are byte-identical. Same SHA-1, **zero** differing positions. The
reasoning — "same length and same second is a build artefact, not evidence of a
shared format" — was exactly backwards: same length and same second turned out
to be evidence of the same file written twice.

**P6.4 — PC speaker and AdLib, and no Sound Blaster digital playback.** Wrong.
The Sound Blaster DSP reset and read ports are in all three large programs, and
`CONFIG.EXE` carries a two-screen diagnostic about Sound Blaster DMA conflicts
with CD-ROM drives. This miss is downstream of P4.7 — having decided there was
no digitised audio, there was no reason to expect DMA hardware.

---

## The three predicted surprises, none of which happened

The prediction page ranked three outcomes by how much revision they would
force: the containers not sharing a format, `BALDRIC.EXE` not being a launcher,
and the shift not being constant. **None of them occurred.** All three
structural guesses held.

That is the shape of the whole scorecard. Reasoning about how a small
two-person shop would organise a DOS product in 1993 — a launcher, a house
container, a data bank per program, an underscore to free up a filename — was
reliable. Reasoning about what was inside the bytes was not, and the two big
misses (no packing, and forty-seven seconds of speech) were both cases of
applying a general prior about "1993 shareware on floppies" to a product that
turned out to be neither shareware nor especially constrained.
