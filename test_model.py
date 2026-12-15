"""Run python test_model.py to check representative HYD 110 schedules."""
import numpy as np
import run_model as m


def check(hours, events, root, head, et, cells=100):
    m.method = "Uniform"
    m.evap_rate = 0.0
    m.TIMES = list(range(0, hours+1, 12))
    m.events = events
    m.root, m.INITIAL_HEAD, m.et = root, head, et/24
    m.CELLS = cells
    m.dz = m.DEPTH/cells
    m.weights = np.clip(root-np.arange(cells)*m.dz, 0, m.dz)
    m.sink = m.et/1000/root*m.weights/m.dz
    m.taw = 1000*root*(m.fc-m.wp)
    m.trigger = m.mad*m.taw
    _, rows, _ = m.simulate()
    last = rows[-1]
    assert abs(last['infiltration_mm']-sum((b-a)*(i+p) for a,b,i,p in events)) < 1e-7
    assert abs(last['crop_ET_mm']-hours*et/24) < 1e-8
    assert -1e-8 <= last['actual_ET_mm'] <= last['crop_ET_mm']+1e-8
    assert max(abs(r['balance_error_mm']) for r in rows) < 0.001
    assert abs(last['mean_theta']*root*1000-last['root_storage_mm']) < 1e-7
    if root == m.DEPTH:
        assert abs(last['net_root_drainage_mm']-last['bottom_drainage_mm']) < 0.001
    if last['rain_mm']:
        assert last['apparent_efficiency_pct'] is None
    print('PASS', hours, root, cells, events, flush=True)


if __name__ == '__main__':
    check(24, [(0,6,5,1)], 1, -1, 4)
    for cells in [25,50,100,200]:
        check(48, [(0,6,5,0)], .305, -1, 0, cells)
    for rate in [2,5,10]:
        check(72, [(0,40/rate,rate,0)], .6, -1, 0)
    for count in [7,4,1]:
        check(168, [(a,a+7/count,6,0) for a in range(0,168,24 if count==7 else 48)][:count], .6, -1.5, 6.3)
    for soil in [(.078,.43,3.6,1.56,.0104),(.095,.41,1.9,1.31,.0026),(.065,.41,7.5,1.89,.0442)]:
        m.THETA_R,m.THETA_S,m.ALPHA,m.N,m.KS = soil
        m.fc,m.wp = m.hydraulic(-np.array([33,1500])/9.80665)[0]
        check(72, [(0,15,2,0)], .6, -1, 0)
    for count in [1,2,4]:
        check(72, [(a,a+8/count,5,0) for a in range(0,24,24//count)], .4,-2,0)
    for duration in [14, 7.7/.54, 15]:
        check(168, [(a,a+duration,.54,0) for a in range(0,168,24)], .6,-1.5,7.7)
