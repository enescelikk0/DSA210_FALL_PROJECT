# Purchase Mistake Analysis
## Would I skip it if I could choose again?

Of the 35 purchases I left unused during 13 November–22 December 2026, **17 still got a Yes**. Three purchases I used got a No. Counting unused pieces as mistakes would miss both patterns.

I asked whether I would buy each piece again at its original price, knowing what I know now. I use my direct answers here. A No indicates a choice I would change today. An Unsure stays separate. Each cell shows the number of pieces and the sum of their original reported prices.

| Use during the study | Yes | Unsure | No |
|---|---:|---:|---:|
| Unused | 17 / 37,869 TRY | 9 / 5,448 TRY | 9 / 10,848 TRY |
| Used | 42 / 49,103 TRY | 9 / 5,559 TRY | 3 / 2,350 TRY |
| All | 59 / 86,972 TRY | 18 / 11,007 TRY | 12 / 13,198 TRY |

The 12 purchases I would skip account for **11.9% of 111,177 TRY** in reported prices across 89 purchases. I excluded five gifts. These amounts describe spending associated with my answers. The data cannot establish losses, resale proceeds or what I would have spent instead.

## Six purchases I remembered

I chose these examples because I remembered a specific detail about each purchase. Days used are shown over days available within the study. The last price column expresses purchasing power in November 2026 TRY.

| Piece | What I remembered | Days | Buy again? | Original TRY | Adjusted TRY |
|---|---|---:|---|---:|---:|
| White DeFacto tee | I missed the 100% polyester label | 0/40 | No | 400 | 437.97 |
| Black DeFacto tee | Same fabric issue | 0/40 | No | 400 | 437.97 |
| Blue Koton jeans | I chose too small a size | 0/40 | No | 850 | 1,449.22 |
| White Lacoste shoes | I liked the look but the shoes felt tight | 0/40 | No | 5,249 | 7,439.66 |
| Green Mavi tee | I wanted to reach a checkout threshold | 3/18 | Yes | 500 | Pending |
| Anthracite LC Waikiki tee | Same checkout decision | 3/18 | Yes | 330 | Pending |

**One pair drives the total.** The four No examples cost 6,899 TRY combined, equivalent to 9,764.82 TRY in November 2026. They account for 52.3% of all No spending. The shoes alone make up 76.1% of the four examples' original cost. Without them the other three total 1,650 TRY.

**The checkout example challenged my assumption.** The two December shirts cost 830 TRY combined. Each got three days of use and a Yes. My survey recorded Discount as the motivation. The checkout detail comes from my own notes. I don't know how much I saved on the order. December CPI was unavailable, so I kept both adjusted prices blank.

## What I would change

I would check fabric labels before buying the same design in two colors and try shoes and jeans for comfort before committing. For a checkout offer I would ask whether I would still choose the extra piece on its own.

These six selected examples cannot isolate the effects of fabric, fit or discounts. Season, time owned and personal preferences can affect both use and recall. Zero days applies only to this window.

Run [purchase_review.py](../analysis/purchase_review.py) from the repository root to reproduce the totals and [case data](../data/purchase_cases.csv) from the [inventory and responses](../data/joined_inventory.csv) and [adjusted prices](../data/inflation_prices.csv). See the [CPI method](INFLATION.md).
