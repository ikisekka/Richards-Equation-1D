"""Compare 30 days of irrigation with the supplied HYD 110 loam example."""
import csv
import itertools
import runpy
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import numpy as np
from openpyxl import load_workbook

folder = Path(__file__).resolve().parent
destination = folder / 'examples/month'


def trial(case):
    method, interval, daily = case
    book = load_workbook(folder / 'Inputs.xlsx')
    soil, initial, events, crop, settings = book.worksheets
    initial['B5'] = -1.5
    for row, value in [(5,6),(6,1.05),(7,.6),(10,method),(11,.9),(12,.15)]:
        crop.cell(row,2).value = value
    for row in events.iter_rows(min_row=5, max_col=4):
        for cell in row:
            cell.value = None
    # The last weekly event covers just two days. Preserve equal totals.
    for row, day in enumerate(range(0,30,interval),5):
        duration = min(interval,30-day)*daily/6
        for col, value in enumerate((day*24,duration,6,0),1):
            events.cell(row,col).value = value
    for row in range(8,28):
        settings.cell(row,2).value = None
    for row, day in enumerate([0,1,7,14,21,28,30],8):
        settings.cell(row,2).value = day*24
    # Pass each scenario in memory so no student workbook is overwritten.
    with patch('openpyxl.load_workbook', return_value=book), redirect_stdout(StringIO()):
        model = runpy.run_path(str(folder/'run_model.py'))
        profiles, rows, history = model['simulate']()
    error = max(abs(x['balance_error_mm']) for x in rows)
    assert np.isfinite(history).all() and error < .001
    assert np.allclose([rows[-1]['infiltration_mm'],rows[-1]['crop_ET_mm']],[30*daily,189])
    assert all(abs(x['actual_ET_mm']-x['root_uptake_mm']-x['soil_evaporation_mm'])<1e-7 for x in rows)
    samples = [dict(interval_days=interval, daily_budget_mm=daily, day=x['time_h']//24, **x)
               for x in rows if x['time_h']%24 == 0]
    assert len(samples)==31 and samples[-1]['day']==30
    print(case, samples[-1]['actual_ET_mm'], error, flush=True)
    return samples, dict(**samples[-1], max_abs_error_mm=error)


def save(name, records):
    with (destination/name).open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


if __name__=='__main__':
    destination.mkdir(parents=True,exist_ok=True)
    cases = itertools.product(['Uniform','FAO-56','Feddes'],[1,2,7],[3.15,6,6.3])
    with ProcessPoolExecutor(2) as pool:
        results = list(pool.map(trial,cases))
    save('daily.csv',[row for samples,_ in results for row in samples])
    save('summary.csv',[last for _,last in results])
