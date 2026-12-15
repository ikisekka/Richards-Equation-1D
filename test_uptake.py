"""Exercise the Excel selection in memory without modifying the workbook."""
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
import runpy

import numpy as np
from openpyxl import load_workbook

folder = Path(__file__).resolve().parent


def case(method, head, et0=5):
    book = load_workbook(folder / 'Inputs.xlsx')
    crop = book['Crop and Evapotranspiration']
    crop['B10'] = method
    crop['B5'] = et0
    crop['B7'] = .305
    crop['B18'] = 1
    book['Initial Conditions']['B5'] = head
    book['Irrigation and Rainfall']['C5'] = 0
    with patch('openpyxl.load_workbook', return_value=book):
        model = runpy.run_path(str(folder / 'run_model.py'))
    with redirect_stdout(StringIO()):
        _, rows, _ = model['simulate']()
    row = rows[-1]
    assert row['uptake_model'] == method
    assert abs(row['actual_ET_mm'] - row['root_uptake_mm'] - row['soil_evaporation_mm']) < 1e-9
    assert abs(row['balance_error_mm']) < 1e-5
    assert row['actual_ET_mm'] <= row['crop_ET_mm'] + 1e-8
    print(method, head, row['root_uptake_mm'], row['soil_evaporation_mm'])
    return model, row


if __name__ == '__main__':
    model, uniform = case('Uniform', -1)
    assert np.isclose(uniform['root_uptake_mm'], 5)
    assert uniform['soil_evaporation_mm'] == 0
    for name in ['FAO-56', 'Feddes']:
        model, wet = case(name, -1)
        assert np.isclose(wet['root_uptake_mm'], 4.25)
        assert np.isclose(wet['soil_evaporation_mm'], .75)
        _, dry = case(name, -50)
        assert dry['root_uptake_mm'] < wet['root_uptake_mm']
        _, zero = case(name, -1, 0)
        assert zero['actual_ET_mm'] == 0
    assert np.allclose(model['feddes_stress']([0, -.1, -.175, -.25, -4, -77, -150, -200],
                                              model['heads']), [0,0,.5,1,1,.5,0,0])
    for depletion, expected in [(0,1), (5,1), (7.5,.5), (10,0), (11,0)]:
        assert np.isclose(model['fao_stress'](depletion, 10, .5), expected)
