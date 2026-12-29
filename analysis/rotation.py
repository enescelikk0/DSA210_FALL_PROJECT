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
          'No accessories or summer': d[(d.group!='Accessories') & ~d.summer],
          'Without everyday four': d[d.wear_days < 40]}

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

# Spending and use. Include both the price and the days of purchases only.
paid = d.loc[d.retail].merge(prices[['central_nov26_try','low_nov26_try','high_nov26_try']],
                             left_on='code', right_index=True, validate='one_to_one')
assert len(paid) == 89 and paid.wear_days.sum() == 490
def category_cost(a):
    used = a[a.wear_days > 0]
    days = used.wear_days.sum()
    return dict(n=len(a), used=len(used), days=days, paid=a.price_try.sum(),
                idle=a.price_try.sum()-used.price_try.sum(),
                median=used.window_cpw.median(),
                pooled_used=used.price_try.sum()/days if days else np.nan,
                pooled_all=a.price_try.sum()/days if days else np.nan)

categories = pd.DataFrame({g: category_cost(a) for g,a in paid.groupby('group')}).T
print(categories.sort_values('pooled_all').to_string())
special = ['Collection','Sentimental value','Football on hold','Left at home','No formal occasion']
samples = {'All purchases':paid, 'Non-summer':paid[~paid.summer],
           'Everyday scope':paid[~paid.summer & ~paid.non_usage_reason.isin(special)]}
for name, a in samples.items():
    idle = a[a.wear_days == 0]
    assert idle.central_nov26_try.notna().all()
    print(name, len(a), len(idle), a.price_try.sum(), idle.price_try.sum(),
          idle.price_try.sum()/a.price_try.sum(),idle.purchase_period.str.len().eq(4).sum(),
          idle[['low_nov26_try','central_nov26_try','high_nov26_try']].sum().round(2).tolist())

# Split ties at the boundary proportionally to avoid choosing by item code.
def fifth(column, high):
    k = ceil(len(paid)/5)
    x = paid[column]
    boundary = x.sort_values(ascending=not high).iloc[k-1]
    inside = x.gt(boundary) if high else x.lt(boundary)
    tied = x.eq(boundary)
    w = inside.astype(float) + tied*(k-inside.sum())/tied.sum()
    assert np.isclose(w.sum(),k)
    totals = paid[['price_try','wear_days']]
    return (totals.mul(w, axis=0).sum()/totals.sum()*100).round(2).tolist(), boundary, tied.sum(), k-inside.sum()

for col,high in [('price_try',True),('price_try',False),('wear_days',True)]:
    print(col, high, fifth(col,high))

# Descriptive rank associations. Original prices, no gifts, zero uses retained.
from scipy.stats import kendalltau
assert set(d.loc[d.wear_days.eq(40),'code']) == {'SL001','BR001','BP002','WL001'}
pairs29 = [('price_try','comfort'), ('price_try','style'), ('price_try','fit'),
           ('comfort','use_rate'), ('style','use_rate'), ('fit','use_rate'),
           ('price_try','use_rate')]

def ranks29(a):
    return [float(kendalltau(a[x],a[y]).statistic)
            if min(a[x].nunique(),a[y].nunique()) > 1 else None for x,y in pairs29]

groups29 = {'All purchases': paid, 'Without everyday four':paid[paid.wear_days<40],
            **dict(list(paid.groupby('group')))}
print('Kendall tau-b',pairs29)
for name,a in groups29.items():
    print(name,len(a),[round(x,4) if x is not None else '-' for x in ranks29(a)])

# Hypothetical error rates, not estimated from my records. Independent item shocks.
# Eligible-day caps are fixed. No change to the source counts.
def stress29(p_change, p_missed, seed=21029, runs=10000):
    rng=np.random.default_rng(seed)
    base=d.wear_days.to_numpy()
    cap=d.eligible_days.to_numpy()
    u=rng.random((runs,len(base)))
    shock=np.where(base==0, u<p_missed,
                   np.where(u<p_change/2,-1,(u<p_change).astype(int)))
    sim=np.clip(base+shock,0,cap)
    assert np.all((sim>=0)&(sim<=cap)&(abs(sim-base)<=1))
    ordered=np.sort(sim,axis=1)[:,::-1]
    totals=ordered.sum(axis=1)
    stats={'utilization':100*(sim>0).mean(axis=1),
           'top27':100*ordered[:,:27].sum(axis=1)/totals,
           'pieces80':1+(5*ordered.cumsum(axis=1)<4*totals[:,None]).sum(axis=1)}
    return {key:np.quantile(z,[.025,.50,.975],method='nearest').round(2).tolist()
            for key,z in stats.items()}

scenarios29 = [(0,0),(.10,0),(0,.10),(.10,.05),(.25,.10)]
results29=[stress29(*s) for s in scenarios29]
for params,result in zip(scenarios29,results29):
    print(params,result)

# Compact README overview, generated from the same data as the tables.
def overview29():
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    ink,light,accent='#173f36','#e4eee5','#d6ef99'
    fig=plt.figure(figsize=(12,4.35),facecolor=ink)
    ax=fig.add_axes([0,0,1,1])
    ax.set(xlim=(0,1200),ylim=(435,0))
    ax.axis('off')
    def label(x,y,t,fs,c='white',bold=False):
        ax.text(x,y,t,fontsize=fs,color=c,weight='bold' if bold else 'normal',
                va='center',family='DejaVu Sans')
    def bar(x,y,w,h,c):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=3',color=c,lw=0))
    label(38,38,'MY WARDROBE    /    40 DAYS IN ISTANBUL',12,accent,True)
    label(837,38,'13 NOV  –  22 DEC 2026',12,light)
    bar(38,70,1124,1,'#648477')
    used=int(d.used.sum())
    label(38,124,f'{used} of {len(d)} pieces',25,'white',True)
    label(38,170,f'{used/len(d):.1%} used at least once',16,accent)
    for i in range(len(d)):
        bar(40+30*(i%16),211+27*(i//16),23,20,accent if i<used else '#51756a')
    label(39,395,f'One square per piece   /   {len(d)-used} unused',13,light)
    label(599,116,'The most expensive fifth',18,'white',True)
    label(599,156,f'{ceil(len(paid)/5)} of {len(paid)} purchases   /   gifts excluded',13,light)
    for i,(name,value) in enumerate(zip(['Share of spending','Share of use'],fifth('price_try',True)[0])):
        y=209+i*77
        label(599,y,name,14)
        label(1055,y,f'{value:.2f}%',15,accent,True)
        bar(599,y+19,558,14,'#51756a')
        bar(599,y+19,558*value/100,14,accent if not i else '#93dbce')
    label(599,366,f'{paid.price_try.sum():,.0f} TL paid   /   {paid.wear_days.sum()} item-days',14,'white',True)
    label(599,397,'Original prices and reviewed self-reports',12,light)
    fig.savefig(root/'reports/overview.png',dpi=160)
    plt.close(fig)

if __name__=='__main__':
    overview29()
