# Data provenance

Source: CGMacros v1.0.0, PhysioNet, DOI https://doi.org/10.13026/3z8q-x658.
Retrieved 29 November 2026. Authors: Ricardo Gutierrez-Osuna, David Kerr, Bobak Mortazavi and Anurag Das.

The archive URL and publisher SHA-256 are recorded in `sources.tsv` and in the download script. `SHA256SUMS.txt`, the two data dictionaries and `CGMacros_LICENSE.txt` are retained from the versioned PhysioNet directory. `checksums.sha256` records all 46 CSVs extracted from the checksum-verified archive. The script verifies these checksums on every run and sets raw files to read-only.

Only `bio.csv` and `CGMacros-XXX.csv` are extracted. The archive includes food photographs and other files; they are not used or extracted. Participant IDs come from the filename and the `subject` field in `bio.csv`.

## Columns and units

- `Timestamp`: source clock time. Dates were shifted by a whole number of days for privacy. No additional timezone conversion is applied.
- `Dexcom GL`: glucose in mg/dL. The publisher interpolated 5-minute Dexcom measurements onto one-minute rows. Our code preserves missing values and adds no interpolation.
- `A1c PDL (Lab)`: laboratory HbA1c at enrolment, used as the outcome only. Values in the supplied file range from 4.6 to 8.5 and are consistent with **percent**, including the percent-based thresholds in the PhysioNet description. `DataDictionary_Bio.csv` instead labels this field `mmol/mol`. We retain the provided numeric values, interpret them as percent, and document the mismatch rather than applying a conversion. This is an interpretation of the supplied data and description, not confirmation from the depositors.

No diagnosis labels, other laboratory values, demographics, subject IDs or coverage metrics enter the predictors. The coverage table is retained for auditing exclusions.

## Quality decisions

Glucose is valid from 40 through 400 mg/dL. Missing or invalid readings remain missing. Duplicate timestamps, if present, are collapsed by averaging valid readings and counted in the quality table. Unparseable timestamps are counted and excluded.

The recorded window runs from the first to the last parseable timestamp. Missing minutes inside it count in the coverage denominator. A participant needs at least 120 valid hours overall and 12 valid hours in each six-hour clock period, accumulated over the record. These rules are set in `config/analysis.yaml`. The exclusion decision uses data availability and target presence, not predictive accuracy.

Raw data and derived tables are ignored by Git. Reproduction downloads from the original source. Data and shared data-derived outputs retain **CC BY-NC-SA 4.0** attribution and terms; see the original license file here and `LICENSES.md` in the project root.
