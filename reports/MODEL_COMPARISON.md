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
