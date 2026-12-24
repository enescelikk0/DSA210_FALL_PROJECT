# My Wardrobe Has a Problem
*DSA210 | Would Girl Math hold up in my wardrobe?*

## How much of my wardrobe did I actually use?

I used **56 of 94 pieces** in 40 days. My Crocs, bracelet, laptop bag and wallet each appeared on all 40 days. Together they accounted for 160 of 496 item-days. Excluding summer pieces and accessories, I used **50 of 70 pieces**. One item-day means one piece used on one day.

The social media idea of “Girl Math” made me wonder how often I actually use the things I expect to wear all the time. My analysis uses personal records from 13 November to 22 December 2026. [Browse the item-level data](joined_inventory.csv) or download [the interactive study](girl_math_study.html) and open it locally to filter all 94 records by category and use.

## What makes a purchase worth repeating?

I would buy 53 of 60 purchases rated 4–5 for comfort again, compared with 0 of 14 rated 1–2. I then grouped 85 purchases using price, wear rate and three ratings. My four everyday pieces formed a separate cluster. Even in the high-rated group with a median wear rate of just 5%, I would buy 50 of 56 pieces again.

[Explore conditional probabilities, K-Means and PCA](WARDROBE_GROUPS.md)

![My 85 purchases projected onto two components, with cluster selection plots](wardrobe_map.png)

## Which purchases would I skip today?

Of 35 unused purchases, 17 still got a Yes when I asked whether I would buy them again. Three purchases I used got a No. Across all 89 purchases, the 12 I would skip cost 13,198 TRY (11.9% of reported prices). The [purchase review](PURCHASE_REVIEW.md) examines six examples, including two checkout add-ons I would buy again.

## Two pairs, same sticker price
I described two pairs of shoes as impulse purchases and remembered expecting to wear both often. Each carried a nominal price of 5,249 TL. Over 40 days, I wore my grey Under Armour pair 11 times and my white Lacoste pair zero times. I would buy the first again. The second felt too tight. The purchases occurred in different years. This is a personal example, not a controlled comparison of brands or channels.

## Did my expectations match my use?
From 13 November to 22 December 2026 I used 56 of 94 items. I later recalled my expectations at purchase, so use could have influenced what I remembered. Each item counts once per day. I checked each item total against my personal records and corrected the tracksuit top to 15 days. The workbook also contains reconstructed daily outfits. I excluded those sequences from the analysis. Item totals alone cannot establish which pieces I wore together.

| Expected frequent use | Items | Used at least once | Median share of eligible days worn | Would buy again |
|---|---:|---:|---:|---:|
| Yes | 66 | 47 (71.2%) | 12.5% | 46 (69.7%) |
| Unsure | 10 | 4 (40.0%) | 0% | 6 (60.0%) |
| No | 18 | 5 (27.8%) | 0% | 10 (55.6%) |

The median is calculated across item-level rates. The denominator starts at acquisition or the first day of the study, whichever came later. No threshold for “often” was specified, so any use measures coverage only. Among the 19 expected-use pieces that stayed unworn, ten still got a Yes on repurchase, seven a No and two an Unsure.

Excluding 13 summer items and five gifts leaves 76 items. The Yes and No groups show median wear rates of 15% and 0%. Repurchase Yes shares are 40/56 and 5/12. The eight undecided expectations remain visible separately. Collection, fit, season and opportunity can all influence the comparisons.

## How much of my wardrobe accounts for 80% of use?

I needed 27 of my 94 items to reach 80% of use. The top 19 accounted for 348 of 496 item-days (70.2%). One item worn twice on the same day counts once. Removing summer items and accessories changes the comparison. The top 14 of the remaining 70 accounted for 58.9% of use in that group.

![Cumulative use by share of wardrobe](concentration.png)

For the 89 purchased items, tops accounted for 38.6% of reported purchase prices and 15.7% of use. Excluding summer items and accessories narrowed the gap from 22.8 to 4.7 percentage points. Both denominators change. A winter observation period gives summer shirts few opportunities to appear, while accessories can be worn every day.

![Shares of purchase prices and use by category](shares.png)

Prices are nominal. The median was 650 TRY and the mean was 1,249 TRY. The [exploratory notebook](wardrobe_eda.ipynb) includes the price distribution and a snapshot of the data. Run `python eda.py` in the project folder to rebuild all three charts from the CSV.

## Do I wear expensive items more frequently?

Among 89 purchases I found a weak negative rank association between nominal price and the share of eligible days worn (Kendall’s tau-b = −0.121, two-sided p = 0.119). Within 17 product types, the more expensive item was used more frequently in 21 pairs and less frequently in 38. Another 39 pairs tied on price or wear rate. The within-type permutation test gave p = 0.145. This window offers little evidence that higher prices predict more frequent use.

![Wear rate by price and within-type pair counts](price_use.png)

Open the [executed notebook](price_use.ipynb) or run `python price_use.py` to reproduce the chart and [pair counts](within_type.csv).

See [the inflation analysis](INFLATION.md) for matched comparisons in November 2026 TRY, including a separate scenario for unknown purchase months.

## Could a model reproduce my answers?

I tested five classifiers on 94 items, holding out one product category at a time. KNN matched 81 answers and logistic regression matched 80. The difference was sensitive to row order. Removing comfort hurt every ratings-based model more than removing either of the other ratings.

[Compare the five models, their mistakes and the role of each rating](MODEL_COMPARISON.md)

## Acquisition categories

The 57 in-store purchases total 66,358 TRY and the 32 online purchases total 44,819 TRY. The field retail_price_try excludes gifts. The repurchase model uses only comfort, fit and style.

## Data and reproducibility

- [Open the interactive study](girl_math_study.html) locally. The cost simulator excludes five gifts. The separate [repurchase model](REPURCHASE.md) retains the original 94 judgments, including hypothetical ones for gifts.
- [Inventory](inventory.csv) contains unchecked, original prices. The 119,623 TRY sum includes 8,446 TRY in listed gift values. The 89 retail purchases total 111,177 TRY. These are inventory figures, not verified out-of-pocket spending.
- [Usage](usage.csv) includes seasonal flags and the tracksuit correction. [Purchase responses](purchase_answers.csv) include six Unknown materials. The [combined table](joined_inventory.csv) uses a one-to-one code join. The blank non-gift price for gifts is intentional.
- Run `python -m pip install -r requirements.txt` then `python expectations.py` or [open the executed notebook](expectations.ipynb). [Comparisons](comparisons.csv) contains seven views. The HTML is a snapshot of this submission.
- The inferential tests are classroom illustrations only. Item choices within one wardrobe can depend on each other. Conventional p-values assume independence and do not establish a causal effect or a population result.

## Optional extension · Girl Math calculator

The last section of the interactive study lets you set a target cost per wear for 89 purchases. Switch between original prices and November 2026 TRY for 85 items, including 16 annual-mean estimates. Four December purchases have original prices only. The output is the total lifetime use required under a chosen scenario. Observed counts stay separate because earlier use is unknown. Changing assumptions leaves the study results unchanged.
