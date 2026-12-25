from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
"""Run from the project root to recalculate the review totals and rebuild the case table."""
import pandas as pd

# Owner's retrospective notes. These labels do not replace the survey answers.
notes = {
    'TS001': 'Overlooked polyester content',
    'TS002': 'Overlooked polyester content',
    'JN003': 'Bought too small',
    'SN001': 'Shoes felt tight',
    'TS005': 'Added to reach a checkout threshold',
    'TS006': 'Added to reach a checkout threshold',
}
inventory = pd.read_csv(ROOT / 'data/joined_inventory.csv')
prices = pd.read_csv(ROOT / 'data/inflation_prices.csv')
d = inventory.merge(prices[['code','central_nov26_try','method']], on='code',
                    how='left', validate='one_to_one')
assert d.method.notna().all() and len(d)==94
d = d[d.retail].set_index('code')
assert len(d)==89 and d.price_try.sum()==111177
assert d.would_buy_again.isin(['Yes','No','Unsure']).all()
assert d.used.equals(d.wear_days.gt(0))
cases = d.loc[list(notes)].copy()
cases['owner_note'] = cases.index.map(notes)
cols = ['brand','color','item','owner_note','purchase_motivation','wear_days',
        'eligible_days','would_buy_again','price_try','central_nov26_try','method']
cases[cols].to_csv(ROOT / 'data/purchase_cases.csv',float_format='%.2f')
no = d[d.would_buy_again=='No']
subset = cases[cases.would_buy_again=='No']
assert subset.central_nov26_try.notna().all()
print('Purchases I would skip:', len(no), no.price_try.sum())
print('Of these, selected examples:',len(subset),subset.price_try.sum(),
      round(subset.central_nov26_try.sum(),2))
print('Share of all No prices:',subset.price_try.sum()/no.price_try.sum())
print('Share of all prices:',no.price_try.sum()/d.price_try.sum())
print('Largest case share:',subset.price_try.max()/subset.price_try.sum())
for label,group in [('Unused',d[~d.used]),('Used',d[d.used]),('All',d)]:
    values=[label]
    for response in ['Yes','Unsure','No']:
        g = group[group.would_buy_again==response]
        values.append(f'{len(g)} / {g.price_try.sum():,} TRY')
    print('| '+' | '.join(values)+' |')
