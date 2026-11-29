# Time-of-Day Glucose Distributions for HbA1c Estimation

Mingzhi Chen | CBIO7501 Capstone Proposal

## Project description

I will use CGMacros to compare simple ways of representing continuous glucose monitoring (CGM) data. This project follows P9, “Time-Varying Glucodensities,” from Statistical Methods for Digital Health. I will estimate each participant’s laboratory HbA1c using glucose summaries, an overall glucose distribution, and distributions that retain time of day. HbA1c was measured at enrolment, so this is a cross-sectional estimation study, not a forecast of future disease.

## Scientific question

Does retaining time of day in a glucose-distribution representation improve out-of-sample HbA1c estimation beyond conventional CGM summaries and an overall glucose distribution?

I will use one CGM device (Dexcom) and one row of features per participant. Three ridge-regression models will use: (1) mean glucose, standard deviation, and time in range; (2) these summaries plus a normalized whole-record glucose histogram; and (3) the same features plus histograms for four fixed six-hour periods. Glucose bins and time periods will be specified in a configuration file. This provides a simple approximation to time-conditional glucodensities. A training-set mean predictor will provide a baseline.

Evaluation will use participant-level nested cross-validation, with identical outer splits for all models and all learned preprocessing and tuning confined to training folds. I will report MAE, RMSE, paired error differences, and participant-level bootstrap uncertainty. I will examine missing-data coverage by time period and discuss the small sample size and interpolated CGM values. The core project uses CPU-based models. A Transformer comparison may be explored later, outside this capstone’s scope.

## GitHub repository and reproducibility

Public repository: https://github.com/mingzhi-c/cgmacros-time-of-day

The planned workflow will download and checksum data, preserve raw files, build features, evaluate models, and render a Quarto report through `pixi run reproduce`. It will include a locked Pixi environment, GitHub Actions, documented commits and pull requests, and a tagged release for peer reproduction.

## Data used and its license

CGMacros v1.0.0: 45 participants with approximately ten days of CGM. I will use timestamped Dexcom glucose and the `A1c PDL (Lab)` outcome in `bio.csv`; HbA1c and HbA1c-derived group labels will be excluded from predictors. Food images and microbiome data are outside scope.

Source: https://physionet.org/content/cgmacros/1.0.0/ (DOI: 10.13026/3z8q-x658). Data license: **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 (CC BY-NC-SA 4.0)**. I will cite the dataset and retain its license for any shared data derivatives. Project code will use the MIT License.
