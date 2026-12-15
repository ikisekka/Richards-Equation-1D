"""Plot cumulative ET for all 27 scenarios from compare_month.py."""
import csv
from pathlib import Path
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parent / 'examples/month'
with (out/'daily.csv').open() as f:
    data = list(csv.DictReader(f))

fig, axes = plt.subplots(3,3,figsize=(11,8), sharex=True, sharey=True)
fig.subplots_adjust(top=.81, bottom=.10, left=.085, right=.97, hspace=.2, wspace=.12)
fig.suptitle('30-day irrigation experiment   |   Cumulative evapotranspiration',
             x=.085, y=.98, ha='left', weight='bold', size=16, color='#143454')
for i,method in enumerate(['Uniform','FAO-56','Feddes']):
    for j,interval in enumerate([1,2,7]):
        ax=axes[i,j]
        ax.plot([0,30],[0,189],'--',lw=1.5,color='#53667b', label='Potential ET')
        for daily,label,color in [(6.3,'100%  ·  189 mm','#02756b'),(6,'Original  ·  180 mm','#4861bf'),
                                  (3.15,'50%  ·  94.5 mm','#be5112')]:
            rows=[r for r in data if r['uptake_model']==method and
                  int(r['interval_days'])==interval and float(r['daily_budget_mm'])==daily]
            assert len(rows)==31
            ax.plot([float(r['day']) for r in rows],[float(r['actual_ET_mm']) for r in rows],
                    color=color,label=label,lw=2,ls=':' if daily==6 else '-')
        if i==0:
            ax.set_title(['Daily','Every two days','Weekly'][j],weight='bold')
        if j==0:
            ax.set_ylabel(method+'\nET (mm)',weight='bold')
        if i==2:
            ax.set_xlabel('Elapsed days')
        ax.set(xlim=(0,30),ylim=(0,200),xticks=range(0,31,5))
        ax.spines[['top','right']].set_visible(False)
        ax.grid(alpha=.18)
fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper left',
           bbox_to_anchor=(.075,.935),ncol=4,frameon=False)
fig.savefig(out/'comparison.png',dpi=180)
