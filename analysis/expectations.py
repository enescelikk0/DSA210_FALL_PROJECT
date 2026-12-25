from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
# %%
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, fisher_exact

def load(file):
    return pd.read_csv(file,keep_default_na=False)
form=Path(ROOT / 'analysis/purchase_diary.html').read_text()
original=pd.DataFrame(json.loads(form.split('const items=')[1].split(', get=id')[0]))
d=load(ROOT / 'data/inventory.csv')
pd.testing.assert_frame_equal(d.astype(str),original.astype(str))
for file in [ROOT / 'data/usage.csv',ROOT / 'data/repurchase_answers.csv',ROOT / 'data/purchase_answers.csv']:
    t=load(file)
    assert len(t)==94 and t.code.is_unique and set(t.code)==set(d.code)
    d=d.merge(t,on='code',validate='one_to_one')
choices={'purchase_channel':'Online In-store Gift Other Unknown','purchase_motivation':'Need Replacement Impulse Discount Collection Style Gift Other Unknown','main_material':'Cotton Polyester Linen Lyocell Wool Viscose Nylon Leather Acrylic Blend Other N/A Unknown','expected_frequent_use':'Yes No Unsure N/A'}
for field,options in choices.items():
    assert d[field].isin(options.split()).all()
assert d.summer.dtype==bool and d.wear_days.sum()==496
d['eligible_days']=(pd.Timestamp('2026-12-22')-pd.to_datetime(d.available_start)).dt.days+1
assert d.wear_days.between(0,d.eligible_days).all()
d['wear_rate']=d.wear_days/d.eligible_days
d['used']=d.wear_days.gt(0)
d['repeat_yes']=d.would_buy_again.eq('Yes')
d['gift']=d.purchase_channel.eq('Gift')
d['retail']=d.purchase_channel.isin(['Online','In-store'])
d['retail_price_try']=d.price_try.where(d.retail)
d['non_gift_price_try']=d.price_try.where(~d.gift)
print('Matched items:',len(d))
print('Material unknown:',d.main_material.eq('Unknown').sum())
print(d.groupby('gift').price_try.agg(['size','sum']))
print(d.groupby('purchase_channel').price_try.agg(['size','sum']))
d.to_csv(ROOT / 'data/joined_inventory.csv',index=False,float_format='%.6f')
# %%
scopes={'All items':d,'Retail only':d[d.retail],'Non-summer retail':d[d.retail & ~d.summer],'Non-summer':d[~d.summer],'Non-gifts':d[~d.gift],
        'Non-summer, non-gifts':d[~d.gift & ~d.summer],
        'Full window, non-summer, non-gifts':d[~d.gift & ~d.summer & d.eligible_days.eq(40)]}
results=[]
for scope,s in scopes.items():
    for ans,g in s.groupby('expected_frequent_use'):
        results.append([scope,ans,len(g),g.used.sum(),100*g.used.mean(),100*g.wear_rate.median(),g.repeat_yes.sum(),100*g.repeat_yes.mean()])
result=pd.DataFrame(results,columns=['scope','expected','items','used','used_pct','median_wear_rate_pct','repeat_yes','repeat_yes_pct'])
print(result.round(2).to_string(index=False))
result.to_csv(ROOT / 'data/comparisons.csv',index=False,float_format='%.2f')
print(pd.crosstab(d.expected_frequent_use,d.would_buy_again))
print(pd.crosstab(d.purchase_channel,d.would_buy_again))
print(pd.crosstab(d.purchase_motivation,d.would_buy_again))
print(pd.crosstab(d.main_material,d.would_buy_again))
# %%
# At least one use is a separate outcome from frequent use.
def compare(sample):
    table=pd.crosstab(sample.expected_frequent_use,sample.used).reindex(index=['Yes','No'],columns=[True,False])
    chi,p,_,expected=chi2_contingency(table,correction=False)
    print(table)
    print('Smallest expected count',round(expected.min(),2))
    if expected.min()>=5:
        print('Pearson chi-square (1 df) %.3f, reference p %.4f'%(chi,p))
    else:
        print('Two-sided Fisher reference p %.4f'%fisher_exact(table)[1])
for key in ['All items','Non-summer, non-gifts']:
    print(key)
    compare(scopes[key])
# %%
pair=d[d.code.isin(['SN001','RS002'])]
print(pair[['code','brand','price_try','purchase_period','purchase_motivation','expected_frequent_use','wear_days','would_buy_again']].to_string(index=False))
print('Expected often, unused:')
print(d[d.expected_frequent_use.eq('Yes') & ~d.used].would_buy_again.value_counts())
