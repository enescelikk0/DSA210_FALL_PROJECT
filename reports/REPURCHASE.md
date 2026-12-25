# Would I buy it again?
**20 of 38 items I did not use in 40 days received a Yes.** Among unused non-summer pieces the count was 10 of 26. The question asks whether I would repeat the original purchase at its original price, knowing what I know today.

Open analysis/would_i_buy_again.html locally to explore all 125 possible profiles. Run `python -m pip install -r requirements.txt` and `python analysis/model.py` here to rebuild the simulator and predictions, or run analysis/analysis.ipynb. Inputs are the 94 personal responses and the inventory and usage snapshots from the initial project commit. The 40-day usage totals are owner-supplied and used for description only. The simulation includes no photographs, weather or reconstructed outfits.

## What the test measures

One respondent rated comfort, fit and style from 1 to 5 and supplied a decision for every item. Logistic regression uses the ratings as ordered numeric predictors with equal spacing. The scaler fits only training rows in each fold. Seven category holdouts test transfer across product groups. A separate 34-fold sensitivity check holds identical scores together. Both pool predictions at item level. The primary model keeps Unsure as a class. A secondary comparison drops it and answers an easier question.

| Held-out unit | Majority accuracy | Ratings accuracy | Ratings macro F1 |
| --- | ---: | ---: | ---: |
| Category | 66.0% | 85.1% | 0.765 |
| Rating profile | 66.0% | 87.2% | 0.798 |

Only 10 of 19 uncertain responses were recognized in category holdouts. 35 of 94 products received three fives. One wardrobe, repeated ratings and simultaneous self-reports limit generalization. Outputs describe associations with stated intentions. No actual future transaction was tested. The interactive model refits on all data. Displayed probabilities have not been calibrated.
