"""Check the distributed starting files before editing student scenarios."""
import math
from pathlib import Path
from openpyxl import load_workbook

root = Path(__file__).resolve().parent / 'homework'
for n, count in enumerate([1,1,3,3,3,6,6,1,6]):
    folder = root / f'HW{n:02}'
    files = list(folder.glob('*.xlsx'))
    assert len(files) == count
    for p in files:
        b = load_workbook(p)
        soil, initial, rain, crop, settings = b.worksheets
        times = [c.value for c in settings['B'][7:27] if c.value is not None]
        assert times[0] == 0 and times[-1] == [6,48,72,72,72,720,720,720,720][n]
        assert times == sorted(set(times))
        assert crop['B7'].value == (.4 if n==4 else .6)
        assert crop['B5'].value == (0 if n < 5 else 7 if n == 7 else 6)
        assert initial['B5'].value == (-1 if n<4 else -2 if n==4 else -1.5)
        events = [row for row in rain.iter_rows(min_row=5,values_only=True) if row[0] is not None]
        end = total = 0
        for start, duration, rate, precip in events:
            assert start >= end and duration>0 and 0<=rate+precip<1000*soil['B9'].value
            end = start+duration
            total += duration*(rate+precip)
        assert end <= times[-1]
        if n in (5,6,8):
            treatment = int(p.stem[1])
            assert math.isclose(total,189 if treatment<=3 else 94.5)
            assert len(events)==[30,15,5][(treatment-1)%3]
            assert crop['B10'].value == p.stem.split('_')[1]
        else:
            assert math.isclose(total,[2,30,30,40,40,0,0,129.6][n])
print('All 30 weekly starter workbooks passed.')
