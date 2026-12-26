"""Reproduce the Digital Wardrobe coverage, sensitivity and matrix results."""
from pathlib import Path
from math import ceil
import pandas as pd

root = Path(__file__).resolve().parents[1]
d = pd.read_csv(root/'data/joined_inventory.csv')
assert d.code.nunique() == len(d) == 94 and d.wear_days.sum() == 496
assert d.wear_days.between(0,d.eligible_days).all()
d['cost'] = d.price_try.where(d.retail,0)
d['use_rate'] = d.wear_days/d.eligible_days
d['window_cpw'] = d.price_try.where(d.retail)/d.wear_days.where(d.wear_days>0)
scopes = {'All': d, 'No accessories': d[d.group!='Accessories'],
          'No accessories or summer': d[(d.group!='Accessories') & ~d.summer]}

def ranking(frame):
    # For any fixed item count, the largest counts maximize the sum.
    # A lower acquisition cost breaks ties, followed by the item code.
    a=frame.sort_values(['wear_days','cost','code'],ascending=[False,True,True]).copy()
    a['days']=a.wear_days.cumsum()
    a['total_try']=a.cost.cumsum()
    return a

for name,frame in scopes.items():
    a=ranking(frame)
    total=a.wear_days.sum()
    print(name,len(a),'items',total,'item-days',a.used.sum(),'used')
    print('Nominal purchases',a.cost.sum(),'median price',a.loc[a.retail,'price_try'].median(),
          'window CPW median',a.window_cpw.median(),'n',a.window_cpw.count())
    print('Top fifth share',a.iloc[ceil(len(a)/5)-1].days/total)
    for target in [80,90,95]:
        k=int(a.days.searchsorted(target*total/100))+1
        row=a.iloc[k-1]
        assert row.days*100>=target*total and (row.days-row.wear_days)*100<target*total
        print(target,k,row.days,round(row.days/total*100,2),row.total_try,'TRY')
    print('30 items',a.iloc[29].days,a.iloc[29].total_try)
    for g,group in a.groupby('group'):
        print(g,group.loc[group.wear_days.eq(group.wear_days.max()),'code'].tolist() if group.wear_days.max() else 'No use')

for group,a in d[d.retail].groupby('group'):
    if len(a)<5 or a.use_rate.nunique()<2 or a.price_try.nunique()<2:
        print(group,'excluded',len(a))
        continue
    price,rate=a.price_try.median(),a.use_rate.median()
    print(group,len(a),'medians',price,rate)
    print(pd.crosstab(a.price_try>price,a.use_rate>rate))
    print(a.loc[(a.price_try<=price)&(a.use_rate>rate),'code'].tolist())

# Lorenz curve and Gini of recorded item-days, including zeros.
import numpy as np

def lorenz(values):
    v = np.sort(np.asarray(values, dtype=float))
    assert v.min() >= 0 and v.sum() > 0
    y = np.r_[0, v.cumsum()/v.sum()]
    return y, 1 - (y[1:] + y[:-1]).mean()

for name, frame in scopes.items():
    y, gini = lorenz(frame.wear_days)
    print(name, 'Gini', round(gini, 4))
    if name == 'All':
        print('Lorenz %', (100*y).round(3).tolist())

# Exploratory contrast. Keep groups with at least two purchases per cohort.
# Hold group weights and group/cohort sizes fixed in both resampling steps.
def age_contrast(frame):
    rng = np.random.default_rng(210)
    n = 20000
    observed, null, boot, size = 0., np.zeros(n), np.zeros(n), 0
    for group, part in frame.groupby('group'):
        old = part.year < 2026
        a, b = (part.loc[m,'use_rate'].to_numpy()*100 for m in (old, ~old))
        if min(len(a),len(b)) < 2:
            continue
        k = len(part)
        size += k
        observed += k * (a.mean()-b.mean())
        pool = np.broadcast_to(np.r_[a,b], (n,k))
        shuffled = rng.permuted(pool, axis=1)
        null += k*(shuffled[:,:len(a)].mean(1)-shuffled[:,len(a):].mean(1))
        boot += k*(rng.choice(a,(n,len(a))).mean(1)-rng.choice(b,(n,len(b))).mean(1))
        print(group, len(a), len(b), round(a.mean(),2), round(b.mean(),2))
    p = (1+(abs(null)>=abs(observed)-1e-9).sum())/(1+n)
    print(size, 'old minus new (pp)', observed/size, '95% percentile interval',
          np.percentile(boot/size,[2.5,97.5]), 'two-sided p',p)

purchases = d[d.retail & ~d.summer].copy()
purchases['year'] = purchases.purchase_period.str[:4].astype(int)
print(purchases.groupby('year').use_rate.agg(['size','mean']))
age_contrast(purchases)
age_contrast(purchases[purchases.eligible_days==40])
age_contrast(purchases[purchases.group!="Footwear"])

# Retrospective examples from my own notes. Retain recorded wear counts.
cases = {'Material':['TS001','TS002'], 'Size':['JN003'], 'Comfort':['SN001'],
         'Basket threshold':['TS005','TS006'], 'Outgrown suit':['SU003','SU004']}
prices = pd.read_csv(root/'data/inflation_prices.csv').set_index('code')
def cost_summary(codes):
    rows = prices.loc[codes]
    known = rows.dropna(subset=['central_nov26_try'])
    print(len(rows),rows.price_try.sum(),rows.wear_days.sum(),len(known),
          known.price_try.sum(), round(known.central_nov26_try.sum(),2))
for case,codes in cases.items():
    print(case,end=': ')
    cost_summary(codes)
cost_summary(sum(cases.values(),[]))
