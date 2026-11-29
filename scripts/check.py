"""Check output completeness and participant separation after reproduction."""
import json

import numpy as np
import pandas as pd

from common import MODELS, ROOT, settings
from download import verify_raw


def main():
    cfg = settings()
    assert verify_raw(), "Raw checksum validation failed"
    features = pd.read_csv(ROOT / "data/processed/features.csv")
    predictions = pd.read_csv(ROOT / "results/predictions.csv")
    folds = json.loads((ROOT / "results/folds.json").read_text())
    ids = set(features.subject)
    assert features.subject.is_unique
    assert np.isfinite(predictions.predicted).all()
    assert set(predictions.model) == set(MODELS)
    assert not predictions.duplicated(["subject", "model", "repeat"]).any()
    assert (predictions.groupby(["subject", "model"]).size() == cfg["outer_repeats"]).all()
    for fold in folds:
        train, test = set(fold["train"]), set(fold["test"])
        assert train.isdisjoint(test) and train | test == ids
        rows = predictions[(predictions.repeat == fold["repeat"]) & (predictions.fold == fold["fold"])]
        for model in MODELS:
            assert set(rows[rows.model == model].subject) == test
    assert (ROOT / "reports/report.html").stat().st_size > 10000
    for name in ["01-cohort", "02-representation", "03-performance"]:
        for ext in ["png", "svg", "pdf"]:
            assert (ROOT / f"results/figures/{name}.{ext}").is_file()
    print(f"Validated raw checksums, {len(ids)} participants, {len(predictions)} held-out predictions, report and figures.")


if __name__ == "__main__":
    main()
