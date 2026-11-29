# Analysis decisions

The comparison is deliberately small: one device, one outcome, one row per participant, and the same regression family across representations. Clock-time histograms test whether the representation adds useful information while remaining easy to inspect.

## Fixed choices

The initial configuration was written before evaluating the models: seed 20261129; seven glucose bins; four six-hour periods for the main comparison; two twelve-hour periods as a sensitivity analysis. All five models are reported. Coverage rules are based on valid recording time. No threshold, bin or split was selected by looking for a favorable result.

The summary features are mean glucose, population standard deviation and the fraction of valid values in 70–180 mg/dL (inclusive). Histograms are normalized separately over valid readings in each period. A partial day contributes its available readings. This means periods are represented by distributions rather than total recording duration.

Ridge regression handles correlated histogram features without selecting bins on the full dataset. Standardization and penalty tuning occur inside training folds. A 5-by-5 repeated outer CV gives held-out estimates; an inner 4-fold CV selects the penalty by MAE. Models share splits. No participant appears in both sides of a split.

## Reading the uncertainty

Each person's absolute and squared errors are averaged over repeats before calculating overall MAE and RMSE. Bootstrap samples draw participants, preserving paired models and repeated predictions. These are conditional descriptive intervals: fitting is not repeated in each bootstrap, and cross-validation training sets overlap. No p-values or claim of clinical superiority are made.

The observed-versus-predicted plot averages predictions for readability. Its pointwise absolute errors differ from the MAE used for evaluation. Both choices are stated in the figure caption.

## Reproduction checks

Tests check that shifting a synthetic record changes period histograms while leaving the overall histogram unchanged, missing minutes stay missing, labels and IDs are excluded from predictors, and errors are aggregated before averaging predictions. `scripts/check.py` checks raw hashes, complete held-out predictions, disjoint participant splits and required output files.

Changing the configuration is a new analysis. Re-run the entire workflow and update the README result summary when doing so. The HTML report calculates its tables, figures and numerical summary from the current outputs.
