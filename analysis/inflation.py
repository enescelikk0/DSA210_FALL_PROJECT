from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
"""Run from repository root. See INFLATION.md for sources and assumptions."""
import pandas as pd
from scipy.stats import kendalltau

cpi = pd.read_csv(ROOT / 'data/cpi_monthly.csv', index_col='month').cpi_2025_100
assert cpi.index.tolist() == list(pd.period_range('2024-01','2026-11',freq='M').astype(str))
ref = cpi['2026-11']
assert round(100*(ref/cpi['2025-11']-1),2) == 30.08
assert round(100*(ref/cpi['2026-10']-1),2) == 1.11
data = pd.read_csv(ROOT / 'data/joined_inventory.csv', keep_default_na=False)
d = data[['code','item','purchase_period','price_try','gift','wear_days','eligible_days']].copy()
assert d.code.nunique() == len(d) == 94
for i,r in d.iterrows():
    date = r.purchase_period
    if r.gift or date == '2026-12':
        d.loc[i,'method'] = 'gift' if r.gift else 'pending CPI'
        continue
    if len(date)==4:
        indices = cpi[cpi.index.str.startswith(date+'-')]
        assert len(indices)==12
        d.loc[i,'method'] = 'annual mean estimate'
    else:
        indices = cpi.loc[[date]]
        d.loc[i,'method'] = 'monthly'
    d.loc[i,'index_used'] = indices.mean()
    for name,idx in [('low',indices.max()),('central',indices.mean()),('high',indices.min())]:
        d.loc[i,name+'_nov26_try'] = round(r.price_try*ref/idx,2)
d.to_csv(ROOT / 'data/inflation_prices.csv',index=False,float_format='%.4f')
print(d.groupby('method').price_try.agg(['size','sum']))
valid = d[d.central_nov26_try.notna()]
assert len(valid)==85 and valid.price_try.sum()+d.loc[d.method=='pending CPI','price_try'].sum()==111177
for frame in [valid[valid.method=='monthly'],valid]:
    print('Items:',len(frame))
    for price in ['price_try','central_nov26_try','low_nov26_try','high_nov26_try']:
        result = kendalltau(frame[price],frame.wear_days/frame.eligible_days)
        print(price,round(frame[price].sum(),2),result)
