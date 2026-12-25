from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
"""Run after expectations.py and inflation.py. All paths are relative to the project root."""
import os
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['OPENBLAS_NUM_THREADS'] = '1'
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, adjusted_rand_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

items = pd.read_csv(ROOT / 'data/joined_inventory.csv')
prices = pd.read_csv(ROOT / 'data/inflation_prices.csv')
d = items.merge(prices[['code','method','central_nov26_try']],on='code',validate='1:1')
assert len(d)==94 and d.code.is_unique
d = d.loc[d.retail].copy()
assert len(d)==89 and d.would_buy_again.isin(['Yes','No','Unsure']).all()
d['comfort_band'] = pd.cut(d.comfort,[0,2,3,5],labels=['1–2','3','4–5'])
tables = []
for field in ['expected_frequent_use','comfort_band','purchase_channel','purchase_motivation']:
    t = pd.crosstab(d[field],d.would_buy_again)[['Yes','Unsure','No']]
    t['n'] = t.sum(axis=1)
    t['yes_pct'] = (100*t.Yes/t.n).round(1)
    t.index.name = 'level'
    tables.append(t.reset_index().assign(condition=field))
prob = pd.concat(tables,ignore_index=True)
assert prob.groupby('condition').n.sum().eq(89).all()
prob.to_csv(ROOT / 'data/conditional_rates.csv',index=False)
print(prob.to_string(index=False))

d['rate'] = d.wear_days/d.eligible_days
d['log_price'] = np.log(d.central_nov26_try)
features = ['log_price','rate','comfort','fit','style']
a = d.dropna(subset=['log_price']).copy()
assert len(a)==85 and np.isfinite(a[features]).all().all()
def fit(frame,cols,seed=210):
    X = StandardScaler().fit_transform(frame[cols])
    models = {}
    for k in range(2,7):
        m = KMeans(n_clusters=k,n_init=40,random_state=seed).fit(X)
        models[k] = (silhouette_score(X,m.labels_),m)
    k = max(models,key=lambda i:models[i][0])
    return X,models,k

X,models,k = fit(a,features)
score,m = models[k]
a['cluster'] = m.labels_+1
scores = pd.DataFrame([(i,v[0],v[1].inertia_,np.bincount(v[1].labels_).min()) for i,v in models.items()],
                      columns=['k','silhouette','inertia','smallest_group'])
print(scores)
print(a.groupby('cluster')[['central_nov26_try','rate','comfort','fit','style']].median().to_string())
print(pd.crosstab(a.cluster,a.would_buy_again))
pca = PCA(n_components=2,svd_solver='full')
a[['PC1','PC2']] = pca.fit_transform(X)
print('Variance',pca.explained_variance_ratio_,pca.explained_variance_ratio_.sum())
print(pd.DataFrame(pca.components_,columns=features))
a[['code','cluster','PC1','PC2','would_buy_again']].to_csv(ROOT / 'data/wardrobe_groups.csv',index=False,float_format='%.6f')
for name,frame,cols in [('Known months',a[a.method=='monthly'],features),
                        ('Without wear rate',a,[c for c in features if c!='rate']),
                        ('Without ratings',a,['log_price','rate'])]:
    x,ms,best = fit(frame,cols)
    print(name,len(frame),best,ms[best][0],adjusted_rand_score(frame.cluster,ms[best][1].labels_))

# Plot the full five-feature partition in two dimensions. Never fit on the answers.
assert k == 3, 'Update the figure and interpretation if the selected k changes.'
fig = plt.figure(figsize=(11,6.2),layout='constrained')
gs = fig.add_gridspec(2,2,width_ratios=[1.85,1])
ax = fig.add_subplot(gs[:,0])
colors=['#b53d57','#8657af','#007b76']
labels=['Lower ratings','Everyday items','High ratings']
for i,group in a.groupby('cluster'):
    ax.scatter(group.PC1,group.PC2,s=65,marker=['o','D','^'][i-1],alpha=.8,
               color=colors[i-1],edgecolor='white',linewidth=.65,label=f'{labels[i-1]} ({len(group)})')
ax.legend(frameon=False,fontsize=10,loc='lower left')
ax.set_title('Where the 85 purchases fall',loc='left',weight='bold')
ax.set_xlabel(f'PC1 · {pca.explained_variance_ratio_[0]:.1%} of variance')
ax.set_ylabel(f'PC2 · {pca.explained_variance_ratio_[1]:.1%} of variance')
ax.margins(.12,.16)
for j,(key,title) in enumerate([('silhouette','Silhouette · higher is better'),('inertia','Elbow plot · within-group variation')]):
    b = fig.add_subplot(gs[j,1])
    b.plot(scores.k,scores[key],marker='o',color='#324866',lw=2)
    b.scatter(k,scores.loc[scores.k==k,key],color='#b53d57',s=100,zorder=3)
    b.set_xticks(scores.k)
    b.set_title(title,loc='left',fontsize=11,weight='bold')
    b.set_xlabel('Number of clusters')
for plot in fig.axes:
    plot.spines[:].set_visible(False)
    plot.set_axisbelow(True)
    plot.grid(color='#e5e8ec')
    plot.tick_params(length=0,pad=6)
fig.savefig(ROOT / 'reports/wardrobe_map.png',bbox_inches='tight',dpi=160)
