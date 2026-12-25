from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from math import ceil
from io import StringIO

d = pd.read_csv(ROOT / "data/joined_inventory.csv", keep_default_na=False)
assert len(d) == d.code.nunique() == 94
assert d.purchase_channel.isin(['Online','In-store','Gift']).all()
assert d.retail.equals(d.purchase_channel.isin(['Online','In-store']))
assert d.used.equals(d.wear_days.gt(0))
assert d.wear_days.between(0,d.eligible_days).all()
assert d.eligible_days.eq((pd.Timestamp('2026-12-22')-pd.to_datetime(d.available_start)).dt.days+1).all()
assert d.price_try.gt(0).all() and d.wear_days.sum()==496
r = d[d.retail].copy()
print(d.groupby('purchase_channel').agg(items=('code','size'), listed_TRY=('price_try','sum'),item_days=('wear_days','sum')).to_string())
print('Unknown materials:', d.main_material.eq('Unknown').sum())
print('Missing purchase months:', d.purchase_period.str.len().eq(4).sum())
print('All items used at least once:', d.used.sum(), '/', len(d))
print('Purchased items:',len(r),'| Price total:',r.price_try.sum(),'TRY | Item-days:',r.wear_days.sum())
# %%
p=r.price_try
q1,median,q3=p.quantile([.25,.5,.75])
fence=q3+1.5*(q3-q1)
top=r.nlargest(10,'price_try')
print(p.describe().round(2).to_string())
print('Upper IQR fence:',fence,'TRY | Items above it:',sum(p>fence))
print(top[['code','brand','item','price_try','wear_days']].to_string(index=False))
print(f'Top ten share: {top.price_try.sum()/p.sum():.2%}')
ink,teal,rose='#23304a','#08776e','#bd4566'
plt.rcParams.update({'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'font.size':10})
def finish(fig,name):
    fig.savefig(ROOT / 'reports' / (name+'.png'),dpi=150,bbox_inches='tight',facecolor='white')
    plt.show()
fig,ax=plt.subplots(figsize=(9,3.6))
ax.hist(p,bins=np.arange(0,10500,500),color=teal,edgecolor='white')
for v,c,label in [(median,ink,'Median'),(p.mean(),rose,'Mean')]:
    ax.axvline(v,color=c,ls='--',lw=2,label=f'{label}  {v:,.0f} TRY')
ax.set(xlabel='Reported price at purchase (TRY)',ylabel='Items',xlim=(0,10000))
ax.legend(frameon=False)
ax.set_title('A few high prices pull the average above the median',loc='left',weight='bold',pad=14)
finish(fig,'prices')
# %%
def concentration(g):
    ordered=g.wear_days.sort_values(ascending=False)
    n=ceil(len(g)*.2)
    cumulative=ordered.cumsum()/ordered.sum()
    return [len(g),n,ordered.sum(),round(100*cumulative.iloc[n-1],2),int((cumulative<.80).sum()+1)]
scopes={'All items':d,'No accessories':d[d.group.ne('Accessories')],'No summer items':d[~d.summer],
        'Excluding summer items and accessories':d[~d.summer & d.group.ne('Accessories')],'Owned all 40 days':d[d.eligible_days.eq(40)]}
table=pd.DataFrame({k:concentration(g) for k,g in scopes.items()},index=['items','top_n','item_days','top_share_pct','items_for_80pct']).T
print(table.to_string())
fig,ax=plt.subplots(figsize=(9,4))
for label,c in [('All items',teal),('Excluding summer items and accessories',rose)]:
    g=scopes[label]
    y=g.wear_days.sort_values(ascending=False).cumsum()/g.wear_days.sum()
    ax.plot(np.arange(len(g)+1)*100/len(g),np.r_[0,y]*100,label=label,color=c,lw=2.8)
ax.axhline(80,ls=':',color=ink);ax.axvline(20,ls=':',color=ink)
ax.scatter([20],[80],color=ink,zorder=4)
ax.text(21,83,'80/20 reference',fontsize=9)
ax.set(xlabel='Share of items, most used first (%)',ylabel='Cumulative share of item-days (%)',xlim=(0,100),ylim=(0,105))
ax.set_title('How much of my wardrobe accounts for 80% of use?',loc='left',weight='bold',pad=14)
ax.legend(loc='lower right',frameon=False)
finish(fig,'concentration')
# %%
def shares(g):
    out=g.groupby('group').agg(items=('code','size'),cost=('price_try','sum'),days=('wear_days','sum'))
    out['spend_pct']=100*out.cost/out.cost.sum()
    out['use_pct']=100*out.days/out.days.sum()
    out['gap_pp']=out.spend_pct-out.use_pct
    assert np.isclose(out.gap_pp.sum(),0)
    return out.sort_values('gap_pp',ascending=False)
reduced=r[~r.summer & r.group.ne('Accessories')]
views={'Retail':r,'Without summer items':r[~r.summer],'Without summer items or accessories':reduced}
for label,g in views.items():
    print(label, len(g), 'items,',g.wear_days.sum(),'item-days')
    print(shares(g).round(2).to_string())
fig,axes=plt.subplots(1,2,figsize=(10,4.4),layout='constrained')
for ax,g,title in zip(axes,[r,reduced],['All purchases','Excluding summer items and accessories']):
    a=shares(g)
    y=np.arange(len(a))
    ax.hlines(y,a.use_pct,a.spend_pct,color='#c7cfd7',lw=3)
    ax.scatter(a.spend_pct,y,color=rose,marker='D',s=55,label='Spending',zorder=3)
    ax.scatter(a.use_pct,y,color=teal,s=52,label='Use',zorder=3)
    ax.set_yticks(y,a.index)
    ax.invert_yaxis()
    ax.set_xticks([0,10,20,30,40],['0%','10%','20%','30%','40%'])
    ax.set_xlim(-2,42)
    ax.grid(axis='x',alpha=.2)
    ax.tick_params(length=0)
    ax.margins(y=.15)
    ax.set_title(title,loc='left',weight='bold',fontsize=11,pad=13)
    ax.legend(ncol=2,loc='upper center',bbox_to_anchor=(.45,-.08),frameon=False)
finish(fig,'shares')
