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
