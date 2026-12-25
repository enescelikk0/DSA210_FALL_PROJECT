# Does inflation change the price–use result?

The conclusion held up. I found little evidence that I wore pricier purchases more often, even when prices were expressed in November 2026 Turkish lira. Price adjustments describe purchasing power. They do not estimate resale value or the price of replacing my wardrobe.

| Matched sample | Original TRY | November 2026 TRY | Original tau-b (p) | Adjusted tau-b (p) |
|---|---:|---:|---:|---:|
| 69 known months with CPI | 103,650 | 133,431.22 | −0.069 (0.441) | −0.102 (0.250) |
| 85 including year-only estimates | 109,849 | 144,760.93 | −0.096 (0.233) | −0.103 (0.192) |

I compared prices against days used divided by eligible days during 13 November–22 December 2026, retaining zero-use items. Both columns use identical items within each row. Two-sided Kendall tests are exploratory because use of one item may depend on another.

## Handling missing information

- Each nominal price is multiplied by 142.33 and divided by the purchase month's general CPI. Item prices are rounded to two decimals before summing.
- For 12 purchases in 2024 and four in 2025 only the year is known. The second row substitutes the year's mean index. Using the highest and lowest monthly index in each year gives a total range of 143,435.52–146,808.38 TRY. This is a sensitivity range, not a confidence interval.
- Four December 2026 purchases totaling 1,328 TRY await December CPI. Five gifts have no acquisition cost in the analysis. Both groups retain their original listed values and have blank adjusted fields.

## Reproduction and sources

Run `python analysis/inflation.py` from the repository root. [Item results](../data/inflation_prices.csv) include a method flag. [Monthly CPI](../data/cpi_monthly.csv) uses the Turkish general consumer price index (2025 = 100), transcribed from [YMMNET](https://ymm.net/TUFE/TUFEGoster) on 24 December 2026. The script checks the November change against [TurkStat bulletin 58299](https://veriportali.tuik.gov.tr/Bulten/Index?p=Tuketici-Fiyat-Endeksi-Kasim-2026-58299) for both the month (1.11%) and year (30.08%).
