import json

import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, KFold, RepeatedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from common import MODELS, ROOT, directory, settings


def feature_sets(frame):
    summary = ["mean_glucose", "sd_glucose", "time_in_range"]
    overall = summary + [c for c in frame if c.startswith("global_b")]
    return {"mean": summary, "summary": summary, "global": overall,
            "time6": overall + [c for c in frame if c.startswith("h6_")],
            "time12": overall + [c for c in frame if c.startswith("h12_")]}


def summarize_predictions(predictions, cfg):
    predictions = predictions.assign(
        ae=lambda d: (d.predicted - d.observed).abs(),
        se=lambda d: (d.predicted - d.observed) ** 2,
    )
    people = predictions.groupby(["model", "subject"], sort=False).agg(
        observed=("observed", "first"), predicted=("predicted", "mean"),
        ae=("ae", "mean"), se=("se", "mean"),
    ).reset_index()
    ids = sorted(people.subject.unique())
    # Resample people, keeping all model errors paired and all repeats together.
    boot = np.random.default_rng(cfg["seed"]).integers(0, len(ids), (cfg["bootstrap_samples"], len(ids)))
    metrics = []
    for model in MODELS:
        part = people[people.model == model].set_index("subject").loc[ids]
        ae, se = part.ae.to_numpy(), part.se.to_numpy()
        interval = np.quantile(ae[boot].mean(axis=1), [0.025, 0.975])
        metrics.append({"model": model, "mae": ae.mean(), "rmse": np.sqrt(se.mean()),
                        "mae_low": interval[0], "mae_high": interval[1], "n": len(ids)})
    errors = people.pivot(index="subject", columns="model", values="ae").loc[ids]
    contrasts = []
    for candidate, reference in [("global", "summary"), ("time6", "global"), ("time12", "global")]:
        gains = (errors[reference] - errors[candidate]).to_numpy()
        interval = np.quantile(gains[boot].mean(axis=1), [0.025, 0.975])
        contrasts.append({"candidate": candidate, "reference": reference,
                          "mae_reduction": gains.mean(), "low": interval[0], "high": interval[1],
                          "people_improved": int((gains > 0).sum()), "n": len(ids)})
    return people, pd.DataFrame(metrics), pd.DataFrame(contrasts)


def main():
    cfg = settings()
    data = pd.read_csv(ROOT / "data/processed/features.csv")
    y = data.hba1c.to_numpy()
    outer = RepeatedKFold(n_splits=cfg["outer_folds"], n_repeats=cfg["outer_repeats"], random_state=cfg["seed"])
    predictions, folds = [], []
    for split, (train, test) in enumerate(outer.split(data)):
        repeat, fold = divmod(split, cfg["outer_folds"])
        inner = KFold(n_splits=cfg["inner_folds"], shuffle=True, random_state=cfg["seed"] + split)
        folds.append({"repeat": repeat, "fold": fold,
                      "train": data.subject.iloc[train].tolist(), "test": data.subject.iloc[test].tolist()})
        for name, columns in feature_sets(data).items():
            X = data[columns].to_numpy()
            if name == "mean":
                fitted = DummyRegressor().fit(X[train], y[train])
                alpha = None
            else:
                fitted = GridSearchCV(
                    make_pipeline(StandardScaler(), Ridge(solver="svd")),
                    {"ridge__alpha": cfg["ridge_alphas"]}, cv=inner,
                    scoring="neg_mean_absolute_error", n_jobs=1, error_score="raise",
                ).fit(X[train], y[train])
                alpha = fitted.best_params_["ridge__alpha"]
            for i, pred in zip(test, fitted.predict(X[test])):
                predictions.append({"subject": int(data.subject.iloc[i]), "repeat": repeat, "fold": fold,
                                    "model": name, "observed": y[i], "predicted": pred, "alpha": alpha})
        print(f"Nested CV {split + 1}/{cfg['outer_folds'] * cfg['outer_repeats']}", flush=True)
    out = directory("results")
    pred = pd.DataFrame(predictions)
    people, metrics, contrasts = summarize_predictions(pred, cfg)
    pred.to_csv(out / "predictions.csv", index=False)
    people.to_csv(out / "participant_errors.csv", index=False)
    metrics.to_csv(out / "metrics.csv", index=False)
    contrasts.to_csv(out / "contrasts.csv", index=False)
    (out / "folds.json").write_text(json.dumps(folds, indent=2) + "\n")
    (out / "feature_sets.json").write_text(json.dumps(feature_sets(data), indent=2) + "\n")
    print(metrics.to_string(index=False))


if __name__ == "__main__":
    main()
