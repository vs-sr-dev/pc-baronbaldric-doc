# A Program Information File and an icon, in a DOS game

`BALDRIC.PIF` (545 bytes) and `BALDRIC.ICO` (766 bytes) are Windows 3.x
artefacts sitting in a directory that otherwise contains nothing but real-mode
DOS. They are also the only two files here whose layout was published, which
makes them the cheapest evidence in the archive: everything below is read from
a documented field, not inferred.

Both sizes were predicted to the byte before either file was opened
([00, P2.1 and P2.5](00-predictions.md)), and both came out exact. That is
luck in the sense that a different PIF Editor version would have produced a
different total; it is not luck in the sense that the arithmetic is forced once
you know which sections a stock 3.x PIF carries.

## BALDRIC.PIF: 545 bytes, and where they go

```
python tools/pifico.py _work/baron-baldric/BALDRIC.PIF
```

```
-- standard section, 369 bytes --
0x000 reserved            0x00
0x001 checksum            0x52
0x002 window title        'Baldric'
0x020 max memory          128 KB
0x022 min memory          128 KB
0x024 program path        'BALDRIC.EXE'
0x063 ms-dos flags        0x10
0x064 default directory   ''
0x084 program parameters  ''
0x0A5..0x0AC all zero
0x0AD..0x170 rest         189 zero bytes of 196

-- extension sections --
0x171 name 'MICROSOFT PIFEX'    next=0x0187 data=0x0000 len=369
0x187 name 'WINDOWS 386 3.0'    next=0x0205 data=0x019D len=104
      386: maxmem=640 reqmem=512 fgprio=100 bgprio=50 emsmax=1024
           emsmin=0 xmsmax=1024 xmsmin=0
      386: flags 3008 0000 002E 0000
0x205 name 'WINDOWS 286 3.0'    next=0xFFFF data=0x021B len=6
      286: xmsmin=0 xmsmax=0 flags=0x0000

369 + section headers + section data = 545 of 545  EXACT
```

369 for the standard section, then a 22-byte `MICROSOFT PIFEX` header whose
"data" is the standard section itself, then 22 + 104 for the 386 section and
22 + 6 for the 286 section. 369 + 22 + 22 + 104 + 22 + 6 = **545**. Nothing was
hand-edited into this file and nothing is missing from it; it is exactly what
the Windows 3.x PIF Editor writes when you fill in the boxes and save.

### The four assertions worth checking against the rest of the archive

**The program path is `BALDRIC.EXE`, not `_BALDRIC.EXE`.** The PIF points at
the four-kilobyte launcher, which is the whole argument for the underscore
naming in [05](05-executables-and-the-boot-chain.md) restated by an independent
file. Whoever made this shortcut understood that `BALDRIC` is what you run and
`_BALDRIC` is what runs.

**The window title is `Baldric`.** Seven characters. This is the earliest
primary-source statement of the product's short name in the folder, and it
outranks `file_id.diz` on every axis: it is contemporaneous, it is inside the
release, and it was written by the people who made the thing.

**The default directory field is empty.** So is the parameters field. The PIF
assumes it is sitting in the same directory as the program, which is what a
shortcut shipped inside `C:\BARON` would do
([01](01-what-this-archive-is.md)).

**The two memory requests disagree, and the standard section is the wrong one.**
The standard section asks for 128 KB minimum and 128 KB maximum. The 386
section asks for 512 KB required against 640 KB maximum. And the game itself,
run under plain DOS, refuses to start without enough memory and says so on a
dedicated error screen:

```
python tools/strdump.py _work/baron-baldric/CONFIG.EXE --min 20
```

```
    PROBLEM      ,There is not enough free memory available to
                 run this program.
     STATS       /Free:         You need:         Must find:
```

`_BALDRIC.EXE`'s own MZ header asks DOS for 55,120 bytes minimum and up to
590,000 ([05](05-executables-and-the-boot-chain.md)). Launched from the
standard section's 128 KB, it would never have run. That disagreement was
predicted ([00, P2.4](00-predictions.md)) on the grounds that the two numbers
live on different tabs of the PIF Editor and people set one and forget the
other, and here it is: a shortcut that works in enhanced mode and cannot work
in standard mode.

Two fields are left unattributed. The 386 section's flag words
(`3008 0000 002E 0000`) are not decoded here, because doing so from memory
rather than from a table is exactly the kind of confident-sounding guess this
repository is trying not to make. What can be said without a table: the
foreground and background priorities are the PIF Editor's defaults (100 and
50), EMS and XMS are both capped at 1024 KB with no minimum, and the 286
section is entirely zero — nobody filled that tab in at all.

## BALDRIC.ICO: 766 bytes, and where they go

```
python tools/pifico.py _work/baron-baldric/BALDRIC.ICO
```

```
ICONDIR reserved=0 type=1 count=1
  entry 0: 32 x 32, 16 colours, planes 0, bpp 0, 744 bytes at 22
    BITMAPINFOHEADER size=40 w=32 h=64 (mask doubles it) planes=1 bpp=4
    palette 16 entries at 62
    XOR mask 512 bytes at 126 (16 bytes/row x 32 rows)
    AND mask 128 bytes at 638 (4 bytes/row x 32 rows)
    6 + 16 + 40 + 64 + 512 + 128 = 766
```

A single 32 × 32 icon at four bits per pixel. Six bytes of `ICONDIR`, one
sixteen-byte directory entry, a forty-byte `BITMAPINFOHEADER` declaring height
64 because the AND mask is stacked under the XOR mask in the same bitmap, a
sixteen-entry BGRA palette, 512 bytes of pixels and 128 bytes of transparency.

Two details are worth pulling out.

**The palette is the stock Windows sixteen-colour VGA palette**, unmodified:
`#000000 #800000 #008000 #808000 #000080 #800080 #008080 #808080 #C0C0C0
#FF0000 #00FF00 #FFFF00 #0000FF #FF00FF #00FFFF #FFFFFF`. That is the
system palette an icon editor hands you, and nobody adjusted it.

**Seven of the sixteen entries are actually used**, indices 0, 2, 3, 7, 9, 11
and 15 — black, dark green, olive, grey, red, yellow and white. The artist drew
in seven colours out of sixteen, and 710 of the 1,024 pixels are opaque.

The `ICONDIRENTRY`'s `planes` and `bpp` fields are both zero while the
`BITMAPINFOHEADER` says 1 and 4. That is not damage: leaving those two
directory fields at zero and relying on the bitmap header was normal for
early-1990s icon editors, and Windows reads the header.

The tool renders it, because a 32 × 32 four-bit image is small enough to print:

```
  |   0BF3333BFBFBFBFBFBFBFBFBFBFBF|
  |   0FB3333FBFBFBFBFBFBFBFBFBFBF0|
  |   0BF333333BFBFBF77BF333300000 |
  |   0FB333333FBFBFB33FB333300    |
  |   0BFBFBF33BFBFBFBF77BF 3BF0   |
  |   0FBFBFB33FBFBFBFB33FB33FB0   |
  |    00BF33BF33BFBFBFBFBFBFBFB0  |
  |     0FB33FB33FBFBFBFBFBFBFBF0  |
```

Yellow (`B`) and olive (`3`) hatched together with a black outline (`0`), two
red pixels (`9`) in one corner and two grey ones (`7`) as eyes: a small figure
in a hat, drawn at the resolution of a Windows 3.1 Program Manager cell.

## Why these two files are here at all

Neither file is loaded by anything in this archive. The game is real-mode DOS;
it never asks Windows for anything, and `BALDRIC.ICO` is not referenced by any
string in any executable — the `.ICO` members that *are* referenced
(`BALDY.ICO`, `REWARD.ICO`, `CONFIG.ICO`) live inside the containers and are a
completely different format that happens to share three letters
([10](10-screens-palettes-fonts.md)).

What they are is a **Windows 3.x shortcut kit**, shipped so the product could be
double-clicked from Program Manager instead of typed at a `C:\>` prompt. In
1992 that was a selling point rather than a technicality, and it says something
about the intended buyer: someone with Windows 3.1 on the machine, running a
DOS game from inside it.

Their timestamps agree. Under the forty-eight-year shift
([03](03-the-forty-eight-year-shift.md)) the PIF is stamped **1992-12-25
09:31:08**, eleven minutes and forty seconds after `BALDRIC.EXE`, the program
it points at; and the icon is stamped **1992-12-28 05:24:04**, three days
later. The launcher was written, the shortcut was made for it the same morning,
and the icon was drawn after Christmas. Both sit in the middle of the build
window rather than at either end, which is exactly where an afterthought
belongs.
