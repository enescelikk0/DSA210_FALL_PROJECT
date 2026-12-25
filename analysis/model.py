from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
# %%
from pathlib import Path
import json
from itertools import product
import pandas as pd
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix

answers, inventory, usage = [pd.read_csv(ROOT / f'data/{name}.csv') for name in ('repurchase_answers','inventory','usage')]
for table in (answers, inventory, usage):
    assert len(table) == table.code.nunique() == 94
    assert set(table.code) == set(answers.code)
df = answers.merge(inventory,on='code',validate='1:1').merge(usage,on='code',validate='1:1')
features = ['comfort','fit','style']
X = df[features]
y = df.would_buy_again
labels = ['No','Unsure','Yes']
assert X.isin(range(1,6)).all().all() and y.isin(labels).all()
assert df.wear_days.sum()==496
print(pd.crosstab(df.wear_days.gt(0).map({True:'Used',False:'Unused'}), y, margins=True))
print(df.groupby('would_buy_again')[features].mean().round(2))
print('Distinct rating profiles:',len(X.drop_duplicates()))
print('All three ratings at five:',X.eq(5).all(axis=1).sum())
# %%
def classifier():
    return make_pipeline(StandardScaler(), LogisticRegression(C=1,max_iter=2000))
def evaluate(x, target, groups, estimator):
    return cross_val_predict(estimator, x, target, groups=groups, cv=LeaveOneGroupOut())
def report(name, target, pred):
    print(name, 'accuracy %.1f%%, macro F1 %.3f' % (100*accuracy_score(target,pred),f1_score(target,pred,average='macro')))
profile = X.astype(str).agg('-'.join,axis=1)
tests = pd.DataFrame({'code':df.code,'response':y})
for label, groups in [('category',df.group),('profile',profile)]:
    print('Hold out one',label,'at a time.',groups.nunique(),'folds')
    for name,estimator in [('majority',DummyClassifier(strategy='most_frequent')),('ratings',classifier())]:
        pred=evaluate(X,y,groups,estimator)
        tests[label+'_'+name]=pred
        report(name,y,pred)
    print(pd.DataFrame(confusion_matrix(y,pred,labels=labels),index=labels,columns=labels))
tests.to_csv(ROOT / 'data/held_out_predictions.csv',index=False)
# %%
decided = y.ne('Unsure')
print('Secondary check: only',int(decided.sum()),'definite decisions')
for name,estimator in [('majority',DummyClassifier(strategy='most_frequent')),('ratings',classifier())]:
    pred=evaluate(X[decided],y[decided],df.group[decided],estimator)
    report(name,y[decided],pred)
print('Non-summer items only:')
print(pd.crosstab(df.loc[~df.summer,'wear_days'].gt(0),y[~df.summer]))
# %%
model=classifier().fit(X,y)
grid=pd.DataFrame(product(range(1,6),repeat=3),columns=features)
scores=model.predict_proba(grid)
assert list(model.classes_)==labels and np.allclose(scores.sum(axis=1),1)
lookup={}
for (_,row),probs in zip(grid.iterrows(),scores):
    matches=y[X.eq(row).all(axis=1)].value_counts().reindex(labels,fill_value=0)
    lookup[''.join(map(str,row))]=[probs.round(7).tolist(),matches.tolist()]
assert len(lookup)==125 and sum(sum(v[1]) for v in lookup.values())==94
if (ROOT / 'analysis/template.html').exists():
    (ROOT / 'analysis/would_i_buy_again.html').write_text((ROOT / 'analysis/template.html').read_text().replace('__GRID__',json.dumps(lookup)))
print('All 125 rating profiles scored.')
