from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
# %%
import pandas as pd
import numpy as np
from scipy.stats import kendalltau
from io import StringIO
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

data = pd.read_csv(ROOT / "data/joined_inventory.csv")
d = data.loc[data.purchase_channel.ne('Gift')].copy()
assert len(d) == d.code.nunique() == 89
assert d.price_try.gt(0).all() and d.eligible_days.between(1,40).all()
assert d.wear_days.between(0,d.eligible_days).all()
d['rate'] = d.wear_days / d.eligible_days
assert np.allclose(d.rate,d.wear_rate,atol=1e-6)
print('Purchases:',len(d),'| Zero uses:',sum(d.rate == 0))
# %%
def association(frame):
    result = kendalltau(frame.price_try,frame.rate,alternative='two-sided')
    return [len(frame),result.statistic,result.pvalue]

scopes = {'All purchases':d,
          'Owned all 40 days':d[d.eligible_days == 40],
          'No summer pieces or accessories':d[~d.summer & d.group.ne('Accessories')]}
summary = pd.DataFrame.from_dict({k:association(v) for k,v in scopes.items()},
                                 orient='index',columns=['Items','Tau-b','Two-sided p'])
print(summary.round(4).to_string())
# %%
# Within each type, shuffle wear rates as a block of item labels.
rng = np.random.default_rng(210)
B = 19999
null = np.zeros(B,dtype=int)
rows = []
for (category,kind),g in d.groupby(['group','item']):
    if len(g)<2:
        continue
    x,y = g.price_try.to_numpy(),g.rate.to_numpy()
    i,j = np.triu_indices(len(g),1)
    direction = np.sign(x[i]-x[j])
    score = direction * np.sign(y[i]-y[j])
    perm = rng.permuted(np.tile(y,(B,1)),axis=1)
    null += (direction * np.sign(perm[:,i]-perm[:,j])).sum(axis=1).astype(int)
    rows.append([kind,len(g),sum(score>0),sum(score<0),sum(score==0)])
pairs = pd.DataFrame(rows,columns=['Type','Items','Higher','Lower','Tied'])
print(pairs.to_string(index=False))
totals = pairs.iloc[:,1:].sum()
print(totals.to_string())
observed = totals.Higher - totals.Lower
p = (1 + (np.abs(null)>=abs(observed)).sum())/(B+1)
print('Net score',observed,'| Two-sided permutation p',round(p,4))
pairs.to_csv(ROOT / 'data/within_type.csv',index=False)
# %%
fig,(ax,bx) = plt.subplots(1,2,figsize=(11,4.6),layout='constrained',width_ratios=[1.25,1])
navy,teal,red = '#20334e','#007969','#bf4264'
pts = d.groupby(['price_try','rate']).size().reset_index(name='n')
ax.scatter(pts.price_try,pts.rate,s=pts.n*40,alpha=.7,color=teal,edgecolor='white')
ax.set_xscale('log')
ax.set_xticks([100,250,500,1000,2500,5000,10000],['100','250','500','1k','2.5k','5k','10k'])
ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.set(xlabel='Reported price in TRY (log scale)',ylabel='Share of eligible days worn',ylim=(-.05,1.07))
ax.set_title('All 89 purchases',loc='left',color=navy,weight='bold')
ax.text(0,-.23,'Larger dots indicate overlapping items.',transform=ax.transAxes,fontsize=9)
bars = bx.barh(['More often','Less often','Tie'],totals.iloc[1:],color=[teal,red,'#9daab9'],height=.54)
bx.bar_label(bars,padding=5)
bx.invert_yaxis()
bx.set_xlim(0,max(totals.iloc[1:])*1.2)
bx.set_xlabel('Pairs of the same item type')
bx.set_title('How often did I use the pricier item?',loc='left',weight='bold',color=navy)
bx.text(0,-.23,'A tie means equal prices or equal wear rates.',transform=bx.transAxes,fontsize=9)
for a in (ax,bx):
    a.spines[:].set_visible(False)
    a.grid(axis='y' if a is ax else 'x',alpha=.2)
    a.set_axisbelow(True)
    a.tick_params(length=0,pad=6)
fig.savefig(ROOT / 'reports/price_use.png',dpi=160,bbox_inches='tight')
plt.show()
