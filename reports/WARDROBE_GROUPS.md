# What makes something worth buying again?

**My four everyday pieces formed their own group.** My Crocs, bracelet, laptop bag and wallet appeared on all 40 days. I would buy all four again. Yet I would also buy 50 of 56 pieces in a different group whose median wear rate was only 5%. Frequent use is one way a purchase earns a Yes.

## How often did I say Yes?

For each condition I divided the number of Yes answers by all purchases meeting that condition. Unsure stays in the denominator. This uses all 89 purchases, excluding five gifts. These are my retrospective responses, with no separate record of future transactions.

| Condition | Yes | Unsure | No | Share saying Yes |
|---|---:|---:|---:|---:|
| Comfort 1–2 | 0 | 4 | 10 | 0/14 (0%) |
| Comfort 3 | 6 | 7 | 2 | 6/15 (40.0%) |
| Comfort 4–5 | 53 | 7 | 0 | 53/60 (88.3%) |
| Online | 28 | 2 | 2 | 28/32 (87.5%) |
| In store | 31 | 16 | 10 | 31/57 (54.4%) |
| Impulse | 9 | 1 | 2 | 9/12 (75.0%) |
| Discount | 9 | 2 | 1 | 9/12 (75.0%) |

Each block asks a separate question. An online purchase can also be an impulse purchase. I rated comfort and repurchase intent together, which could strengthen their association. Product mix may explain differences between channels. Small groups are especially sensitive to one response.

[All conditional rates, including expectations and other motives](../data/conditional_rates.csv)

## Which items are similar?

I used 85 purchases with November 2026 CPI-adjusted prices. Four December purchases had no available CPI. Sixteen year-only prices use estimated annual mean indices. For each item I used log adjusted price, days used divided by eligible days, and comfort, fit and style ratings. Logging reduces the influence of very high prices. I treated 1–5 ratings as equally spaced and standardized all five features to equalize their scales.

I fit K-Means with 40 starts per candidate and seed 210. Mean silhouette scores for k = 2 through 6 were 0.377, **0.421**, 0.294, 0.311 and 0.316. Within-group variation fell throughout the range without a decisive elbow. I chose three groups by silhouette, named them after fitting and then compared their repurchase answers. The answers played no role in fitting or choosing k.

![PCA projection of the purchases with silhouette and elbow diagnostics](wardrobe_map.png)

| Group | Items | Median adjusted TRY | Median wear rate | Median comfort / fit / style | Used at least once | Buy again |
|---|---:|---:|---:|---|---:|---:|
| 1 · Lower ratings | 25 | 767.91 | 0% | 2 / 3 / 2 | 12 | 1/25 |
| 2 · Everyday items | 4 | 388.24 | 100% | 5 / 5 / 5 | 4 | 4/4 |
| 3 · High ratings | 56 | 1,247.85 | 5% | 5 / 5 / 5 | 34 | 50/56 |

PCA projects the standardized features onto two axes. PC1 primarily reflects the three ratings. PC2 contrasts higher prices with higher wear rates. Together they retain 72.7% of variance. Points can overlap. K-Means used all five features, so the map hides some distances.

## How much do the choices matter?

I repeated scaling and group selection for each check. Adjusted Rand index (ARI) compares assignments for the same items regardless of group names. A score of 1 means complete agreement and 0 means chance-level agreement.

| Variation | Items | Selected k | ARI vs original |
|---|---:|---:|---:|
| Known purchase months only | 69 | 3 | 1.00 |
| Remove wear rate | 85 | 2 | 0.79 |
| Use price and wear rate only | 85 | 2 | 0.19 |

The known-month subset preserved assignments. Removing the ratings changed the grouping substantially. Three correlated ratings give my personal preferences considerable weight. The four-item group is small and specific to this window. These results describe one wardrobe and cannot establish causal effects or stable consumer types.

Run [wardrobe_groups.py](../analysis/wardrobe_groups.py) after [expectations.py](../analysis/expectations.py) and [inflation.py](../analysis/inflation.py) from the repository root. [Item assignments and PCA coordinates](../data/wardrobe_groups.csv) join to the inventory by code.
