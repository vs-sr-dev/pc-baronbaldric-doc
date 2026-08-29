# Predictions, written before opening a single file

Everything below was written from the directory listing alone: thirteen names,
thirteen sizes, thirteen timestamps, and the 216 bytes of `file_id.diz` quoted
to me second-hand. No file has been opened. No byte has been read. This page is
never rewritten; [13-prediction-scoring.md](13-prediction-scoring.md) scores it
afterwards and the wrong ones stay exactly as they are, because a prediction
that survives contact with the data teaches nothing and a prediction that dies
teaches where the model was wrong.

The rule I am holding myself to is that every prediction has to name the
measurement that would kill it. "It is probably compressed" is not a
prediction; "the whole-file Shannon entropy is above 7.5 bits per byte and the
longest zero run is under 32 bytes" is.

---

## 0. What I think I already know, and why it does not count

I have a prior about this title. I believe *Baron Baldric* is Australian
shareware from the early nineties and that Manaccom was a Brisbane publisher. I
am writing that down here, in quarantine, precisely so that it cannot leak into
the chapters as if it were a finding.

It is not evidence. Neither is `file_id.diz`, which was written in 2012 by
whoever packaged this folder and which asserts six separate things —

> `Baron Baldric- A Grave Adventure (1993)(Manaccom Pty Ltd.) [Action]`,
> Version 1.0, English, Year 1993, Publisher Manaccom Pty Ltd.

— **year, publisher, version, language, genre and title**. Each of those is a
claim by a third party nineteen years after the fact, at the same evidentiary
level as the name of a ZIP file. Every one of them gets tested against the
bytes, and the ones that cannot be tested go to
[12-open-questions.md](12-open-questions.md) with the measurement that failed
written next to them.

**P0.1** — At least one of the six `.diz` claims will be contradicted or left
unsupported by the files. *Measure:* a string census across all four
executables and all three containers for `1993`, `Manaccom`, `1.0`, and any
author name.

**P0.2** — The `.diz`'s single most likely error is the **year**, because the
build dates (see below) are the thing a 2012 packager could not see and the
box year is the thing they could. *Measure:* an embedded copyright string with
a year in it, in any executable, beats the `.diz`.

---

## 1. The thirteen dates

This is the largest anomaly in the folder and it gets the most detailed
prediction, because it is the one place where I can commit to arithmetic
rather than to vibes.

Twelve files carry 2040 or 2041. `BALDRIC.CFG` carries 2050-12-26 04:08:14.
Only `file_id.diz` (2012) is in a sane time, and it is the only file that is
not part of the game. The raw MS-DOS year fields are therefore **60, 61 and
70** (the field counts from 1980 in seven bits, range 1980–2107, so none of
these is an overflow — they are all perfectly legal values that something
chose).

### The shape of the window

2040-11-29 → 2041-02-07 is ten weeks and one day. Inside it the order is:
the biggest container first, the small container next, the executables last,
and the main executable last of all. That is not the shape of corruption. That
is the shape of a build log — assets frozen early, code iterated late, ship
build at the end.

**P1.1** — The twelve game files are shifted by a **single constant**, not by
twelve independent errors. *Measure:* subtract a candidate N from all twelve;
the relative spacing is unchanged by construction, so the test is whether one
N makes *every* file land in a plausible DOS window simultaneously. If two
files need different N, this dies.

**P1.2** — **N = 48 years.** In the raw seven-bit year field that is
60 → 12 (1992), 61 → 13 (1993), 70 → 22 (2002). The window becomes
**1992-11-29 → 1993-02-07**, ten weeks ending in early 1993, which is exactly
where a game the `.diz` calls 1993 should end its build.

I want to be honest about how weak the pin on 48 is. N = 47 gives
1993-11-29 → 1994-02-07 and N = 49 gives 1991-11-29 → 1992-02-07, and both of
those are also perfectly plausible windows for a DOS game. **The dates alone
cannot choose between 47, 48 and 49.** The tiebreaker has to come from inside
a file — a copyright year in a string, a `19xx` literal in the intro. I am
predicting 48 because it puts the ship build in the year the `.diz` claims and
because 48 = 0x30 is a suspiciously mechanical number, but if 47 wins I want
the record to show that I picked 48 for a reason that was half arithmetic and
half wishful.

**P1.3** — If N = 48 holds, the corruption is an **addition**, not a
bit-set. This is the sharp one. If something had OR'd the year field with
0x30, then 12 → 12|48 = 60 ✓ and 13 → 13|48 = 61 ✓ — both consistent — but
22 → 22|48 = **54**, which is 2034, not 2050. The `.CFG` field is 70, and
22 + 48 = 70 requires a carry out of bit 4. *Measure:* the three year fields
are 60, 61, 70; check whether 70 is reachable by OR from any plausible base.
It is not. So a stuck-bit or a mask is ruled out by the `.CFG` alone, and the
`.CFG` therefore earns its keep as the most informative timestamp in the
folder rather than being the annoying outlier it looks like.

**P1.4** — Under a constant shift, `BALDRIC.HSC` and `BALDRIC.LSG` land on
**1992-12-26 04:02:28**, which is *before* `_BALDRIC.EXE` at 1993-02-07. A
high-score file cannot predate the executable that writes it. So one of two
things is true, and I am predicting the second: either the shift is not
constant, or **`.HSC` and `.LSG` are not player files at all — they are
shipped defaults, written by the build**. Two files of identical length with
an identical timestamp to the second is what a build step produces, not what
two separate play sessions produce. *Measure:* the contents. A shipped default
high-score table has placeholder names and either zero or round scores; a
played one has a real name in it. Same for the saved game: a shipped `.LSG` is
a start-of-game state.

**P1.5** — That leaves **`BALDRIC.CFG` as the only genuinely player-written
file in the folder**, at 2002-12-26 under N = 48. And the Christmas-twice
coincidence the folder seems to be offering — `.HSC`/`.LSG` on 26 December
2040 and `.CFG` on 26 December 2050, six minutes apart on the clock — is not a
coincidence about *playing* at Christmas. It is one build day in December 1992
and one play session in December 2002 that happen to share a day-of-year. I
expect this to be the prediction that is right for the wrong reason, or wrong
for the right one.

**P1.6** — The shift happened **before these files reached this disk**. The
timestamps here are NTFS; whatever produced 2040 did so upstream. *Measure:*
there is no ZIP to check local-header-against-central-directory with, which is
the cheap test that closed this question on the previous DOS sample, so this
one has to be argued rather than measured, and it goes to open questions.

**P1.7** — Nothing in the code reads its own file dates. A shareware
expiry fence would need INT 21h/2Ah (get date) or 21h/57h (get file date), and
the anti-tamper reading of the 2040 stamps requires one of those to exist.
*Measure:* scan the unpacked executables for `B4 2A` / `B4 57` / `CD 21`
sequences with those function numbers loaded. **I predict this finds nothing**
and that "nothing" is the result, not a failed check.

---

## 2. The two free files: PIF and ICO

A Program Information File and an icon in a DOS game are documented formats
with published layouts. They are the only two files here I can predict to the
byte, so I am going to, because a prediction that resolves to an exact integer
is worth ten that resolve to "probably".

**P2.1** — `BALDRIC.PIF` is 545 bytes and I claim that number decomposes
exactly:

| part | bytes |
|---|---|
| standard PIF section | 369 |
| `MICROSOFT PIFEX` extension header | 22 |
| `WINDOWS 286 3.0` header + data | 22 + 6 |
| `WINDOWS 386 3.0` header + data | 22 + 104 |
| **total** | **545** |

369 + 22 + 22 + 6 + 22 + 104 = 545. If that is what it is, this is **stock
output from the Windows 3.x PIF Editor with nothing hand-edited about its
structure**, and the interesting part is not the format but the field values.
*Measure:* the extension section names should appear as literal ASCII at
offsets 0x171, 0x187 and 0x1A9-ish.

**P2.2** — The PIF's program path names `BALDRIC.EXE`, not `_BALDRIC.EXE`.
The whole point of a launcher is that it is the thing you point at. *Measure:*
read the 63-byte path field at 0x24.

**P2.3** — The PIF's window title is a human-readable game name, and it is
the **first primary-source statement of the title in the folder**. Whatever it
says outranks `file_id.diz`. *Measure:* the 30-byte title field at 0x02.

**P2.4** — The 386 extension section declares this a **full-screen,
exclusive** DOS application: no windowing, no background execution, and a
memory request that will disagree with the standard section's request, because
the two sections are edited on different tabs of the PIF Editor and people
routinely set one and forget the other. *Measure:* compare the standard
section's min/max KB against the 386 section's.

**P2.5** — `BALDRIC.ICO` is 766 bytes and that also decomposes exactly, to a
**single 32 × 32 icon at 16 colours** in the Windows 3.x `ICONDIR` layout:

| part | bytes |
|---|---|
| `ICONDIR` | 6 |
| one `ICONDIRENTRY` | 16 |
| `BITMAPINFOHEADER` | 40 |
| 16-entry BGRA palette | 64 |
| XOR mask, 32 × 32 × 4bpp | 512 |
| AND mask, 32 × 32 × 1bpp | 128 |
| **total** | **766** |

*Measure:* first six bytes are `00 00 01 00 01 00`, and the header at 0x16
declares width 32, height 64 (the doubled-height convention), planes 1, bpp 4.

**P2.6** — Both Windows files are dated 2040-12-25 and 2040-12-28 — the two
loosest dates in the build window, sitting after the containers and before the
executables. They were an afterthought, added once the game ran. *Measure:*
position in the sorted date list.

---

## 3. The four executables

`BALDRIC.EXE` 4,096 · `CONFIG.EXE` 54,560 · `INTRO.EXE` 64,928 ·
`_BALDRIC.EXE` 104,560.

**P3.1** — `BALDRIC.EXE` at exactly 4,096 bytes is a **launcher**, and the
underscore is its explanation. The user types `BALDRIC`; the launcher reads
`BALDRIC.CFG`, runs `CONFIG.EXE` if it is missing, then `INTRO.EXE`, then
`_BALDRIC.EXE`. The real game is prefixed with an underscore for exactly one
reason: **to get it out of the way of the name the user types**, so that
`BALDRIC` and `_BALDRIC` can coexist in one 8.3 directory. *Measure:* the
literal strings `_BALDRIC.EXE`, `INTRO.EXE`, `CONFIG.EXE` inside the 4,096
bytes, and an `EXEC` (INT 21h/4Bh) call.

**P3.2** — The 4,096 is padding, not content. *Measure:* the MZ header's
declared image size is less than 4,096 and the last non-zero byte is well
short of the end. If instead the declared size is exactly 4,096 and the last
byte is non-zero, this prediction is dead and the round number means something
else.

**P3.3** — `_BALDRIC.EXE` and `INTRO.EXE` are **packed**, and by the same
tool. 1993 shareware distributed on floppy had every reason to. *Measure:*
zero relocations in the MZ header plus a decompressor stub at the entry point;
and if a magic scan comes back empty that proves nothing, so the evidence is
the header arithmetic and the entropy shape, not the scan.

**P3.4** — The packer is **LZEXE 0.91 or PKLITE**, in that order of
likelihood, and *not* EXEPACK. EXEPACK was the Microsoft-toolchain answer and
this smells like a Borland shop. *Measure:* `LZ91` at offset 0x1C, or the
PKLITE banner.

**P3.5** — The compiler is **Borland**, C or Pascal, not Microsoft.
*Measure:* Turbo Pascal leaves `Runtime error ` and a distinctive
`Error   at 0000:0000` shape; Borland C leaves `Borland C++ - Copyright` in
the startup module and `DGROUP` overflow strings. Microsoft C leaves
`run-time error R6` strings. Exactly one of those families should appear.

**P3.6** — At least one executable carries an **overlay** — bytes past the
declared MZ image. With 43 KB and 1 MB of external containers to load, an
overlay manager is not needed, so I will guess this is *false* and the
containers are the overlay mechanism. Betting against myself here on purpose.

**P3.7** — The memory model is **large or compact**, not small. A game with a
672 KB data container is not addressing anything in 64 KB. *Measure:*
relocation-segment spread and the initial `SS:SP` against `e_minalloc`.

---

## 4. The three .BNK containers

1,806,704 bytes over three files, 88.70 % of the install, and no
subdirectories on disk. Either the containers carry their own directory or the
offsets are hard-coded in the executables that read them.

**P4.1** — **These are not AdLib instrument banks.** The extension collides
with the AdLib `.BNK` format and the collision has to be closed explicitly
rather than waved at. An AdLib bank opens with a version byte pair followed by
the six-byte signature `ADLIB-` at offset 0x02. *Measure:* that signature is
absent from all three files. Also, an AdLib bank of 1,090,307 bytes would hold
tens of thousands of instruments, which is not a thing.

**P4.2** — The three share **one house format**. The naming is the tell:
every `.BNK` has an `.EXE` with the same stem, which reads as "the data bank
for this program" and not "a bank of FM patches". *Measure:* compare the first
64 bytes of `CONFIG.BNK` and `INTRO.BNK`. If the field layout matches, one
format; if not, three unrelated files sharing three letters.

**P4.3** — There **is** an internal directory, at the head, and it is
count-then-entries. *Measure:* the free oracle — read a candidate entry count,
read the offsets, and check whether `offset[i] + length[i] == offset[i+1]` for
every i and whether the last one lands on the file length. That either closes
in one run or fails completely; there is no ambiguous middle.

**P4.4** — Entries are named. 8.3 or 12-byte name fields. *Measure:* ASCII in
the first 512 bytes at a fixed stride.

**P4.5** — The payloads are **compressed, by RLE, not by LZ**. A 1993
one-or-two-person DOS game compressing full-screen art almost always used run
encoding, because it decodes in twenty instructions. *Measure:* whole-file
entropy between 4.5 and 7.0 bits per byte — high enough not to be raw pixels,
too low to be LZ or Huffman output — plus visible periodicity in the byte
histogram. If entropy comes back above 7.8 it is LZ and I am wrong; if it
comes back below 4.0 it is raw art and I am wrong the other way.

**P4.6** — `INTRO.BNK` at 1,090,307 bytes is **53.53 % of the whole install
and it is full-screen artwork, not audio and not speech**. A 320 × 200
256-colour frame is 64,000 bytes raw; seventeen of those is 1,088,000, which
lands 2,307 bytes short of the file — close enough to be seductive and I do
not believe it, because seventeen frames would need seventeen palettes at 768
bytes each, or 13,056 bytes, and there is nowhere to put them. So it is
compressed, and there are **more than seventeen frames**. *Measure:* the
directory entry count.

**P4.7** — There is **no digitised speech**. Digitised audio in 1993 shareware
is the single most reliable way to fill a megabyte, so this is the prediction
most likely to blow up. *Measure:* an 8-bit unsigned PCM run has a byte
histogram clustered around 0x80 and a very specific autocorrelation; raw
Creative VOC blocks start with `Creative Voice File\x1A`. If either shows up,
P4.7 is dead and the intro is a talkie.

---

## 5. The three tiny files

**P5.1** — `BALDRIC.HSC` is a **high-score table** and `BALDRIC.LSG` is a
**saved game** ("last saved game"), and neither extension means what it means
elsewhere. `.HSC` is also the HSC-Tracker AdLib module format — a second
extension collision in the same folder, after `.BNK` — and 240 bytes cannot be
an HSC module, whose instrument table alone is 128 × 12 = 1,536 bytes.
*Measure:* the size closes it before the content does.

**P5.2** — The two files are **not identical** and **not the same structure**.
Same length and same second is a build artefact, not evidence of a shared
format. *Measure:* a byte diff, and the count of differing positions. If they
differ in fewer than ten bytes I am wrong and they are the same table twice.

**P5.3** — 240 factors usefully. My bet is **ten records of twenty-four
bytes** for the high scores: a name field of about sixteen with a score and a
level. *Measure:* the diff between `.HSC` and `.LSG` and the stride of any
ASCII in either.

**P5.4** — `BALDRIC.CFG` is `01` and ten zero bytes, and the eleven bytes are
**eleven one-byte fields, not a packed structure**. Byte 0 is the sound
device, set to 1. *Measure:* cross-reference against the option list
`CONFIG.EXE` presents as strings. If `CONFIG.EXE` offers a device menu whose
second entry is a card, byte 0 = 1 is that card; if the menu is
zero-based-with-none-first, byte 0 = 1 is "PC speaker".

**P5.5** — Eleven bytes of state against a 54,560-byte configuration program
means **`CONFIG.EXE` is mostly presentation**. The 43,676-byte `CONFIG.BNK`
is the picture it draws. *Measure:* `CONFIG.BNK`'s directory should hold a
small number of large entries — a backdrop and a font — not many small ones.

---

## 6. Graphics, audio and the things there are no files for

There is no audio driver file, no separate graphics file, no README, no
manual, no `ORDER.FRM`. Everything is inside a container or inside an
executable, and that absence is itself a claim about the architecture.

**P6.1** — Video is **VGA mode 13h, 320 × 200 × 256, chained**, and there is
no EGA path. A 1993 title whose intro is a megabyte is not spending that on
sixteen colours. *Measure:* `B8 13 00 CD 10` (or `CD 10` with `AX = 0x0013`)
in the executables, and the absence of `0x03CE`/`0x03C4` sequencer and graphics
controller port immediates that a planar or Mode X renderer cannot avoid.

**P6.2** — Palettes are **6-bit VGA DAC**, every component ≤ 63. *Measure:*
find a 768-byte run whose maximum byte is ≤ 63 — that is the check, and it is
decisive in one direction: if the maximum is ≤ 63 across 768 bytes by chance,
the odds are nil.

**P6.3** — The audio driver is **linked into the executables**, not in the
containers. There is no driver file, so it is one or the other, and a 1993
game keeps its OPL2 register writes in code. *Measure:* immediates `0x388`
and `0x389` in `_BALDRIC.EXE`; music *data* may still live in a container.

**P6.4** — Supported devices are **PC speaker and AdLib/OPL2**, and I predict
**no Sound Blaster digital playback**. *Measure:* the string list in
`CONFIG.EXE`, plus DMA controller port immediates (0x0A, 0x0B, 0x0C, 0x83) and
the SB DSP ports 0x22x. If the DSP reset port shows up, P6.4 dies and so does
P4.7.

**P6.5** — Sprite geometry is derived from the container, not guessed:
entries whose length factors as `w × h` plus a small header, with a common
width across a run of entries. *Measure:* factor every directory entry length
and look for a dominant divisor.

**P6.6** — Text is plain ASCII with **no accented characters and no font
remapping**, because the `.diz` says English and I expect it to be right about
that one thing. *Measure:* a high-byte census over the string runs. Any
clustering of 0x80–0xFF inside otherwise-printable runs would mean a remapped
row.

**P6.7** — There is a **shareware nag or ordering screen**, and it names the
publisher and a postal address. Version 1.0 of a shareware game always does.
*Measure:* strings containing `Manaccom`, `P.O.`, `Registration`, `$`, or a
telephone number pattern, in any executable or container. If the ordering text
is inside a compressed container this may need the container cracked first,
which is fine — it is a prediction about existence, not about location.

**P6.8** — There is **no copy protection** — no manual lookup, no code wheel,
no disk check. Shareware does not protect itself; it wants to be copied.
*Measure:* absence of INT 13h raw disk reads and absence of any "enter the
word on page" string family.

---

## 7. The three that would surprise me most

Ranked by how much I would have to revise if they came true.

1. **The three `.BNK` files do not share a format.** That would mean `.BNK`
   here is a convention rather than a container type, and it would make the
   `CONFIG`/`INTRO`/`_BALDRIC` triple a coincidence of naming rather than an
   architecture.
2. **`BALDRIC.EXE` is not a launcher.** Four kibibytes exactly is a strange
   size for anything else I can think of, and if it turns out to be, say, a
   data file with an MZ header bolted on, or a resident driver, the whole
   boot-chain chapter changes shape.
3. **The date shift is not constant.** If two files need two different N, then
   there is no single upstream event and the 2040s become thirteen separate
   accidents, which is much less interesting and much harder to write about
   honestly.

---

## 8. What this repository owes another one

The previous DOS sample in this collection carried a **1980** stamp on exactly
one file out of eighty-four, and that is documented at
[pc-heroquest-doc, docs/03](https://github.com/vs-sr-dev/pc-heroquest-doc/blob/main/docs/03-the-1980-stamp.md).
This archive sits at the opposite end of the same seven-bit field: 2040 and
2050 against 1980, twelve files out of thirteen against one out of
eighty-four.

**P8.1** — The two samples will turn out to be **different phenomena that
share a field**, not two instances of one. One file at the bottom of the range
is a clock that was never set; twelve files at the top of the range in a
coherent window is an arithmetic shift applied after the fact. *Measure:*
whether the shift here is constant (P1.1). If it is, the two cases cannot be
the same mechanism, because a constant shift applied to HeroQuest would have
moved all eighty-four of its files and it moved one.

That, and only that, is what leaves this repository and goes to the shared
CD32 checklist at
[cd32-platformnotes-doc](https://github.com/vs-sr-dev/cd32-platformnotes-doc),
which has carried a candidate sixth epoch for months and cannot falsify it on
Amiga because AmigaDOS counts from 1978 and a 1980 date there is just a date.
