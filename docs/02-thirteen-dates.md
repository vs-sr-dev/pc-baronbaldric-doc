# Thirteen dates, twelve of them in the future

Every file in this folder except `file_id.diz` is stamped 2040 or 2041, and
`BALDRIC.CFG` is stamped 2050. This chapter is the measurement. The
interpretation is [03](03-the-forty-eight-year-shift.md), and the two are kept
apart deliberately: the histogram below was drawn before any theory was
written down, so that the theory could not choose which numbers to look at.

```
python tools/dates.py _work/baron-baldric
```

## The raw table

```
name               size  mtime                 date   time yearfld
file_id.diz         216  2012-09-01 21:17:41  0x4121 0xAA34      32
INTRO.BNK       1090307  2040-11-29 17:28:12  0x797D 0x8B86      60
BALDRIC.EXE        4096  2040-12-25 09:19:28  0x7999 0x4A6E      60
BALDRIC.PIF         545  2040-12-25 09:31:08  0x7999 0x4BE4      60
BALDRIC.HSC         240  2040-12-26 04:02:28  0x799A 0x204E      60
BALDRIC.LSG         240  2040-12-26 04:02:28  0x799A 0x204E      60
BALDRIC.ICO         766  2040-12-28 05:24:04  0x799C 0x2B02      60
CONFIG.BNK        43676  2041-01-01 09:31:16  0x7A21 0x4BE8      61
CONFIG.EXE        54560  2041-01-11 03:54:02  0x7A2B 0x1EC1      61
INTRO.EXE         64928  2041-01-11 03:55:04  0x7A2B 0x1EE2      61
_BALDRIC.BNK     672721 2041-01-12 03:58:06  0x7A2C 0x1F43      61
_BALDRIC.EXE     104560  2041-02-07 22:34:04  0x7A47 0xB442      61
BALDRIC.CFG          11  2050-12-26 04:08:14  0x8D9A 0x2107      70
```

The `date` and `time` columns are the sixteen-bit MS-DOS packed words these
timestamps would encode to:
`date = ((year - 1980) << 9) | (month << 5) | day` and
`time = (hour << 11) | (minute << 5) | (second >> 1)`. The `yearfld` column is
that field on its own.

## The year field, which is the whole question

```
raw MS-DOS year fields present (field, count, decoded year)
   32  x1    2012
   60  x6    2040
   61  x5    2041
   70  x1    2050
```

The MS-DOS year field is **seven bits counting from 1980**, so it spans
1980–2107. **60, 61 and 70 are all perfectly legal values.** Nothing here
overflowed, nothing wrapped, nothing saturated. Some process wrote those
numbers on purpose, in the sense that they are what the arithmetic produced —
which is a different problem, and a more tractable one, than corruption.

Three distinct year fields for twelve game files is already informative: if
each file had been damaged independently the fields would scatter, and they do
not. Sixty for everything up to Christmas, sixty-one for everything after New
Year, seventy for the one file that is not part of the release.

## Ten distinct dates, and the shape they make

```
  2012-09-01  x1   file_id.diz
  2040-11-29  x1   INTRO.BNK
  2040-12-25  x2   BALDRIC.EXE, BALDRIC.PIF
  2040-12-26  x2   BALDRIC.HSC, BALDRIC.LSG
  2040-12-28  x1   BALDRIC.ICO
  2041-01-01  x1   CONFIG.BNK
  2041-01-11  x2   CONFIG.EXE, INTRO.EXE
  2041-01-12  x1   _BALDRIC.BNK
  2041-02-07  x1   _BALDRIC.EXE
  2050-12-26  x1   BALDRIC.CFG
  distinct dates: 10

game-file window   2040-11-29 17:28:12 .. 2041-02-07 22:34:04
span               70 days (10.0 weeks)
```

Excluding the 2050 outlier, the twelve game files occupy **exactly ten weeks**,
and the order inside that window is not random. The biggest container comes
first and the main executable comes last:

1. `INTRO.BNK` — the 1.09 MB intro container, ten weeks before anything else.
2. `BALDRIC.EXE` and `BALDRIC.PIF`, **eleven minutes and forty seconds apart**
   on the same morning. The launcher and the Windows shortcut for the launcher,
   made in one sitting.
3. `BALDRIC.HSC` and `BALDRIC.LSG`, **at the same second**, 04:02:28.
4. `BALDRIC.ICO`, two days later.
5. `CONFIG.BNK`, on New Year's Day.
6. `CONFIG.EXE` and `INTRO.EXE`, **sixty-two seconds apart** at four in the
   morning: two programs from one build run.
7. `_BALDRIC.BNK`, the game data, twenty-four hours and three minutes later.
8. `_BALDRIC.EXE`, the game itself, **twenty-six days after everything else**.

That is a build log. Assets frozen early, tooling and support programs in the
middle, the main executable iterated alone for another month and shipped last.
It is not the shape corruption makes; corruption does not put the biggest file
first and the main program last.

## Two collisions, and only two

```
distinct timestamps to the second
  distinct: 12 of 13 files
  collision  2040-12-26 04:02:28  BALDRIC.HSC, BALDRIC.LSG
```

One timestamp collision in thirteen files, and it is on the two files that are
byte-identical to each other ([01](01-what-this-archive-is.md)). Two files of
the same length with the same content and the same second were written by one
operation, not by two play sessions.

`CONFIG.EXE` and `INTRO.EXE` are sixty-two seconds apart, and `BALDRIC.EXE`
and `BALDRIC.PIF` are seven hundred seconds apart. Those are separate seconds,
so they are separate writes — but they are close enough that the pairing is
real.

There is one further coincidence worth naming because it looks like evidence
and is not. `BALDRIC.PIF` is stamped `09:31:08` and `CONFIG.BNK` is stamped
`09:31:16` — the same minute of the same hour, eight seconds apart, on dates a
week apart. Two files landing in the same clock minute on different days is a
1-in-1440 coincidence per pair, and with thirteen files there are seventy-eight
pairs, so one such hit is expected. It means nothing.

## The times of day

```
17:28  09:19  09:31  04:02  05:24  09:31  03:54  03:55  03:58  22:34
```

Four of the twelve are between 03:54 and 05:24 in the morning, and one is at
22:34. Three of the four early-morning stamps are the three consecutive files
`CONFIG.EXE`, `INTRO.EXE`, `_BALDRIC.BNK`, spanning 03:54:02 on one day to
03:58:06 on the next — which reads as the same person at the same desk at the
same hour on two consecutive nights. This is a two-person operation
([01](01-what-this-archive-is.md)) working through Christmas and New Year, and
the clock says so.

## The filesystem is not the source

```
create / access times (do they agree with mtime?)
  BALDRIC.CFG    mtime 2050-12-26 04:08:14  ctime 2026-08-29 11:38:43  DIFFERENT
  ...            (all thirteen files identical in this respect)
```

Every file's NTFS creation time is the moment this copy was written to this
disk; every modification time is decades earlier. So the modification times
**travelled with the files** and were not generated here. Whatever produced
2040 did so upstream of this machine, and the archive contains no evidence
about which link in that chain it was — no ZIP to compare local headers
against a central directory with, no installer, no log. That limitation is
recorded in [12-open-questions.md](12-open-questions.md) rather than papered
over.

## What this chapter refuses to conclude

The window is coherent, the ordering is sensible and the year fields are legal.
None of that says by how much the dates are wrong, or whether they are wrong by
a constant. Those are the questions in
[03](03-the-forty-eight-year-shift.md), and they are answerable — but only with
evidence from inside the files, not from the timestamps themselves.
