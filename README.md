# Does time of day help estimate HbA1c?

[![Reproduce](https://github.com/mingzhi-c/cgmacros-time-of-day/actions/workflows/reproduce.yml/badge.svg)](https://github.com/mingzhi-c/cgmacros-time-of-day/actions/workflows/reproduce.yml)
[![License: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Data: CGMacros](https://img.shields.io/badge/data-CGMacros%20v1.0.0-lightgrey.svg)](https://doi.org/10.13026/3z8q-x658)

Two glucose records can have similar averages but different daily patterns. This project tests whether retaining clock time in glucose histograms helps estimate a participant's laboratory HbA1c.

It is a small, cross-sectional analysis: HbA1c was measured at enrolment and CGM followed that visit. Each person contributes one feature vector. The purpose is to compare representations under the same evaluation procedure.

[Download report](https://github.com/mingzhi-c/cgmacros-time-of-day/releases/latest/download/report.html) · [Report source](reports/report.qmd) · [Project proposal](capstone-proposal.md) · [Data notes](metadata/README.md) · [Methods](docs/methods.md)

![Analysis overview: CGM readings from 44 participants become summary statistics, overall glucose histograms and time-of-day histograms. Separate ridge models estimate baseline HbA1c under participant-level nested cross-validation.](assets/workflow-overview.png)

*Analysis overview. The sensor is a schematic illustration. Example glucose profiles are from CGMacros participant 001; the scatter shows mean out-of-fold predictions from the summary model. Figure derived from [CGMacros v1.0.0](https://doi.org/10.13026/3z8q-x658), CC BY-NC-SA 4.0.*

## Main result

Of 45 participants, 44 met the fixed coverage rules. Simple glucose summaries gave the lowest held-out mean absolute error. Adding four time periods slightly improved on the overall histogram, with an uncertain gain.

| Representation | MAE ↓ | RMSE ↓ |
|:--|--:|--:|
| Training-set mean | 0.758 | 0.931 |
| Mean glucose, SD, time in range | **0.441** | **0.552** |
| Summaries + overall histogram | 0.475 | 0.580 |
| Overall features + four time periods | 0.460 | 0.560 |
| Overall features + two time periods* | 0.468 | 0.571 |

Errors are in **HbA1c percentage points**, from participant-level 5-fold cross-validation repeated 5 times, with 4 inner tuning folds. *Two periods are a prespecified sensitivity analysis. The four-period model's paired MAE reduction versus the overall histogram was 0.015 points (conditional participant-bootstrap interval −0.014 to 0.044). These intervals reuse the fitted cross-validation predictions and do not capture all training-set uncertainty. See the report for coverage, individual errors and limitations.

## Reproduce

Install [Pixi](https://pixi.sh), then run:

```bash
git clone https://github.com/mingzhi-c/cgmacros-time-of-day.git
cd cgmacros-time-of-day
pixi install --locked
pixi run reproduce
```

Open **`reports/report.html`** in a browser. It is a standalone HTML report with embedded figures. To check the result:

```bash
pixi run test
pixi run python scripts/check.py
```

The workflow is `download → features → evaluate → report`. The first run downloads the official 657 MB archive and extracts only 46 CSV files (about 47 MB); most archive content consists of material this analysis does not use. Later runs verify and reuse the raw CSVs. The archive and raw files stay local and are excluded from Git.

**Hardware:** a CPU laptop is sufficient; no GPU is used. Allow about 4 GB of free disk for the environment, archive and outputs, and 4 GB of RAM. The lock file targets Apple Silicon macOS (`osx-arm64`) and x86-64 Linux (`linux-64`). Internet access is required for the initial environment and data download. Download time depends on the connection; the analysis itself is small. GitHub Actions is configured to run the Linux workflow from a clean checkout.

## Expected outputs

| File | Contents |
|:--|:--|
| `reports/report.html` | Full report, figures, methods, limitations and software versions |
| `results/metrics.csv` | MAE, RMSE and conditional bootstrap intervals for all five models |
| `results/contrasts.csv` | Paired differences between representations |
| `results/predictions.csv` | Every held-out prediction, participant, repeat and fold |
| `results/folds.json` | Participant IDs in each training/test split |
| `results/figures/` | Three figures, each as PNG, SVG and PDF |
| `data/processed/quality.csv` | Inclusion decision and coverage for each participant |
| `data/processed/features.csv` | One row of features and outcome per eligible participant |

Pipeline-generated tables and figures, environments and raw data are ignored by Git. The static README overview is stored in `assets/`. The report recomputes its tables and plots from the pipeline outputs on every render. Fixed seeds and split records make the comparison auditable; tiny floating-point differences across platforms are possible.

## What's in the repository?

```text
config/analysis.yaml     Fixed bins, time windows, coverage rules and CV settings
scripts/                 Download, feature extraction, evaluation and plotting
reports/report.qmd       Executable Quarto report
tests/                   Checks for feature logic, metrics and missing-data handling
metadata/                Sources, licenses, data dictionaries and SHA-256 manifests
docs/                    Method decisions and peer-reproduction instructions
.github/workflows/       Clean-checkout reproduction workflow
pixi.toml + pixi.lock     Tasks and exact software environment
```

## Data availability and related work

Data are openly downloadable from **[CGMacros v1.0.0](https://physionet.org/content/cgmacros/1.0.0/)**, DOI [10.13026/3z8q-x658](https://doi.org/10.13026/3z8q-x658). The download script verifies the publisher's archive checksum and the recorded extracted-file checksums. Raw files are kept read-only. See [metadata/README.md](metadata/README.md) for the HbA1c unit discrepancy in the source dictionary and the treatment of interpolated readings.

The dataset publication is [Das et al., Scientific Data (2025)](https://doi.org/10.1038/s41597-025-05851-7). This repository is a CBIO7501 course project and has no separate research publication. It uses a histogram approximation to glucose distributions and makes no clinical validation claim.

## Cite and reuse

To cite this project, use [CITATION.cff](CITATION.cff) and include the release tag or commit used. Please also cite the [CGMacros dataset](https://doi.org/10.13026/3z8q-x658), its [paper](https://doi.org/10.1038/s41597-025-05851-7), and [PhysioNet](https://doi.org/10.1038/s44360-026-00096-z).

**Licenses:** code — [MIT](LICENSE); original documentation — CC BY 4.0; CGMacros and shared data-derived outputs — CC BY-NC-SA 4.0. The dataset's noncommercial and share-alike terms apply to its reuse. Full scope and attribution are in [LICENSES.md](LICENSES.md).

**Author and contact:** Mingzhi Chen · [Mingzhi.Chen@mbzuai.ac.ae](mailto:Mingzhi.Chen@mbzuai.ac.ae).
