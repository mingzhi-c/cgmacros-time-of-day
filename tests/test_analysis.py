import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from common import MODELS, settings
from evaluate import feature_sets, summarize_predictions
from features import glucose_record, summarize


def test_time_windows_keep_information_lost_by_global_histogram():
    cfg = settings()
    clock = pd.date_range("2020-01-01", periods=1440, freq="min")
    a = pd.Series(np.repeat([80., 120., 160., 220.], 360), index=clock)
    b = pd.Series(np.roll(a.to_numpy(), 360), index=clock)
    fa, _ = summarize(a, cfg)
    fb, _ = summarize(b, cfg)
    cols = feature_sets(pd.DataFrame([fa]))
    np.testing.assert_allclose([fa[k] for k in cols["global"]], [fb[k] for k in cols["global"]])
    assert any(fa[k] != fb[k] for k in cols["time6"])
    for prefix in ["global", "h6_00", "h6_06", "h6_12", "h6_18"]:
        assert np.isclose(sum(v for k, v in fa.items() if k.startswith(prefix+"_b")), 1)


def test_missing_minutes_are_not_interpolated(tmp_path):
    path = tmp_path / "record.csv"
    pd.DataFrame({"Timestamp": ["2020-01-01 00:00", "2020-01-01 00:02", "2020-01-01 00:03"],
                  "Dexcom GL": [100, 120, 999]}).to_csv(path, index=False)
    series, bad, duplicates = glucose_record(path, settings())
    assert len(series) == 4 and series.isna().sum() == 2
    assert bad == duplicates == 0


def test_predictor_allowlist_excludes_target_and_subject():
    frame = pd.DataFrame(columns=["subject", "hba1c", "diagnosis", "global_b0", "h6_00_b0"])
    for cols in feature_sets(frame).values():
        assert not {"subject", "hba1c", "diagnosis"}.intersection(cols)


def test_metric_averages_errors_before_predictions():
    rows = [{"model": model, "subject": person, "observed": 6., "predicted": prediction}
            for model in MODELS for person in [1, 2] for prediction in [5., 7.]]
    people, metrics, contrasts = summarize_predictions(pd.DataFrame(rows), settings())
    assert (people.predicted == 6).all()
    assert (metrics.mae == 1).all() and (metrics.rmse == 1).all()
    assert (contrasts.mae_reduction == 0).all()
    assert (contrasts.low == 0).all() and (contrasts.high == 0).all()
