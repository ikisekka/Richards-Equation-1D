"""Check daily reporting, water accounting and the distributed Excel reports."""
from pathlib import Path
import csv
import math
from openpyxl import load_workbook
from reporting import daily_stress

base = Path(__file__).resolve().parent/'examples'
month = base.parent/'Results/month'


def read(file):
    with file.open() as f:
        return list(csv.DictReader(f))


def check():
    # A final partial day with zero uptake demand has no defined percentage.
    rows = read(base/'management.csv')
    for row in rows:
        for k, v in row.items():
            if k != 'uptake_model' and v:
                row[k] = float(v)
    partial = list(daily_stress(rows[:7]))[-1]
    assert partial['duration_h'] == 6 and partial['reduction_pct'] is None
    checks = [(base,1,1)]
    if (month/'summary.csv').exists():
        checks.append((month,27,810))
        daily = read(month/'stress.csv')
        cases = read(month/'summary.csv')
        assert len(daily) == 810 and len(cases) == 27
        for i, case in enumerate(cases):
            group = daily[30*i:30*(i+1)]
            first = next((r['day'] for r in group if float(r['stress_h'])>0), '')
            assert first == case['first_stress_day']
            for key, total in [('stress_h','stress_hours'),('actual_ET_mm','actual_ET_mm'),
                               ('root_uptake_mm','root_uptake_mm'),('irrigation_mm','irrigation_mm')]:
                assert math.isclose(sum(float(r[key]) for r in group), float(case[total]), abs_tol=1e-7)
            for r in group:
                assert -1e-8 <= float(r['stress_h']) <= 24+1e-8
                assert math.isclose(float(r['reduction_pct']),100*(1-float(r['root_uptake_mm'])/
                                    float(r['potential_uptake_mm'])),abs_tol=1e-6)
    for folder, count, days in checks:
        book = load_workbook(folder/'Results.xlsx')
        assert len(book['Overview']._charts) == 3
        assert book['Summary'].max_row == count+4
        assert book['Daily'].max_row == days+4
        assert book['Profiles'].max_row == 4 + (400 if count == 1 else 18900)
        for chart in book['Overview']._charts:
            for series in chart.series:
                ref = series.val.numRef
                assert ref.numCache.ptCount == book['Overview'].max_row-49
    print('Passed daily stress, treatment totals, chart and workbook checks.')


if __name__ == '__main__':
    check()
