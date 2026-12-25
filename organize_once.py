"""One-time migration for the 46 project files at 1a2a460."""
from pathlib import Path
import re, json, subprocess

base = '1a2a460a439c0cc82debde643c0665272bf8f4ea'
names = subprocess.check_output(['git','ls-tree','--name-only',base],text=True).splitlines()
assert len(names)==46 and all(Path(n).is_file() for n in names)
assert not subprocess.call(['git','diff','--quiet',base,'--',*names])
keep = {'README.md','requirements.txt','index.html','girl_math_study.html'}
def target(n):
    if n in keep: return Path(n)
    if n.endswith('.csv'): return Path('data',n)
    if n.endswith(('.png','.md')): return Path('reports',n)
    return Path('analysis',n)
for folder in ['analysis','data','reports']:
    Path(folder).mkdir()
def paths(s,notebook=False):
    for n in names:
        if n.endswith(('.html','.csv','.png')) and n not in keep:
            for q in "'\"":
                s=s.replace(q+n+q,'ROOT / '+q+target(n).as_posix()+q)
    s=s.replace("f'{name}.csv'","ROOT / f'data/{name}.csv'").replace("name+'.png'","ROOT / 'reports' / (name+'.png')")
    s=s.replace("Path(ROOT / 'analysis/template.html')","(ROOT / 'analysis/template.html')").replace("Path(ROOT / 'analysis/would_i_buy_again.html')","(ROOT / 'analysis/would_i_buy_again.html')")
    pre="from pathlib import Path\nROOT = "+("(Path.cwd() if Path('data/inventory.csv').is_file() else Path.cwd().parent)" if notebook else "Path(__file__).resolve().parents[1]")+"\n"
    return pre+s
for n in names:
    p=Path(n)
    out=target(n)
    if n in keep:continue
    assert not out.exists()
    p.rename(out)
    if n.endswith('.py'):
        out.write_text(paths(out.read_text()).replace('python '+n,'python analysis/'+n))
    if n.endswith('.ipynb'):
        nb=json.loads(out.read_text())
        for cell in nb['cells']:
            if cell['cell_type']=='code':
                cell['source']=paths(''.join(cell['source']),True).splitlines(True)
        out.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')
    if n.endswith('.md'):
        s=out.read_text()
        for f in names:
            if target(f).parent!=Path('reports'):
                s=s.replace(']('+f+')','](../'+target(f).as_posix()+')')
            if f.endswith('.py'):s=s.replace('python '+f,'python analysis/'+f)
        s=s.replace('Open would_i_buy_again.html','Open analysis/would_i_buy_again.html').replace('run analysis.ipynb','run analysis/analysis.ipynb')
        out.write_text(s)
for n in names: assert target(n).is_file()

Path('README.md').write_text('# My Wardrobe Has a Problem\n**Enes Çelik · DSA210 · Sabancı University · Fall 2026**\n\n[**Explore my digital wardrobe →**](https://enescelikk0.github.io/DSA210_FALL_PROJECT/)  ·  [Read the study and try the simulator](https://enescelikk0.github.io/DSA210_FALL_PROJECT/girl_math_study.html)\n\nTwo pairs of shoes cost me 5,249 TL each. Over 40 days I wore my grey Under Armour pair 11 times and my white Lacoste pair zero times. The Lacostes felt too tight. I bought the pairs in different years, but seeing the same price beside such different outcomes made me curious.\n\nI had seen people use “Girl Math” to justify a purchase by dividing its price by the number of times they imagined wearing it. **How much of my wardrobe did I actually use, and what would I buy again?**\n\n## Forty days in my wardrobe\n\nFrom 13 November to 22 December 2026 I used **56 of 94 pieces**. My Crocs, bracelet, laptop bag and wallet alone accounted for 160 of 496 item-days. Each piece counts once per day, even if I wore it twice.\n\n![Cumulative share of use, with and without summer pieces and accessories](reports/concentration.png)\n\nThe most-used fifth of my wardrobe accounted for 70.2% of use. After removing summer pieces and accessories, I used 50 of 70 pieces and the top fifth accounted for 58.9% of use. Both the items and the denominator changed.\n\n## What surprised me\n\n| Question | Finding | Evidence |\n|---|---|---|\n| Did I use the pieces I expected to wear often? | 47 of 66 appeared at least once. This measures any use. I had no threshold for “often.” | [Expectations](analysis/expectations.ipynb) |\n| Did more expensive items get more use? | The association was weak across 89 purchases (Kendall’s τ-b = −0.121, p = 0.119). Adjusting for inflation gave a similar result on a matched subset. | [Price tests](analysis/price_use.ipynb) · [Inflation](reports/INFLATION.md) |\n| Did I regret unused purchases? | I would still buy 17 of the 35 unused purchases again. Of the 54 I used, three received a No. | [Six examples](reports/PURCHASE_REVIEW.md) |\n| What distinguished the pieces I valued? | I would buy 53 of 60 items rated highly for comfort again, compared with 0 of 14 rated low. | [Conditional rates, clustering and PCA](reports/WARDROBE_GROUPS.md) |\n| Could a model reproduce my answers? | Logistic regression matched 80 of 94 answers with one category held out at a time. The majority baseline matched 62. | [Five models](reports/MODEL_COMPARISON.md) · [Repurchase experiment](reports/REPURCHASE.md) |\n\n## Data and limitations\n\nI checked my item-level totals against my personal records, including the corrected tracksuit top count. I excluded reconstructed daily outfits. Wear rates use only days each piece was available. The winter window cannot establish lifetime cost per wear, so the simulator keeps hypothetical lifetime use separate.\n\nFive gifts have hypothetical repurchase answers and are excluded from spending. Original prices are self-reported. The November 2026 CPI comparison covers 69 known purchase months plus a separate scenario with 16 year-only estimates. Four December purchases await CPI.\n\nMy recalled expectations, ratings and repurchase decisions can influence each other. The tests are exploratory. This is one wardrobe, and the models describe stated intentions rather than future transactions.\n\n## Explore the project\n\n- [Data](data/) · [Inventory](data/inventory.csv), [wear counts](data/usage.csv), [purchase responses](data/purchase_answers.csv), [repurchase answers](data/repurchase_answers.csv) and [combined table](data/joined_inventory.csv)\n- [Analysis](analysis/) · Start with the [exploratory notebook](analysis/wardrobe_eda.ipynb). The [repurchase notebook](analysis/analysis.ipynb) covers the classifier behind the simulator.\n- [Reports and figures](reports/) · Detailed findings, methods and checks\n\n<details>\n<summary>Reproduce the analysis</summary>\n\nFrom the repository root, run the following commands in a Python environment. The study used scikit-learn 1.8.0.\n\n```bash\npython -m pip install -r requirements.txt\npython analysis/expectations.py\npython analysis/eda.py\npython analysis/price_use.py\npython analysis/inflation.py\npython analysis/purchase_review.py\npython analysis/wardrobe_groups.py\npython analysis/model.py\npython analysis/compare_models.py\n```\n\nThe scripts write tables to data/ and plots to reports/. The two public HTML pages contain snapshots. Running the scripts does not rebuild those pages.\n\n</details>\n')
