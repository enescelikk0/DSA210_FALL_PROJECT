# My Wardrobe Has a Problem

**Enes Çelik · DSA210 · Sabancı University · Fall 2026**

I thought I used 75–80% of my wardrobe. My personal records show that I used **56 of 94 pieces (59.6%)** over 40 days.

[How I counted use](#data-and-limitations)

[**Explore the wardrobe →**](https://enescelikk0.github.io/DSA210_FALL_PROJECT/) · [**Play the five-question challenge**](https://enescelikk0.github.io/DSA210_FALL_PROJECT/#challenge) · [**Read the report (PDF)**](Final_Report.pdf)

[![56 of 94 pieces used. The most expensive 18 purchases accounted for 61.54% of spending and 14.49% of purchased item-days.](reports/overview.png)](https://enescelikk0.github.io/DSA210_FALL_PROJECT/#spending)

I paid 5,249 TL for each of two pairs of shoes. Over those 40 days, I wore the grey Under Armour pair 11 times. The white Lacostes felt too tight, so I wore them zero times. Social media’s “Girl Math” gave me a question to test. **How well did the value I imagined at checkout match what I actually wore?**

## Three findings to explore

| What I found | Try it |
|---|---|
| **27 pieces** accounted for 401 of 496 item-days (80.8%). | [Change the size of my rotation](https://enescelikk0.github.io/DSA210_FALL_PROJECT/#rotation) |
| **Six unused accessories** pushed the category cost from 11.88 to 42.64 TL per item-day. Accessories still had the lowest measurable cost. | [Include or exclude unused purchases](https://enescelikk0.github.io/DSA210_FALL_PROJECT/#spending) |
| **17 of 35** unused purchases were things I would still buy again. | [Try the repurchase model](https://enescelikk0.github.io/DSA210_FALL_PROJECT/girl_math_study.html#repurchase) |

One item-day means one piece used on one day. The totals are my personal wear counts for 13 November–22 December 2026 in Istanbul. Spending comparisons exclude five gifts and their six item-days.

**Considering a purchase?** [Enter your price and monthly wear estimate](https://enescelikk0.github.io/DSA210_FALL_PROJECT/#buy) to see how long it would take to hit your cost-per-wear target.

## What changes when I check my assumptions?

- [Remove four everyday items](https://enescelikk0.github.io/DSA210_FALL_PROJECT/#rotation). Without my Crocs, bracelet, laptop bag and wallet, I still needed 28 pieces to cover 80% of use. The Gini fell from 0.6999 to 0.6474.
- [Compare comfort, style and price](https://enescelikk0.github.io/DSA210_FALL_PROJECT/#comfort). Across 89 purchases, price barely tracked comfort (Kendall’s τ-b = 0.022). Comfort tracked use more closely than style did (0.374 vs. 0.086). Among 34 tops, price and comfort were more closely related (0.379).
- [Stress-test the counts](https://enescelikk0.github.io/DSA210_FALL_PROJECT/#robustness). With a hypothetical 25% chance of a one-day error per used item and a 10% chance of one missed use per unused item, the central 95% of 10,000 runs needed 26–28 pieces to cover 80% of use. This measures sensitivity under assumptions and cannot verify my records.

[My six shopping rules for 2027](https://enescelikk0.github.io/DSA210_FALL_PROJECT/#rules) · [Code and simulation assumptions](analysis/rotation.py)

## Evidence and methods

<details>
<summary>How concentrated was use, and how much did unused pieces cost?</summary>

![Cumulative share of use, with and without summer pieces and accessories](reports/concentration.png)

The most-used fifth accounted for 70.2% of use. After excluding summer pieces and accessories, I used 50 of 70 pieces and the top fifth accounted for 58.9% of use. The item-day Gini fell from 0.6999 to 0.5999.

- **Idle capital.** Of 38 unused pieces, three were gifts. The other 35 cost 54,165 TL, or 48.72% of original spending. This is 72,985.02 TL in November 2026 purchasing power. Five missing months yield a range of 72,538.35–73,668.07 TL using annual CPI extremes. This spending does not establish a loss.
- **Money vs. usage.** The 18 most expensive purchases accounted for 61.54% of spending and 14.49% of use. The cheapest 18 accounted for 3.73% and 30.20%. The most-used fifth accounted for 23.54% and 69.39%. Four pieces tied for the final two places by use, so each received half weight.

These comparisons use 89 purchases and 490 item-days, excluding gifts on both sides. [Reproduce the calculations](analysis/rotation.py).

| Scope | Recorded item-days | Pieces for 80% | For 90% | For 95% | Median window CPW |
|---|---:|---:|---:|---:|---:|
| All 94 pieces | 496 | 27 | 36 | 42 | 96.43 TL |
| Without accessories | 353 | 27 | 34 | 40 | 110.00 TL |
| Without accessories and summer items | 348 | 26 | 33 | 39 | 113.44 TL |
| Without the four everyday items | 336 | 28 | 35 | 41 | 105.00 TL |

The planner ranks items by days used. Thirty items covered 419 of 496 item-days. The result describes this window only. It cannot establish how many items would meet my needs throughout the year. Median window cost per wear divides each used purchase’s original price by its days used, then takes the median. The four samples include 54, 49, 48 and 50 used purchases.

The matrix compares original price and wear rate within categories. Values equal to the median stay in the lower group. The challenge uses selected pairs and stores no responses. [Reproduce the calculations](analysis/rotation.py).

[Compare price and use within categories](https://enescelikk0.github.io/DSA210_FALL_PROJECT/#matrix)

</details>

<details>
<summary>Did I prefer older clothes?</summary>

The 2024 Koton hoodie beat the 2026 Levi’s quarter-zip 11 days to two. Across 63 comparable purchases, the older cohort’s category-weighted use rate was **4.38 percentage points lower** (95% bootstrap interval −15.56 to +5.80, two-sided permutation p = 0.490). Excluding footwear reversed the gap to +1.09 points. My hoodie story does not establish a general preference.

[Explore the year comparison, Lorenz curve and purchase diary](https://enescelikk0.github.io/DSA210_FALL_PROJECT/#evidence). Eight pieces I reconsidered cost 10,429 TL. This amount cannot measure regret or financial loss.

</details>

<details>
<summary>How did expectations, price and comfort relate to my choices?</summary>

| Question | Finding | Evidence |
|---|---|---|
| Did I use the pieces I expected to wear often? | 47 of 66 appeared at least once. This measures any use. I had no threshold for “often.” | [Expectations](analysis/expectations.ipynb) |
| Did more expensive items get more use? | The association was weak across 89 purchases (Kendall’s τ-b = −0.121, p = 0.119). Adjusting for inflation gave a similar result on a matched subset. | [Price tests](analysis/price_use.ipynb) · [Inflation](reports/INFLATION.md) |
| Did I regret unused purchases? | I would still buy 17 of the 35 unused purchases again. Of the 54 I used, three received a No. | [Six examples](reports/PURCHASE_REVIEW.md) |
| What distinguished the pieces I valued? | I would buy 53 of 60 items rated highly for comfort again, compared with 0 of 14 rated low. | [Conditional rates, clustering and PCA](reports/WARDROBE_GROUPS.md) |
| Could a model reproduce my answers? | Logistic regression matched 80 of 94 answers with one category held out at a time. The majority baseline matched 62. | [Five models](reports/MODEL_COMPARISON.md) · [Repurchase experiment](reports/REPURCHASE.md) |

</details>

## Data and limitations

I supplied the number of days I used each item from my own records for 13 November through 22 December 2026 in Istanbul. I checked all 94 totals individually. Each item counts at most once per day. Several items can count on the same day, giving 496 item-days over 40 days.

**Correction to the source description.** I identified an error in the source labels in my working spreadsheet. An earlier version of this report relied on those labels to classify the counts. I confirm that the published totals come from my personal records. A separate AI-assisted reconstruction of daily outfits in the workbook is excluded from the analysis, along with weather and generated dates. The public totals cannot establish which pieces I wore together. [Report, page 2](Final_Report.pdf)

I corrected an omitted entry for the Mascarano tracksuit top (`TT001`). I reported wearing it on the same 15 days as the matching bottoms. The table shows the effect of correcting the omission.

| Treatment of the top | Pieces used | Item-days | Pieces covering 80% of use |
|---|---:|---:|---:|
| Initial count of 0 days | 55/94 (58.5%) | 481 | 26 |
| Corrected count of 15 days | 56/94 (59.6%) | 496 | 27 |

To reproduce the first row, set only `TT001` to zero in a copy of [usage.csv](data/usage.csv), sort wear days from highest to lowest and count how many pieces bring the cumulative total to at least 80%. Both versions put most use in fewer than a third of the wardrobe.

Wear rates divide days used by calendar days from the later of the study start and the recorded availability date through 22 December. This denominator includes days when an item might have been impractical or out of reach. The winter window cannot establish lifetime cost per wear, so the simulator keeps hypothetical lifetime use separate.

Five gifts have hypothetical repurchase answers and are excluded from spending. Original prices are self-reported. The November 2026 CPI comparison covers 69 known purchase months plus a separate scenario with 16 year-only estimates. Four December purchases await CPI.

The repurchase model uses comfort, fit and style only. Its target is my stated answer, so it does not validate the wear counts. [Inspect all 14 prediction errors](reports/MODEL_COMPARISON.md#where-did-my-model-get-me-wrong).

My recalled expectations, ratings and repurchase decisions can influence each other. The tests are exploratory. This is one wardrobe, and the models describe stated intentions rather than future transactions.

## AI assistance

I used OpenAI ChatGPT and Codex to help prepare the workbook, explore a separate daily outfit reconstruction, write and run analysis code, build simulations and interactive web pages, produce figures and draft English text. I supplied the wardrobe information, personal ratings and purchase decisions and reviewed the item totals.

The workbook and personal supporting records are private. The scripts reproduce the calculations from the published inputs. They cannot independently verify the inputs against my private records.

## Explore the project

- [Data](data/) · [Inventory](data/inventory.csv), [wear counts](data/usage.csv), [purchase responses](data/purchase_answers.csv), [repurchase answers](data/repurchase_answers.csv) and [combined table](data/joined_inventory.csv)
- [Analysis](analysis/) · Start with the [exploratory notebook](analysis/wardrobe_eda.ipynb). The [repurchase notebook](analysis/analysis.ipynb) covers the classifier behind the simulator.
- [Reports and figures](reports/) · Detailed findings, methods and checks

<details>
<summary>Reproduce the analysis</summary>

From the repository root, run the following commands in a Python environment. The scripts were tested with Python 3.12.16 and the package versions in requirements.txt.

```bash
python -m pip install -r requirements.txt
python analysis/expectations.py
python analysis/eda.py
python analysis/price_use.py
python analysis/inflation.py
python analysis/purchase_review.py
python analysis/wardrobe_groups.py
python analysis/model.py
python analysis/compare_models.py
python analysis/rotation.py
```

The scripts write tables to data/ and plots to reports/. The notebooks include data snapshots. Run each in a fresh kernel to avoid carrying plot settings between notebooks. Use the Python scripts above to reproduce the results from the repository files. The public web pages and PDF are static exports and require separate updates.

</details>
