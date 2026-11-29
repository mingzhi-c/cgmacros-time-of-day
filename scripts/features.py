import json

import numpy as np
import pandas as pd

from common import ROOT, directory, settings


def glucose_record(path, cfg):
    frame = pd.read_csv(path, usecols=["Timestamp", cfg["device"]])
    frame["time"] = pd.to_datetime(frame["Timestamp"], format="mixed", errors="coerce")
    values = pd.to_numeric(frame[cfg["device"]], errors="coerce")
    lo, hi = cfg["valid_glucose"]
    frame["glucose"] = values.where(values.between(lo, hi))
    bad_times = int(frame["time"].isna().sum())
    duplicates = int(frame.loc[frame["time"].notna(), "time"].duplicated().sum())
    series = frame.dropna(subset=["time"]).groupby("time")["glucose"].mean().sort_index()
    if series.empty:
        raise ValueError(f"No parseable timestamps: {path.name}")
    # The source is already interpolated to one-minute intervals. Add no interpolation.
    grid = pd.date_range(series.index.min(), series.index.max(), freq="min")
    if not series.index.isin(grid).all():
        raise ValueError(f"Off-grid timestamps in {path.name}")
    return series.reindex(grid), bad_times, duplicates


def distribution(values, bins):
    count, _ = np.histogram(np.asarray(values.dropna()), bins=bins)
    return count / count.sum() if count.sum() else np.full(len(bins) - 1, np.nan)


def summarize(series, cfg):
    valid = series.dropna()
    lo, hi = cfg["time_in_range"]
    features = {
        "mean_glucose": valid.mean(),
        "sd_glucose": valid.std(ddof=0),
        "time_in_range": valid.between(lo, hi).mean(),
    }
    coverage = {"valid_hours": len(valid) / 60, "coverage": series.notna().mean(),
                "span_days": len(series) / (60 * 24)}
    for j, value in enumerate(distribution(valid, cfg["glucose_bins"])):
        features[f"global_b{j}"] = value
    for width in cfg["period_hours"]:
        for start in range(0, 24, width):
            part = series[(series.index.hour >= start) & (series.index.hour < start + width)]
            coverage[f"h{width}_{start:02d}_hours"] = part.notna().sum() / 60
            coverage[f"h{width}_{start:02d}_coverage"] = part.notna().mean()
            for j, value in enumerate(distribution(part, cfg["glucose_bins"])):
                features[f"h{width}_{start:02d}_b{j}"] = value
    return features, coverage


def main():
    cfg = settings()
    bio = pd.read_csv(ROOT / "data/raw/bio.csv")
    bio["subject"] = pd.to_numeric(bio["subject"], errors="raise").astype(int)
    if bio["subject"].duplicated().any():
        raise ValueError("Duplicate participants in bio.csv")
    labels = pd.to_numeric(bio.set_index("subject")[cfg["target"]], errors="coerce")
    rows, quality = [], []
    for path in sorted((ROOT / "data/raw").glob("CGMacros-*.csv")):
        subject = int(path.stem.split("-")[-1])
        series, bad_times, duplicates = glucose_record(path, cfg)
        feat, cov = summarize(series, cfg)
        target = labels.get(subject, np.nan)
        reasons = []
        if not np.isfinite(target):
            reasons.append("missing HbA1c")
        if cov["valid_hours"] < cfg["min_valid_hours"]:
            reasons.append("insufficient total coverage")
        if any(cov[k] < cfg["min_period_hours"] for k in cov if k.startswith("h6_") and k.endswith("_hours")):
            reasons.append("insufficient six-hour-period coverage")
        included = not reasons
        quality.append({"subject": subject, "hba1c": target, **cov, "bad_timestamps": bad_times,
                        "duplicate_timestamps": duplicates, "included": included,
                        "reason": "; ".join(reasons) or "included"})
        if included:
            rows.append({"subject": subject, "hba1c": target, **feat})
    out = directory("data/processed")
    features = pd.DataFrame(rows).sort_values("subject")
    if len(features) < cfg["outer_folds"] * 2:
        raise ValueError("Too few eligible participants for the configured analysis.")
    if features.isna().any().any():
        raise ValueError("Missing features remain after coverage screening.")
    features.to_csv(out / "features.csv", index=False)
    pd.DataFrame(quality).to_csv(out / "quality.csv", index=False)
    directory("results")
    (ROOT / "results/cohort.json").write_text(json.dumps({
        "available": len(quality), "included": len(features), "excluded": len(quality) - len(features),
        "example_subject": int(features["subject"].min()), "config": cfg,
    }, indent=2) + "\n")
    print(f"Features: {len(features)}/{len(quality)} participants eligible.", flush=True)


if __name__ == "__main__":
    main()
