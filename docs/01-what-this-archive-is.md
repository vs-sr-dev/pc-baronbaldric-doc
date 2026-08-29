# What this archive is

Thirteen files, 2,036,866 bytes, no subdirectories.

```
python tools/census.py _work/baron-baldric
```

```
name               size    pct entropy  zero% ascii%   lastnz distinct
BALDRIC.CFG          11  0.00%   0.439  90.91   0.00        0        2
BALDRIC.EXE        4096  0.20%   6.756  13.79  33.23     4082      239
BALDRIC.HSC         240  0.01%   2.143  62.50  25.00      234       10
BALDRIC.ICO         766  0.04%   2.892  46.61  12.40      765       35
BALDRIC.LSG         240  0.01%   2.143  62.50  25.00      234       10
BALDRIC.PIF         545  0.03%   2.377  45.50  49.72      537       48
CONFIG.BNK        43676  2.14%   2.980  16.93  42.92    43675      107
CONFIG.EXE        54560  2.68%   6.558   4.93  42.80    54549      256
INTRO.BNK       1090307 53.53%   5.540  26.20  12.08  1090305      256
INTRO.EXE         64928  3.19%   6.699   4.36  37.02    64921      256
_BALDRIC.BNK     672721 33.03%   4.988  24.94  23.36   672719      256
_BALDRIC.EXE     104560  5.13%   6.875   7.20  35.30   104549      256
file_id.diz         216  0.01%   5.087   0.00 100.00      215       47

.BNK x3                 1806704 bytes  88.70 %
.EXE x4                  228144 bytes  11.20 %
byte-identical files
  BALDRIC.HSC, BALDRIC.LSG
```

Three containers are 88.70 % of the installation and four executables are
11.20 %; the remaining six files together are 1,818 bytes, less than a
thousandth. **The game is three containers, four programs and a handful of
crumbs**, and the crumbs turn out to be the most argumentative part of the
folder.

## The one file that is not part of the game

`file_id.diz` is dated 2012 — nineteen years after everything else — and is
the BBS-style description card of whoever packaged this directory. It asserts
six things:

> `Baron Baldric- A Grave Adventure (1993)(Manaccom Pty Ltd.) [Action]`
> Version 1.0 · English · Year 1993 · Publisher Manaccom Pty Ltd.

That is third-party metadata at the evidentiary level of a ZIP filename, and
every claim in it was tested against the bytes rather than accepted. Four of
the six turn out to be independently supported by the files themselves, one is
supported with a caveat, and one is unverifiable:

| `.diz` claim | verdict from the files |
|---|---|
| Title *Baron Baldric — A Grave Adventure* | **confirmed.** `BALDRIC.EXE` contains the literal `Baron Baldric - "A Grave Adventure"` |
| Version 1.0 | **confirmed.** Same string: `(ver 1.0  Nov 1992)` |
| Publisher Manaccom Pty Ltd | **confirmed**, with an address the `.diz` does not have: `Manaccom Pty Ltd`, `9 Camford St, Milton 4064, QLD AUSTRALIA`, in all three large executables |
| English | **confirmed for the interface**, with one oddity: the default high-score table shipped inside `_BALDRIC.BNK` has three placeholder entries reading `Name/Nom`, which is English and French |
| Year 1993 | **half right.** The game's own version string says **Nov 1992**; the build finished in February 1993 (see [02](02-thirteen-dates.md) and [03](03-the-forty-eight-year-shift.md)). 1993 is a defensible release year, but the product dates itself to 1992 |
| Genre Action | **not testable from the files.** What is testable: eleven 70 × 50 tile maps, a 165-frame walking-and-jumping sprite bank and thirty named animations including `AJUMPL`, `ACLIMB` and `ADIE`. That is a platformer, which is a reading, not a measurement |

The one thing the `.diz` does not say, and the files do, is **who wrote it**:

```
python tools/strdump.py _work/baron-baldric/_BALDRIC.EXE --min 6 --grep "CTV|Tony|Robert"
```

```
000105BD          CTV-Link        (c) Copyright    .  Tony Ball    .  Robert Crane
```

Two names and a house name, present in `CONFIG.EXE`, `INTRO.EXE` and
`_BALDRIC.EXE` alike, and absent from the packager's description card.

## This is somebody's installed directory, not an image of the medium

Three things say so, and they need saying once rather than at every turn.

The install directory has a name the game knows: an error screen in all three
large executables tells the user to *"Try deleting the file BALDRIC.CFG in the
**BARON** directory"*. There is no installer here, no `INSTALL.EXE`, no
`README`, no manual, no order form and no `.BAT` file — so what survives is
the contents of `C:\BARON` after somebody ran a setup program that is not in
the archive.

`BALDRIC.CFG` exists. Nothing in any container is named `BALDRIC.CFG`, and
`CONFIG.EXE` opens `baldric.cfg` by name at three separate call sites. So the
eleven bytes of `BALDRIC.CFG` were **written on the machine this folder came
from**, by somebody running the setup program. It is the one file here that is
unambiguously a player's and not a publisher's.

Nothing else is missing that the executables ask for. Every file name the
three big programs name — `baldric.sfx`, `baldric.spr`, `baldric.chr`,
`baldric.pal`, `baldric.opr`, `baldric.key`, `baldric.map`, `music.dta`,
`baldy.ico`, `reward.ico`, `graph.int`, `demo2.run`, `config.pal`,
`config.int`, `config.ico`, `flat.fnt` — is present as a member of one of the
three containers ([06](06-the-bnk-container.md)). Nothing was curated out.

## The three small files, said once

`BALDRIC.CFG` (11 bytes), `BALDRIC.HSC` (240) and `BALDRIC.LSG` (240) are
configuration and score state. Below is everything measurable about them; they
are not mentioned again except where a chapter needs one.

```
python tools/runtime.py _work/baron-baldric _work/x/BALDRIC
```

**`BALDRIC.CFG` is `01` followed by ten zero bytes.** One byte set, ten
reserved, and 54,560 bytes of `CONFIG.EXE` exist to produce it. That ratio —
eleven bytes of persisted state against a 54 KB configuration program — is the
honest measure of how much of `CONFIG.EXE` is presentation rather than
settings. The setup program is taken apart in
[05](05-executables-and-the-boot-chain.md) and its artwork in
[10](10-screens-palettes-fonts.md).

**`BALDRIC.HSC` and `BALDRIC.LSG` are byte-identical.** Same SHA-1
(`e5be5f71…`), zero differing byte positions, and the same modification
timestamp to the second. Both are ten identical 24-byte records:

```
     0  05 45 4D 50 54 59 00 00 00 00 00 00 02 00 00 04 00 00 0A 00 00 00 00 00  |.EMPTY..................|
```

A Turbo Pascal `string[11]` holding `EMPTY` (length byte 5, five characters,
six pad bytes) followed by twelve bytes of payload that are the same in all
ten records. An empty table, ten slots deep, written twice under two names.

**And the container disagrees with them.** `_BALDRIC.BNK` carries its own
`BALDRIC.HSC` and `BALDRIC.LSG` members, and they are 105 and 8 bytes — not
240 and 240 — with a completely different record size:

```
packaged rec 0: name='Robert Crane'  score 80
packaged rec 1: name='gggg'          score 79
packaged rec 2: name='Name/Nom'      score 0
packaged rec 3: name='Name/Nom'      score 0
packaged rec 4: name='Name/Nom'      score 0
```

Five records of 21 bytes, with a big-endian score longint — against ten
records of 24 bytes in the loose files. The packaged table is a **playtest
table**: one of the two credited authors is at the top with 80, and somebody
who mashed `gggg` into the entry field is second with 79.

So the folder contains two mutually incompatible high-score formats, and
neither one's literal text appears anywhere in any executable:

```
python tools/runtime.py ...     # then a literal search across all 13 files
BALDRIC.EXE    'EMPTY' -1   payload pattern -1
CONFIG.EXE     'EMPTY' -1   payload pattern -1
INTRO.EXE      'EMPTY' -1   payload pattern -1
_BALDRIC.EXE   'EMPTY' -1   payload pattern -1
```

`EMPTY` occurs in no executable and in no container member. Neither does the
twelve-byte payload. **Whatever wrote the two loose 240-byte files is not in
this archive**, and that is a finding rather than a gap — it is written up
with what was tried in [12-open-questions.md](12-open-questions.md).

## What is not here at all

No README, no manual, no `ORDER.FRM`, no registration text, no audio driver
file, no separate graphics file, no `.OVR` overlay file, no batch file, no
installer. A string search across all four executables for `shareware`,
`register`, `order` and `$` prices returns **nothing**:

```
python tools/strdump.py _work/baron-baldric/_BALDRIC.EXE --min 4 \
    --grep "shareware|regist|order"
# 0 runs printed
```

That absence is itself a result. This is not a shareware release with the nag
screen stripped; there was never a nag screen. It is a retail product that
installed into `C:\BARON`, and the only mailing address in it is the
publisher's, printed in the same string as the company name.
