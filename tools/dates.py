#!/usr/bin/env python3
"""Timestamp census: every file's modification time, the raw MS-DOS date and
time words it would encode to, a histogram of the distinct dates, and the
result of subtracting a candidate shift of N years from all of them.

The MS-DOS packed date word is  ((year-1980) << 9) | (month << 5) | day  and
the packed time word is  (hour << 11) | (minute << 5) | (second // 2).  The
year field is seven bits, so it spans 1980..2107 and a value of 60 or 70 is a
legal encoding rather than an overflow -- which is the whole point.

    python tools/dates.py _work/baron-baldric
    python tools/dates.py _work/baron-baldric --shift 48
    python tools/dates.py _work/baron-baldric --sweep 40 60
"""
import datetime as dt
import os
import sys
from collections import Counter


def dosfields(t):
    """Return (date_word, time_word, year_field) for a datetime."""
    yf = t.year - 1980
    date = (yf << 9) | (t.month << 5) | t.day
    time = (t.hour << 11) | (t.minute << 5) | (t.second // 2)
    return date, time, yf


def shift_years(t, n):
    """Subtract n from the DOS year field, keeping every other field."""
    try:
        return t.replace(year=t.year - n)
    except ValueError:          # 29 February into a non-leap year
        return t.replace(year=t.year - n, day=28)


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "_work/baron-baldric"
    shift = None
    if "--shift" in sys.argv:
        shift = int(sys.argv[sys.argv.index("--shift") + 1])
    sweep = None
    if "--sweep" in sys.argv:
        i = sys.argv.index("--sweep")
        sweep = (int(sys.argv[i + 1]), int(sys.argv[i + 2]))

    rows = []
    for nm in sorted(os.listdir(root)):
        p = os.path.join(root, nm)
        if not os.path.isfile(p):
            continue
        st = os.stat(p)
        m = dt.datetime.fromtimestamp(st.st_mtime)
        c = dt.datetime.fromtimestamp(st.st_ctime)
        a = dt.datetime.fromtimestamp(st.st_atime)
        rows.append((nm, st.st_size, m, c, a))

    print("modification times, and the MS-DOS words they encode to")
    print(f"{'name':<14} {'size':>8}  {'mtime':<19} "
          f"{'date':>6} {'time':>6} {'yearfld':>7}")
    for nm, sz, m, c, a in sorted(rows, key=lambda r: r[2]):
        d, t, yf = dosfields(m)
        print(f"{nm:<14} {sz:>8}  {m:%Y-%m-%d %H:%M:%S} "
              f" 0x{d:04X} 0x{t:04X} {yf:>7}")

    print()
    print("raw MS-DOS year fields present (field, count, decoded year)")
    yc = Counter(dosfields(r[2])[2] for r in rows)
    for yf, n in sorted(yc.items()):
        print(f"  {yf:>3}  x{n:<3}  {1980 + yf}")

    print()
    print("distinct calendar dates (date, count, files)")
    dc = {}
    for nm, sz, m, c, a in rows:
        dc.setdefault(m.date(), []).append(nm)
    for d in sorted(dc):
        print(f"  {d}  x{len(dc[d]):<3} {', '.join(sorted(dc[d]))}")
    print(f"  distinct dates: {len(dc)}")

    print()
    print("distinct timestamps to the second")
    tc = {}
    for nm, sz, m, c, a in rows:
        tc.setdefault(m, []).append(nm)
    coll = {k: v for k, v in tc.items() if len(v) > 1}
    print(f"  distinct: {len(tc)} of {len(rows)} files")
    for k, v in sorted(coll.items()):
        print(f"  collision  {k:%Y-%m-%d %H:%M:%S}  {', '.join(sorted(v))}")
    if not coll:
        print("  no two files share a timestamp to the second")

    print()
    print("create / access times (do they agree with mtime?)")
    for nm, sz, m, c, a in sorted(rows, key=lambda r: r[0]):
        flag = "same" if abs((c - m).total_seconds()) < 2 else "DIFFERENT"
        print(f"  {nm:<14} mtime {m:%Y-%m-%d %H:%M:%S}  "
              f"ctime {c:%Y-%m-%d %H:%M:%S}  {flag}")

    game = [r for r in rows if r[0].lower() != "file_id.diz"]
    lo = min(r[2] for r in game)
    hi = max(r[2] for r in game)
    print()
    print(f"game-file window   {lo:%Y-%m-%d %H:%M:%S} .. {hi:%Y-%m-%d %H:%M:%S}")
    print(f"span               {(hi - lo).days} days "
          f"({(hi - lo).days / 7:.1f} weeks)")

    if sweep:
        print()
        print(f"shift sweep N = {sweep[0]}..{sweep[1]}: window after "
              f"subtracting N years from every game file")
        print(f"{'N':>3}  {'window start':<19} {'window end':<19} "
              f"{'CFG':<19} plausible?")
        for n in range(sweep[0], sweep[1] + 1):
            s, e = shift_years(lo, n), shift_years(hi, n)
            cfg = [r for r in rows if r[0].upper() == "BALDRIC.CFG"]
            cg = shift_years(cfg[0][2], n) if cfg else None
            ok = "yes" if 1981 <= s.year <= 1999 else ""
            print(f"{n:>3}  {s:%Y-%m-%d %H:%M:%S} {e:%Y-%m-%d %H:%M:%S} "
                  f"{cg:%Y-%m-%d %H:%M:%S} {ok}")

    if shift is not None:
        print()
        print(f"all files with N = {shift} years subtracted")
        print(f"{'name':<14} {'shifted mtime':<19} {'yearfld':>7}")
        for nm, sz, m, c, a in sorted(rows, key=lambda r: r[2]):
            if nm.lower() == "file_id.diz":
                print(f"{nm:<14} {'(not shifted)':<19} "
                      f"{dosfields(m)[2]:>7}   {m:%Y-%m-%d %H:%M:%S}")
                continue
            s = shift_years(m, shift)
            print(f"{nm:<14} {s:%Y-%m-%d %H:%M:%S} {dosfields(s)[2]:>7}")

        print()
        print("bit test: is the shift an addition or a set of bits?")
        for yf in sorted(yc):
            base = yf - shift
            print(f"  field {yf:>3} = {yf:07b}   base {base:>3} = {base:07b}   "
                  f"base|{shift} = {base | shift:>3}   "
                  f"{'OR works' if (base | shift) == yf else 'OR FAILS'}")


if __name__ == "__main__":
    main()
