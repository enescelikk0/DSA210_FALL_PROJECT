# Can three ratings explain which items I would buy again?

**One extra correct answer separated KNN from logistic regression.** On the same 94 pieces KNN matched 81 of my answers and logistic regression matched 80. Both recognized just 10 of my 19 Unsure answers. I kept logistic regression in the simulator because it performed consistently when identical rating profiles were held out together.

## How I tested the models

I used comfort, fit and style (each rated 1–5) to classify my own Yes, Unsure and No answers. Five gifts have hypothetical answers. I held out each of seven categories in turn and pooled the predictions, so each item was tested once per model. The majority baseline always selected Yes. Accuracy counts correct answers. Macro precision, recall and F1 give each class equal weight, with undefined scores set to zero. This matters because 62 of 94 answers were Yes.

| Model | Accuracy | Macro precision | Macro recall | Macro F1 |
|---|---:|---:|---:|---:|
| Majority | 66.0% | 0.220 | 0.333 | 0.265 |
| Logistic regression | 85.1% | 0.782 | 0.754 | **0.765** |
| Five nearest neighbors | **86.2%** | 0.773 | 0.760 | 0.760 |
| Decision tree | 83.0% | 0.757 | 0.715 | 0.713 |
| Random forest | 84.0% | 0.766 | 0.733 | 0.718 |

![Confusion matrices for five classifiers on the same held-out categories](model_errors.png)

The decision tree identified 11 of 13 No answers but classified nine Unsure items as Yes. Logistic regression made that error six times. A simulator that reports only the most likely answer can hide this uncertainty.

## Where did my model get me wrong?

**All 14 mistakes involved Unsure.** When I gave a definite answer, the model never predicted the opposite. It marked five of my 75 definite answers as Unsure. The bigger problem was the reverse. It made a definite choice for nine of the 19 items I was unsure about.

These are the logistic regression predictions made with each item's category held out. The interactive calculator uses a model fitted to all 94 items, so its answers can differ.

| My answer | Predicted Yes | Predicted Unsure | Predicted No | Recall |
|---|---:|---:|---:|---:|
| Yes | 60 | 2 | 0 | 60/62 (96.8%) |
| Unsure | 6 | 10 | 3 | 10/19 (52.6%) |
| No | 0 | 3 | 10 | 10/13 (76.9%) |

### What the ratings missed

My grey home T-shirt and red home shorts both scored 5 for comfort, 1 for fit and 1 for style. I answered Yes for the T-shirt and Unsure for the shorts. A single rule based only on those three scores must give both the same answer. Across the wardrobe, six of 34 distinct rating combinations had conflicting answers. Even choosing the most common answer within each combination after seeing all responses would reproduce only 88 of 94. This is a descriptive limit for one fixed rule on these ratings, not a validation score.

Context suggests questions for follow-up. Four of the nine missed Unsure answers involved items with no formal occasion during the study. Two more were collectibles. Those notes describe why the items went unused. They do not establish why I hesitated to buy them again.

<details>
<summary>Review the 14 mismatches by item</summary>

Scores are comfort / fit / style. The Zara jacket was a gift, so its purchase decision was hypothetical.

| Code | Item | Scores | My answer | Prediction |
|---|---|---|---|---|
| DJ001 | Black Zara Denim jacket | 3/2/2 | No | Unsure |
| DS001 | Black Koton Denim shorts | 3/3/3 | No | Unsure |
| TS008 | Navy & green Jack & Jones T-shirt | 3/3/3 | No | Unsure |
| LS006 | Black Lefties Long-sleeve shirt | 2/3/3 | Unsure | No |
| OS001 | Black DeFacto Heavy overshirt | 2/2/2 | Unsure | No |
| PL004 | White LC Waikiki Polo | 2/3/4 | Unsure | No |
| BL002 | Black Belt (formal) | 3/3/5 | Unsure | Yes |
| BN001 | Navy Fenerium Beanie | 5/4/5 | Unsure | Yes |
| CP001 | Black Kampüs Store Casual cap | 5/3/5 | Unsure | Yes |
| FS001 | Black Formal shoes | 3/4/5 | Unsure | Yes |
| PL002 | White U.S. Polo Assn. Polo (June 2026) | 4/4/4 | Unsure | Yes |
| SU005 | Black Waistcoat | 3/5/3 | Unsure | Yes |
| HT001 | Grey Home T-shirt | 5/1/1 | Yes | Unsure |
| TT001 | Black Mascarano Tracksuit top | 5/3/3 | Yes | Unsure |

</details>

To reproduce the table, filter [predictions](../data/model_predictions.csv) to Category and Logistic regression, keep rows where actual and predicted differ, then join the [inventory](../data/joined_inventory.csv) by code. For the rating comparison, use all 94 items, group by comfort, fit and style, and sum the largest response count in each group.

## Does the ranking hold up?

- **Unseen rating profiles.** I kept identical triples together in 34 folds. Logistic regression achieved 87.2% accuracy and 0.798 macro F1. KNN dropped to 81.9% and 0.681. Repeated profiles can make a category holdout easier.
- **Purchases only.** Across 89 items, KNN had the highest accuracy (86.5%) and the tree had the highest macro F1 (0.784). The ranking depends on the sample and metric.
- **Tied distances.** With five-point ratings, several neighbors can be equally close. Across 50 row shuffles with the same category splits, KNN accuracy ranged from 84.0% to 87.2%. The one-item advantage depends on row order.

## What did each rating contribute?

I removed one rating at a time, retrained the models on the same category folds and measured the change in macro F1. Positive values mean performance fell when the rating was removed.

| Model | Comfort | Fit | Style |
|---|---:|---:|---:|
| Logistic regression | +0.322 | −0.025 | +0.008 |
| KNN | +0.287 | −0.052 | +0.029 |
| Decision tree | +0.189 | −0.073 | +0.029 |
| Random forest | +0.202 | −0.058 | +0.018 |

Comfort contributed the most in all four models. Removing fit improved every score in this check. Fit may overlap with comfort, and my small sample can make extra features noisy. A two-rating model would need a fresh evaluation before I could claim an improvement.

## Scope and reproduction

All ratings and decisions came from one person in the same exercise. This comparison describes how closely models reproduce my judgments. It cannot establish causality or predict future sales. The folds were reused for model comparison, with no independent final test. Small differences should be interpreted cautiously.

I used fixed settings. Scaling was fit inside each training fold for logistic regression and KNN. The tree used depth 3 and at least three items per leaf. The forest used 200 trees and at least two items per leaf. Both used seed 210.

After installing [requirements](../requirements.txt), run `python analysis/compare_models.py` in the project root using [joined_inventory.csv](../data/joined_inventory.csv). See [code](../analysis/compare_models.py), [all test scores](../data/model_scores.csv), [held-out predictions](../data/model_predictions.csv) and [feature checks](../data/feature_checks.csv).
