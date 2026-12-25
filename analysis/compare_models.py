from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
"""Run from the repository root with python analysis/compare_models.py."""
import os
os.environ['OMP_NUM_THREADS']='1'
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score,precision_recall_fscore_support,confusion_matrix

d=pd.read_csv(ROOT / 'data/joined_inventory.csv')
features=['comfort','fit','style']
labels=['No','Unsure','Yes']
assert len(d)==d.code.nunique()==94 and d.retail.sum()==89
assert d[features].isin(range(1,6)).all().all() and d.would_buy_again.isin(labels).all()
models={
    'Majority':DummyClassifier(strategy='most_frequent'),
    'Logistic regression':make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000)),
    'KNN':make_pipeline(StandardScaler(),KNeighborsClassifier(n_neighbors=5)),
    'Decision tree':DecisionTreeClassifier(max_depth=3,min_samples_leaf=3,random_state=210),
    'Random forest':RandomForestClassifier(n_estimators=200,min_samples_leaf=2,random_state=210)
}
def score(y,p):
    precision,recall,f1,_=precision_recall_fscore_support(y,p,labels=labels,average='macro',zero_division=0)
    return [accuracy_score(y,p),precision,recall,f1]
scores=[]
predictions=[]
drops=[]
matrices={}
for name,frame,key in [('Category',d,'category'),('Rating profile',d,'profile'),('Purchased only',d[d.retail],'category')]:
    X=frame[features]
    y=frame.would_buy_again
    groups=frame.group if key=='category' else X.astype(str).agg('-'.join,axis=1)
    folds=list(LeaveOneGroupOut().split(X,y,groups))
    assert all(set(groups.iloc[t]).isdisjoint(groups.iloc[v]) for t,v in folds)
    for model,clf in models.items():
        p=cross_val_predict(clf,X,y,cv=folds)
        metrics=score(y,p)
        scores.append([name,len(y),len(folds),model,*metrics])
        predictions.append(pd.DataFrame(dict(test=name,model=model,code=frame.code,actual=y,predicted=p)))
        if name!='Category':
            continue
        matrices[model]=confusion_matrix(y,p,labels=labels)
        if model=='Majority':
            continue
        for col in features:
            reduced=cross_val_predict(clf,X.drop(columns=col),y,cv=folds)
            drops.append([model,col,metrics[-1],score(y,reduced)[-1],metrics[-1]-score(y,reduced)[-1]])
result=pd.DataFrame(scores,columns=['test','items','folds','model','accuracy','macro_precision','macro_recall','macro_f1'])
importance=pd.DataFrame(drops,columns=['model','removed','full_f1','reduced_f1','f1_drop'])
result.to_csv(ROOT / 'data/model_scores.csv',index=False,float_format='%.6f')
importance.to_csv(ROOT / 'data/feature_checks.csv',index=False,float_format='%.6f')
pd.concat(predictions).to_csv(ROOT / 'data/model_predictions.csv',index=False)
print(result.round(4).to_string(index=False))
print(importance.round(4).to_string(index=False))
print(matrices)

# Tied distances are common on a five-point scale. Keep the splits fixed.
rng=np.random.default_rng(210)
sensitivity=[]
for _ in range(50):
    shuffled=d.iloc[rng.permutation(len(d))]
    y=shuffled.would_buy_again
    p=cross_val_predict(models['KNN'],shuffled[features],y,groups=shuffled.group,cv=LeaveOneGroupOut())
    sensitivity.append(score(y,p))
print('KNN row-order check, min and max:',np.min(sensitivity,axis=0),np.max(sensitivity,axis=0))

fig,axes=plt.subplots(2,3,figsize=(10,6.4),layout='constrained')
for ax,(model,matrix) in zip(axes.flat,matrices.items()):
    rates=matrix/matrix.sum(axis=1,keepdims=True)
    ax.imshow(rates,cmap='BuGn',vmin=0,vmax=1)
    ax.set_xticks(range(3),labels)
    ax.set_yticks(range(3),labels)
    ax.tick_params(length=0)
    ax.set_title(model,loc='left',fontsize=12,fontweight='bold')
    for (i,j),count in np.ndenumerate(matrix):
        ax.text(j,i,str(count),ha='center',va='center',fontsize=13,color='white' if rates[i,j]>.58 else '#153443')
    ax.spines[:].set_visible(False)
ax=axes.flat[-1]
ax.axis('off')
ax.text(.05,.93,'How to read each grid',transform=ax.transAxes,va='top',weight='bold',fontsize=12)
ax.text(.05,.77,'Rows  ·  My answers\nColumns  ·  Predictions\n\nNumbers count pieces.\nDarker cells show a larger\nshare of each row.\n\nCorrect predictions lie\non the diagonal.',transform=ax.transAxes,va='top',linespacing=1.35)
fig.suptitle('Would I buy it again?   /   94 items, one category held out at a time',fontsize=15,color='#153443',weight='bold')
fig.savefig(ROOT / 'reports/model_errors.png',dpi=160,bbox_inches='tight')
