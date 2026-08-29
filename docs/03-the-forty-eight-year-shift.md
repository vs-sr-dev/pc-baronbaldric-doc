# The shift is forty-eight years, and it is an addition

Twelve files in a coherent ten-week window, all of it forty-eight years in the
future. This chapter pins the number, shows why it is an addition rather than a
stuck bit, and states the one thing that leaves this repository for the shared
CD32 checklist.

## Step one: the dates alone cannot do it

Subtracting N years from every game file leaves the shape of the window
untouched by construction, so the only question the timestamps can answer on
their own is *which N lands somewhere plausible*, and the answer is "most of
them".

```
python tools/dates.py _work/baron-baldric --sweep 40 60
```

```
  N  window start        CFG                 plausible?
 41  1999-11-29 17:28:12 2009-12-26 04:08:14 yes
 ...
 47  1993-11-29 17:28:12 2003-12-26 04:08:14 yes
 48  1992-11-29 17:28:12 2002-12-26 04:08:14 yes
 49  1991-11-29 17:28:12 2001-12-26 04:08:14 yes
 ...
 59  1981-11-29 17:28:12 1991-12-26 04:08:14 yes
```

**Nineteen values of N land the build in a DOS-plausible year.** That was
predicted ([00, P1.2](00-predictions.md)) and it is worth being blunt about:
anyone who picks a number here from the timestamps is guessing. The
discriminating evidence has to come from inside the files.

## Step two: the Borland runtime sets a floor

All four executables are Turbo Pascal ([05](05-executables-and-the-boot-chain.md))
and all four carry the runtime's own copyright string:

```
python tools/strdump.py _work/baron-baldric/CONFIG.EXE --min 6 --grep borland
```

```
BALDRIC.EXE    0x00B09   Portions Copyright (c) 1983,90 Borland
CONFIG.EXE     0x0C3C4   Portions Copyright (c) 1983,92 Borland
INTRO.EXE      0x0E7C4   Portions Copyright (c) 1983,92 Borland
_BALDRIC.EXE   0x181A4   Portions Copyright (c) 1983,92 Borland
```

Three of the four were linked against a runtime library whose own copyright
year is **1992**. A 1992 copyright notice cannot appear in an object file that
existed before 1992. That kills every N ≥ 49 outright: N = 49 puts the window
at 1991-11-29 to 1992-02-07, and the three largest programs in that window
would be carrying a copyright from their own future.

So **N ≤ 48**, from a string, without touching a date.

(The two years are also worth noticing in themselves. The launcher is on a
**1990** Borland runtime and the other three are on a 1992 one — a small shop
that upgraded its Turbo Pascal mid-project and never rebuilt the four-kilobyte
launcher, because there was no reason to. Attributing those to specific
products — Turbo Pascal 6.0 and 7.0 — is an identification rather than a
measurement, and it is not needed for the argument: the years alone do the
work.)

## Step three: the game dates itself

`BALDRIC.EXE`, the launcher, opens with the product's own version banner:

```
python tools/strdump.py _work/baron-baldric/BALDRIC.EXE --min 4
```

```
000000A0  Baron Baldric - "A Grave Adventure"  (ver 1.0  Nov 1992)
```

**November 1992.** And the earliest file in the window, `INTRO.BNK`, is
stamped the 29th of November. Line the candidates up against that:

| N | window starts | the version string reads |
|---|---|---|
| 46 | 1994-11-29 | 25 months stale on a version 1.0 |
| 47 | 1993-11-29 | 13 months stale on a version 1.0 |
| **48** | **1992-11-29** | **the same month the earliest file was written** |
| 49 | 1991-11-29 | dated in its own future — already excluded |

N = 48 is the only value that makes the November in the version string and the
November at the head of the build window the same November. Combined with the
floor from the Borland year, that is a two-sided pin, and it does not rest on
what anybody remembers about this game.

## What the window becomes

```
python tools/dates.py _work/baron-baldric --shift 48
```

```
INTRO.BNK      1992-11-29 17:28:12      12
BALDRIC.EXE    1992-12-25 09:19:28      12
BALDRIC.PIF    1992-12-25 09:31:08      12
BALDRIC.HSC    1992-12-26 04:02:28      12
BALDRIC.LSG    1992-12-26 04:02:28      12
BALDRIC.ICO    1992-12-28 05:24:04      12
CONFIG.BNK     1993-01-01 09:31:16      13
CONFIG.EXE     1993-01-11 03:54:02      13
INTRO.EXE      1993-01-11 03:55:04      13
_BALDRIC.BNK   1993-01-12 03:58:06      13
_BALDRIC.EXE   1993-02-07 22:34:04      13
BALDRIC.CFG    2002-12-26 04:08:14      22
```

Ten weeks from the end of November 1992 to the 7th of February 1993, with the
launcher and its Windows shortcut written on **Christmas Day**, the score files
on **Boxing Day at four in the morning**, the icon three days later, the setup
container on **New Year's Day**, and the shipping executable a month after all
of it. `file_id.diz` — the one file that is not the game's — is untouched at
2012.

`BALDRIC.CFG` lands on **2002-12-26**. It is the only file in the folder that
was written by a player rather than by the build
([01](01-what-this-archive-is.md)), and the shift puts that act ten years after
the game shipped and, by chance, on the same day of the year as the build's own
Boxing Day session.

## Step four: it is an addition, not a stuck bit

This is the measurement the `BALDRIC.CFG` outlier is for, and it was written
down in advance ([00, P1.3](00-predictions.md)).

If something had OR'd a mask into the seven-bit year field — a stuck pair of
bits, a bad mask, a corrupted byte — then every field would satisfy
`observed == original | mask`. Test it:

```
python tools/dates.py _work/baron-baldric --shift 48
```

```
bit test: is the shift an addition or a set of bits?
  field  60 = 0111100   base  12 = 0001100   base|48 =  60   OR works
  field  61 = 0111101   base  13 = 0001101   base|48 =  61   OR works
  field  70 = 1000110   base  22 = 0010110   base|48 =  54   OR FAILS
```

For the eleven release files a bitwise OR with 48 is indistinguishable from an
addition, because 12 and 13 have no bits in common with 48. **The one file that
separates them is `BALDRIC.CFG`**: 22 already has bit 4 set, so 22 | 48 = 54,
which decodes to 2034, and the field actually present is 70. Getting 70 from 22
requires a carry out of bit 4 — that is arithmetic, not masking.

So the single most annoying-looking file in the folder, the lone 2050 outlier
ten years adrift from everything else, is the file that makes the whole
question decidable. Had the archive contained only the eleven release files,
"addition" and "OR" would both have fitted and nothing could have chosen
between them.

## Step five: nothing in the game reads a date

The remaining reading worth excluding is deliberate tampering — an expiry
fence, a date check, an anti-copy trap. Any of those has to ask MS-DOS what day
it is, which means INT 21h function 2Ah, or has to read a file's stamp, which
means function 57h.

```
python tools/dosapi.py _work/baron-baldric --all
```

```
BALDRIC.EXE    get system date AH=2Ah: 0 sites    get/set file date AH=57h: 0 sites
CONFIG.EXE     get system date AH=2Ah: 0 sites    get/set file date AH=57h: 1 sites
INTRO.EXE      get system date AH=2Ah: 0 sites    get/set file date AH=57h: 0 sites
_BALDRIC.EXE   get system date AH=2Ah: 0 sites    get/set file date AH=57h: 0 sites
```

**Not one call to get the system date, in any of the four programs.** The
single 57h site is in `CONFIG.EXE`, the setup program, and function 57h is what
Turbo Pascal's `Dos` unit compiles `GetFTime`/`SetFTime` into — a library
routine linked in with the unit, in the one program that also does the most
file work. It is not in the game.

There is a date-adjacent call the game does make, in all three large programs:
AH=2Ch, get system *time*. That is `Randomize`. It seeds `RandSeed` and has
nothing to say about the year.

So the anti-tamper reading is dead on this sample, and it was
predicted dead ([00, P1.7](00-predictions.md)). **"Nothing found" is the
result**, and it has counts next to it.

## What is left, and what cannot be decided here

Two readings survive and this archive cannot separate them.

**A machine whose clock was set forty-eight years ahead.** Consistent with
everything: a constant offset, applied to a real build sequence, on a machine
whose date had been typed in wrong or whose real-time clock had failed in a way
that produced a plausible-looking but wrong year. Against it: the offset would
have to have persisted for the entire ten weeks *and* still have been in place
in December 2002 when `BALDRIC.CFG` was written, on what would then have to be
the same machine or its lineal successor, a decade later. That is a long time
for nobody to fix a clock.

**A tool downstream that added 48 to the year field.** Consistent with the
arithmetic being an addition and with the offset applying uniformly to release
files and to a player's file written ten years later — because a tool
reprocessing the whole directory at once does not care when each file was
made. This reading explains the 2002 file better than the clock reading does.
Against it: no such tool is identified, and the archive carries no container to
examine for a second copy of the timestamps.

The cheap test that would settle it does not exist here. On the previous DOS
sample in this collection there was a ZIP, and comparing each entry's local
file header date against its central directory date eliminated the container in
one pass. **This folder arrived loose.** That is recorded, with what was tried,
in [12-open-questions.md](12-open-questions.md).

## The note that goes to the CD32 checklist

The shared checklist at
[cd32-platformnotes-doc](https://github.com/vs-sr-dev/cd32-platformnotes-doc)
has carried a candidate sixth epoch for months and cannot falsify it on Amiga,
because AmigaDOS counts from 1978 and a 1980 date there is just a date. It has
one DOS sample so far. That sample is *HeroQuest*, documented at
[pc-heroquest-doc, docs/03](https://github.com/vs-sr-dev/pc-heroquest-doc/blob/main/docs/03-the-1980-stamp.md),
where exactly one file in eighty-four carries a 1980 stamp and the other
eighty-three are correct.

This is the second DOS sample, and it sits at the opposite end of the same
seven-bit field. Four things go back:

1. **A DOS timestamp anomaly can be a whole-directory property.** Twelve of
   thirteen files here, against one of eighty-four there. Two samples, two
   opposite answers to "file or chain", which means the question does not have
   one answer and any future sample has to be classified rather than assumed.
2. **Record the offset, not the year.** The useful quantity in both cases is
   the distance from the truth, not the label. There it was six days and
   nineteen hours past the epoch; here it is forty-eight years, uniform. A
   third sample that reports "2040" and nothing else is unusable.
3. **A single outlier can decide the mechanism.** One file ten years off the
   rest looked like noise and turned out to be the only file whose year field
   could distinguish an addition from a bitwise OR. On any future sample, do
   not discard the timestamp that does not fit the group — run the OR test on
   it specifically.
4. **The shift here is uniform across release files and a player file written
   ten years later.** That combination is hard for a build-machine-clock
   explanation and easy for a downstream-tool explanation, and it is a pattern
   worth looking for elsewhere: if an archive contains user-written files as
   well as release files and *both* carry the same offset, the offset was
   applied after the fact.

That is the whole of what leaves this repository. Everything else here is about
one Australian platformer.
