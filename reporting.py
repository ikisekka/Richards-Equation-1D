"""Hydrology reports shared by the single-run and monthly drivers."""
import csv
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET

import numpy as np


def daily_stress(rows):
    """Difference cumulative records at midnight and the last partial day."""
    prev = rows[0]
    for row in rows[1:]:
        if row['time_h'] % 24 and row is not rows[-1]:
            continue
        fields = ('time_h', 'irrigation_mm', 'rain_mm', 'crop_ET_mm',
                  'actual_ET_mm', 'potential_root_uptake_mm', 'root_uptake_mm',
                  'soil_evaporation_mm', 'stress_hours')
        values = {k: row[k]-prev[k] for k in fields}
        demand = values['potential_root_uptake_mm']
        loss = max(0, demand-values['root_uptake_mm'])
        if loss < 1e-10:
            loss = 0.
        yield dict(model=row['uptake_model'], interval_days=row.get('interval_days'),
                   daily_budget_mm=row.get('daily_budget_mm'), day=int(prev['time_h']//24)+1,
                   duration_h=values['time_h'], irrigation_mm=values['irrigation_mm'],
                   rain_mm=values['rain_mm'], ET_demand_mm=values['crop_ET_mm'],
                   actual_ET_mm=values['actual_ET_mm'], potential_uptake_mm=demand,
                   root_uptake_mm=values['root_uptake_mm'],
                   evaporation_mm=values['soil_evaporation_mm'], shortfall_mm=loss,
                   reduction_pct=100*loss/demand if demand > 0 else None,
                   stress_h=values['stress_hours'], cumulative_stress_h=row['stress_hours'],
                   mean_theta=row['mean_theta'], depletion_mm=row['depletion_mm'],
                   irrigation_due=row['irrigation_due'])
        prev = row


def write_csv(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def totals(r):
    return [r['uptake_model'], r.get('interval_days'), r.get('daily_budget_mm')] + [
        r[key] for key in ('time_h','irrigation_mm','rain_mm','crop_ET_mm','actual_ET_mm',
                           'root_uptake_mm','soil_evaporation_mm','root_change_mm',
                           'net_root_drainage_mm','bottom_drainage_mm','stress_hours',
                           'first_stress_day','max_abs_error_mm')]


def charts(label, row):
    return [label, row['actual_ET_mm'], row['crop_ET_mm'], row['stress_hours'], row['mean_theta']]


# The distributed templates contain the styles, headings and native charts.
# Populate their two alternating sample rows using standard OOXML elements.
X = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
C = '{http://schemas.openxmlformats.org/drawingml/2006/chart}'
ET.register_namespace('x', X[1:-1])
ET.register_namespace('c', C[1:-1])


def populate(sheet, data, start):
    body = sheet.find(X+'sheetData')
    samples = list(body)[-2:]
    styles = [[cell.get('s') for cell in sample] for sample in samples]
    for sample in samples:
        body.remove(sample)
    for n, values in enumerate(data, start):
        row = ET.SubElement(body, X+'row', r=str(n), ht='19', customHeight='1')
        style = styles[(n-start)%2]
        assert len(values) == len(style)
        for j, value in enumerate(values):
            if value is None:
                continue
            cell = ET.SubElement(row, X+'c', r=f'{chr(65+j)}{n}', s=style[j],
                                 t='str' if isinstance(value,str) else 'n')
            ET.SubElement(cell, X+'v').text = str(value)
    dim = sheet.find(X+'dimension')
    if dim is not None:
        dim.set('ref', f'A1:{chr(64+len(style))}{n}')


def bind_chart(chart, data):
    # Resize both worksheet references and cached points for preview clients.
    for ref in list(chart.iter(C+'strRef')) + list(chart.iter(C+'numRef')):
        formula = ref.find(C+'f')
        col = formula.text.split('$')[1]
        formula.text = f'Overview!${col}$50:${col}${49+len(data)}'
        cache = ref[1]
        cache.find(C+'ptCount').set('val', str(len(data)))
        for i, row in enumerate(data):
            point = ET.SubElement(cache, C+'pt', idx=str(i))
            ET.SubElement(point, C+'v').text = str(row[ord(col)-65])


def workbook(path, template, overview, summary, daily, profiles):
    tables = [overview, summary, [list(d.values()) for d in daily], profiles]
    source = Path(__file__).with_name(template+'_template.xlsx')
    with ZipFile(source) as src, ZipFile(path, 'w', ZIP_DEFLATED) as dst:
        for name in src.namelist():
            raw = src.read(name)
            if name.startswith('xl/worksheets/sheet') and name.endswith('.xml'):
                sheet = ET.fromstring(raw)
                index = int(Path(name).stem[5:])-1
                populate(sheet, tables[index], 5 if index else 50)
                raw = ET.tostring(sheet, encoding='utf-8')
            elif '/charts/chart' in name and name.endswith('.xml'):
                chart = ET.fromstring(raw)
                bind_chart(chart, overview)
                raw = ET.tostring(chart, encoding='utf-8')
            dst.writestr(name, raw)


def single(rows, profiles):
    daily = list(daily_stress(rows))
    write_csv(Path('stress.csv'), daily)
    final = dict(rows[-1], max_abs_error_mm=max(abs(r['balance_error_mm']) for r in rows))
    overview = [charts(f"{r['time_h']:g}", r) for r in rows
                if r['time_h'] % 1 == 0 or r is rows[-1]]
    depths = ([final['uptake_model'], None, None, t, z, theta]
              for t,z,head,theta in np.vstack(profiles))
    workbook('Results.xlsx', 'single', overview, [totals(final)], daily, depths)


def batch(out, results):
    samples = [r for case in results for r in case[0]]
    summary = [case[1] for case in results]
    daily = [d for case in results for d in daily_stress(case[0])]
    write_csv(out/'daily.csv', samples)
    write_csv(out/'summary.csv', summary)
    write_csv(out/'stress.csv', daily)
    overview, depths = [], []
    for _, r, times, history, z in results:
        key = totals(r)[:3]
        overview.append(charts(f'{key[0]} {key[1]}d {key[2]}',r))
        for i in np.flatnonzero(np.isin(times,[0,24,168,336,504,672,720])):
            depths.extend(key+[times[i],depth,theta] for depth,theta in zip(z,history[i]))
    workbook(out/'Results.xlsx', 'month', overview, list(map(totals,summary)), daily, depths)
    from plot_month import compare
    compare(out, results)
