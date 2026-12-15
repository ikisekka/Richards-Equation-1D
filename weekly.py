"""Run one HYD 110 assignment without modifying inputs or older results."""
import csv
from datetime import datetime
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def run(number, case=None):
    week = f'HW{number:02d}'
    folder = ROOT / 'homework' / week
    files = sorted(p for p in folder.glob('*.xlsx') if not p.name.startswith('~$'))
    if case:
        files = [p for p in files if p.stem == case]
    if not files:
        raise SystemExit(f'No matching workbooks in {folder}. Check --homework {number}.')
    parent = ROOT / 'Results' / week
    parent.mkdir(exist_ok=True, parents=True)
    out = Path(tempfile.mkdtemp(dir=parent, prefix=datetime.now().strftime('%Y%m%d-%H%M%S-')))
    print('Results folder', out, flush=True)
    runs = {}
    for index, path in enumerate(files, 1):
        print(f'[{index}/{len(files)}] {path.stem}', flush=True)
        dest = out / path.stem
        dest.mkdir()
        copy = shutil.copy2(path, dest)
        with (dest / 'balance.txt').open('w') as log:
            proc = subprocess.run([sys.executable, str(ROOT/'run_model.py'), str(copy),
                                   '--output', str(dest)], stdout=log)
        if proc.returncode:
            raise SystemExit(f'Check {path.name}. Previous results remain in {out}.')
        with (dest/'management.csv').open() as f:
            runs[path.stem] = list(csv.DictReader(f))
    with (out/'summary.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['treatment', *next(iter(runs.values()))[0]])
        writer.writeheader()
        for name, rows in runs.items():
            writer.writerow(dict(treatment=name, **rows[-1]))
    if len(runs)>1:
        plot(out,runs)
    print('Completed', week, out)


def plot(out, runs):
    """Compare all saved treatments on matched axes, including event boundaries."""
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(3,1,figsize=(10,9),sharex=True,layout='constrained')
    for j,(name, rows) in enumerate(runs.items()):
        for ax,field,label in zip(axes, ['mean_theta','wetting_front_m','actual_ET_mm'],
                                   ['Root moisture (m³/m³)','Front depth (m)','Cumulative ET (mm)']):
            ax.plot([float(r['time_h']) for r in rows], [float(r[field]) for r in rows],
                    label=name, ls=['-','--',':'][j%3])
            ax.set_ylabel(label)
            ax.grid(alpha=.2)
    axes[1].invert_yaxis()
    axes[0].legend(ncol=3,fontsize=8,loc='lower center',bbox_to_anchor=(.5,1))
    axes[-1].set_xlabel('Elapsed hours')
    fig.savefig(out/'comparison.png',dpi=180)
    plt.close(fig)
