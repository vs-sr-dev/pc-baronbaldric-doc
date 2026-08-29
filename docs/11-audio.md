# Audio: forty-eight seconds of speech, eleven tunes, and two extensions that mean something else

There is no audio driver file in this archive. No `.DRV`, no `.ADV`, no
`.SND`, no Miles or HMI runtime. So the audio code is either linked into the
executables or it does not exist, and that is a question with an answer.

## The devices, from the port scan

```
python tools/ports.py _work/baron-baldric --all
```

```
=== _BALDRIC.EXE
    AdLib / OPL2       strong 3    0x388  register select  x3
    Sound Blaster      strong 2    0x226  DSP reset (base 220)  x1
                                   0x22A  DSP read              x1
    DMA controller     strong 132  (weak-signal noise; see below)
=== INTRO.EXE      AdLib strong 2,  Sound Blaster strong 2
=== CONFIG.EXE     AdLib strong 4,  Sound Blaster strong 4
=== BALDRIC.EXE    AdLib strong 0,  Sound Blaster strong 0
```

**AdLib and Sound Blaster, linked into all three large programs, and neither
into the launcher.** The tool separates a reliable signal — `mov dx, imm16`
followed by an `in`/`out` on DX, two specific opcodes in sequence — from the
one-byte `E4`/`E5`/`E6`/`E7` forms, which on a 100 KB image are mostly false
positives from data bytes. Only the reliable column is quoted here; the DMA
counts in the weak column are noise and are printed in the notes with a warning
attached rather than used.

The prediction was PC speaker and AdLib, with **no Sound Blaster digital
playback** ([00, P6.4](00-predictions.md)). That is comprehensively dead, and
`CONFIG.EXE` has a whole screen about why:

```
python tools/strdump.py _work/baron-baldric/CONFIG.EXE --min 30
```

```
                Sound Blaster Failure!
  A problem has been encounted initializing your Sound Blaster device.
  This may be due to a conflict in hardware such as a CD ROM drive.
  Try running this program again, and if the problem persists,
  disable any hardware devices that you don't need.
  We apologise for any inconvenience.

  There seems to be a DMA conflict with your Sound Blaster.
  This may be caused by another piece of hardware with the
  same address space as the Sound Blaster. eg. CD ROM drive.
  Check your Sound Blaster manual for more details.
  Because of this problem, the following program may not have
  sound effects.
```

A dedicated DMA-conflict diagnostic naming CD-ROM drives specifically. Nobody
writes that screen unless they are doing DMA transfers to a Sound Blaster and
have had support calls about it.

`CONFIG.EXE` also touches `0x201`, the game port, and carries a full joystick
calibration routine:

```
  [ESC] Exit   Center the joystick and press fire.
               Move stick to top left and press fire.
               Move to bottom right and press fire.
               -- Joystick calibration failed! --
```

And the eleven bytes of `BALDRIC.CFG` — one byte set to 1, ten zero — are what
all of that produces ([01](01-what-this-archive-is.md)). One byte per option,
ten of them never used, for a program with a sound device menu, a joystick
calibrator and a 25 KB interface.

## Eight Creative Voice files, and one of them is twelve

Seven `.SAM` members in `INTRO.BNK` and `BALDRIC.SFX` in `_BALDRIC.BNK` all
open with the literal `Creative Voice File\x1A` — the published Creative Labs
VOC header. The walk is self-checking: a chain of typed blocks, each a one-byte
type and a three-byte length, ending on a terminator at the file length.

```
python tools/voc.py _work/x --all
```

```
member                           file   samples    rate  seconds  walk
INTRO\SC_2B.SAM                 54641     54608    7042     7.75  exact
INTRO\SC_2A.SAM                 44621     44588    7518     5.93  exact
INTRO\SC_3.SAM                  47356     47323    7042     6.72  exact
INTRO\SC_4.SAM                  52487     52454    7042     7.45  exact
INTRO\SC_5.SAM                  57531     57498    7042     8.17  exact
INTRO\SC_6A.SAM                 40786     40753    7042     5.79  exact
INTRO\SC_6B.SAM                 38595     38562    7042     5.48  exact
BALDRIC\BALDRIC.SFX             32472      3844    8000     0.48  MISMATCH

8 VOC members, 368489 bytes, 339630 samples, 47.76 seconds total
distinct sample rates: 7042 Hz x6, 8000 Hz x1, 7518 Hz x1
```

**Forty-seven and three quarter seconds of eight-bit unsigned PCM**, all of it
version 1.10 VOC with a valid checksum, all of it uncompressed — codec byte 0,
no ADPCM anywhere.

The rates are the tell. 7,042 Hz is not a rate anybody chooses; it is what
comes out of `1000000 / (256 − 114)` when you write 114 into a VOC's time
constant, and 7,518 is `1000000 / (256 − 123)`. Six files share divisor 114 and
one has 123, which means somebody recorded a batch at one setting and one file
at another and never normalised them. `BALDRIC.SFX`'s 8,000 Hz uses divisor
131, which *is* a round number and was chosen.

Sample rates that low, at eight bits, for six to eight seconds a scene, is the
budget of a talkie in 1993 — and it lines up one-to-one with the six intro
scenes: `SC_2A`, `SC_2B` for scene 2, `SC_3`, `SC_4`, `SC_5`, `SC_6A`,
`SC_6B`. Seven audio files against six backdrops, six palettes and six cel sets
([10](10-screens-palettes-fonts.md)), with scenes 2 and 6 getting two clips
each and scene 1 getting none.

The prediction that there was **no digitised speech** ([00, P4.7](00-predictions.md))
was as wrong as a prediction gets: 336,017 bytes of `INTRO.BNK`'s 1,090,307 —
**30.8 %** — is digitised audio.

### BALDRIC.SFX is twelve VOC files in a trench coat

The walk on `BALDRIC.SFX` terminates at byte 3,877 of 32,472, which looked like
a broken file and is not:

```
python tools/voc.py _work/x/BALDRIC/002_BALDRIC.SFX
```

```
    NOT one VOC: 12 complete VOC files concatenated, covering 32472 of 32472 EXACT
      sub-VOC  2 at  3877, 1931 bytes      sub-VOC  8 at 13014, 3877 bytes
      sub-VOC  3 at  5808,  672 bytes      sub-VOC  9 at 16891, 8364 bytes
      sub-VOC  4 at  6480,  672 bytes      sub-VOC 10 at 25255, 1526 bytes
      sub-VOC  5 at  7152,  672 bytes      sub-VOC 11 at 26781, 1812 bytes
      sub-VOC  6 at  7824, 2595 bytes      sub-VOC 12 at 28593, 3879 bytes
      sub-VOC  7 at 10419, 2595 bytes
```

**Twelve complete VOC files, headers and terminators and all, glued end to end
and covering the member exactly.** Each carries its own twenty-six-byte header
and its own terminator block, so 312 bytes of the 32,472 are duplicated
headers that a purpose-built format would not have needed. Somebody ran
`copy /b` over a directory of sound effects.

The sizes hint at the effect list without decoding anything: three consecutive
sub-VOCs of exactly 672 bytes and two of exactly 2,595 are near-certainly
variants of one sound, and the 8,364-byte one is four times the length of most
of the others.

## Eleven `AmBk` members, and where the AdLib data really lives

`MUSIC.DTA` and `DT0` … `DT9` open with the four ASCII bytes `AmBk`.

```
python tools/music.py _work/x/BALDRIC
```

```
member                size     w1     w2     w3  w4=len  12+len  name      events
DT0                    680     11      1      0     668     680  'Work    '   330
DT1 .. DT9             680     11      1      0     668     680  'Work    '   330
MUSIC.DTA             9000      8      0      0    8988    9000  'Work    '  4490

the fourth header word equals (member length - 12) for 11 of 11 members
```

A four-byte magic, four sixteen-bit words read **high byte first** (the same
convention as the level headers and the packaged high-score record —
[08](08-levels-tiles-and-code-blobs.md)), and an eight-character name field that
says `Work` in all eleven files. The fourth word is the payload length and it
closes on the member length for every one of the eleven, which is what makes
the field order a measurement rather than an assumption.

Ten of the eleven are byte-for-byte the same size, 680, with identical headers.
`MUSIC.DTA` is thirteen times longer and has different header words — 8 and 0
where the others have 11 and 1.

The body is a stream of two-byte events, and the distributions differ sharply
between the two kinds:

```
MUSIC.DTA   4490 events   byte A range 0..5 (6 distinct)   byte B range 0..46 (31 distinct)
DT0..DT9     330 events   byte A 13-14 distinct            byte B 44-130 distinct
```

`MUSIC.DTA`'s first byte never exceeds 5 — six values, which is the number of
melodic voices an OPL2 has when three channels are given over to percussion —
and its second byte never exceeds 46, which is a plausible range for a note
number. 2,638 of its 4,490 events are `(0, 0)`. The `DT` files use a much wider
range in both bytes and are all exactly the same length, which reads as a
different sub-format rather than the same one with different notes.

**What `AmBk` is has not been identified**, and no attribution is offered here.
It is not the AdLib Visual Composer bank format, which has a version byte pair
and the ASCII signature `ADLIB-` at offset 2 — that check is what closes the
`.BNK` extension collision in [06](06-the-bnk-container.md), and it fails here
too. The honest statement is the structural one: eleven files, one magic, a
self-consistent length field, an eight-byte name, and a two-byte event stream.
The identification attempt and what it cost are in
[12-open-questions.md](12-open-questions.md).

## The instrument file

`BALDRIC.INS` is 77 bytes.

```
  77 / 11 = 7 remainder 0   <-- exact
  77 / 7  = 11 remainder 0  <-- exact
  as 7 records of 11 bytes:
    0  22 0B 95 4C 00 02 00 D4 DD 00 00
    1  00 82 E0 02 00 00 E6 E0 01 0C D5
    2  15 73 AF 00 D5 40 83 9F 00 0E 05
    3  11 F2 1F 00 05 08 F5 88 00 00 00
    4  00 B3 3F 00 08 00 AF F5 00 01 0D
    5  C0 F4 47 02 05 00 FF 06 00 00 13
    6  47 F0 F0 02 10 80 F0 F0 00 08
```

Eleven bytes is the size of the standard OPL2 instrument definition — two
operators of five registers each plus the feedback/connection byte — so
**seven instruments** is the reading that fits, and 77 = 7 × 11 is the only
factorisation that produces a number an FM synthesiser cares about. It is also
consistent with `MUSIC.DTA`'s first byte topping out at 5: six voices playing
from a palette of seven patches.

Seven is a small number of instruments for a game with eleven tunes, which is
exactly what an OPL2 title in 1993 would have.

## The second extension collision, closed

`.HSC` is the extension of the HSC-Tracker AdLib module format, and this
directory contains a `BALDRIC.HSC`. It is not one. An HSC module's instrument
table alone is 128 × 12 = 1,536 bytes before a single note of song data;
`BALDRIC.HSC` is **240 bytes** loose in the directory and **105 bytes** inside
the container, and both parse cleanly as high-score records with readable names
in them ([01](01-what-this-archive-is.md)). The size closes it before the
content has to.

Two extensions in one folder that both point at AdLib file formats and neither
of which is one. Both had to be checked, both came back negative, and both
negatives are worth as much as the positives — because the real AdLib data was
somewhere else entirely, under a magic nobody has a name for.

## What the audio adds up to

368,489 bytes of digitised sound, 9,000 bytes of music data, 6,800 bytes of
short tunes and 77 bytes of instruments: **384,366 bytes, 18.9 % of the whole
installation.** Nearly a fifth of this game is audio, and 87 % of that is the
intro's speech.

That is most of the answer to why `INTRO.BNK` is bigger than the game. Adding
up the graphic members on each side: the intro carries **753,608 bytes** of
backdrops, cels, palettes and fonts against `_BALDRIC.BNK`'s **556,701** of
sprites, tiles, screens, image banks and palettes — so the intro is already
ahead on artwork by 197 kilobytes before a single sample is counted. Then it
adds 336,017 bytes of recorded voice, and the game adds 32,472. Forty-seven
seconds of speech against half a second.
