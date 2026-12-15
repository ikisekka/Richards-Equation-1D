"""Plot cumulative ET for all 27 scenarios from compare_month.py."""
import csv
from pathlib import Path
import matplotlib.pyplot as plt

def trends(out, data, moisture=False):
    fig, axes = plt.subplots(3,3,figsize=(11,8), sharex=True, sharey=True)
    fig.subplots_adjust(top=.81, bottom=.10, left=.085, right=.97, hspace=.2, wspace=.12)
    fig.suptitle('Mean root-zone moisture' if moisture else 'Cumulative evapotranspiration',
                 x=.085, y=.98, ha='left', weight='bold', size=16, color='#143454')
    for i,method in enumerate(['Uniform','FAO-56','Feddes']):
        for j,interval in enumerate([1,2,7]):
            ax=axes[i,j]
            if not moisture: ax.plot([0,30],[0,189],'--',lw=1.5,color='#53667b', label='Potential ET')
            for daily,label,color in [(6.3,'100%  ·  189 mm','#02756b'),(6,'Original  ·  180 mm','#4861bf'),
                                      (3.15,'50%  ·  94.5 mm','#be5112')]:
                rows=[r for r in data if r['uptake_model']==method and
                      int(r['interval_days'])==interval and float(r['daily_budget_mm'])==daily]
                assert len(rows)>=31
                ax.plot([float(r['day']) for r in rows],[float(r['mean_theta' if moisture else 'actual_ET_mm']) for r in rows],
                        color=color,label=label,lw=1.25 if moisture else 2,ls=':' if daily==6 else '-')
            if i==0:
                ax.set_title(['Daily','Every two days','Weekly'][j],weight='bold')
            if j==0:
                ax.set_ylabel(method+('\nθ (m³/m³)' if moisture else '\nET (mm)'),weight='bold')
            if i==2:
                ax.set_xlabel('Elapsed days')
            ax.set(xlim=(0,30),ylim=(max(0,min(float(r['mean_theta']) for r in data)-.01), max(.3,max(float(r["mean_theta"]) for r in data)*1.05)) if moisture else (0,200),xticks=range(0,31,5))
            ax.spines[['top','right']].set_visible(False)
            ax.grid(alpha=.18)
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper left',
               bbox_to_anchor=(.075,.935),ncol=4,frameon=False)
    fig.savefig(out/('root_zone.png' if moisture else 'comparison.png'),dpi=180)
    plt.close(fig)


def compare(out, results):
    """Use the same theta scale across every model, budget and frequency."""
    import numpy as np
    data = [r for case in results for r in case[0]]
    trends(out, data)
    # Match the solver's partial-cell weighting at the 0.6 m boundary.
    hourly = []
    for _, r, times, history, z in results:
        dz = 2*z[0]
        weights = np.clip(.6-z+dz/2, 0, dz)/.6
        for t, mean in zip(times, history @ weights):
            hourly.append(dict(uptake_model=r['uptake_model'], interval_days=r['interval_days'],
                               daily_budget_mm=r['daily_budget_mm'], day=t/24, mean_theta=mean))
    from reporting import write_csv
    write_csv(out/'root_zone.csv', hourly)
    trends(out, hourly, True)
    low = min(case[3].min() for case in results)
    high = max(case[3].max() for case in results)
    levels = np.linspace(low, high, 33)
    for interval, label in [(1,'Daily'), (2,'Every two days'), (7,'Weekly')]:
        fig, axes = plt.subplots(3,3, figsize=(13,8), sharex=True, sharey=True,
                                 layout='constrained')
        for _, r, times, history, z in results:
            if r['interval_days'] != interval:
                continue
            i = ['Uniform','FAO-56','Feddes'].index(r['uptake_model'])
            j = [6.3,6,3.15].index(r['daily_budget_mm'])
            ax = axes[i,j]
            bottom = z[-1]+z[0]
            depth = np.r_[0,z,bottom]*100
            field = np.pad(history.T, ((1,1),(0,0)), mode='edge')
            fill = ax.contourf(times/24, depth, field, levels=levels, cmap='YlGnBu')
            ax.axhline(60, color='#a42d36', ls='--', lw=1.3)
            ax.set(ylim=(bottom*100,0), xticks=range(0,31,5))
            if i == 0:
                ax.set_title(['Full • 189 mm','Original • 180 mm','Deficit • 94.5 mm'][j])
            if j == 0:
                ax.set_ylabel(r['uptake_model']+'\nDepth (cm)')
            if i == 2:
                ax.set_xlabel('Elapsed days')
        fig.suptitle(label+' irrigation   |   Dashed line marks the root depth (60 cm)')
        fig.colorbar(fill, ax=axes, label='Volumetric water content (m³/m³)', format='%.2f')
        fig.savefig(out/f'moisture_{interval}d.png',dpi=160)
        plt.close(fig)


if __name__ == '__main__':
    out = Path(__file__).resolve().parent/'examples/month'
    with (out/'daily.csv').open() as f:
        data = list(csv.DictReader(f))
    trends(out, data)
    with (out/'root_zone.csv').open() as f:
        trends(out, list(csv.DictReader(f)), True)
