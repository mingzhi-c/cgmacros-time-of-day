"""Data figures used by the Quarto report; also export editable SVG and PDF."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import MODELS, ROOT, directory, settings
from features import glucose_record

COLORS = ["#9AA7B0", "#405C73", "#268C88", "#D68C53", "#8D79A0"]


def style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10, "axes.titlesize": 12,
        "axes.labelsize": 10, "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#7B8991", "axes.linewidth": .7,
        "text.color": "#203747", "axes.labelcolor": "#203747",
        "xtick.color": "#52636E", "ytick.color": "#52636E",
        "figure.facecolor": "white", "axes.facecolor": "white",
        "svg.fonttype": "none", "pdf.fonttype": 42,
        "savefig.dpi": 180,
    })


def save(fig, name):
    out = directory("results/figures")
    for extension in ("png", "svg", "pdf"):
        fig.savefig(out / f"{name}.{extension}", bbox_inches="tight")
    return fig


def cohort():
    style()
    quality = pd.read_csv(ROOT / "data/processed/quality.csv")
    included = quality[quality.included]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
    ax = axes[0]
    ax.hist(included.hba1c, bins=np.arange(4, 10.01, .5), color=COLORS[2], edgecolor="white")
    ax.set(xlabel="Laboratory HbA1c (%)", ylabel="Participants", title="A   Outcome distribution")
    ax.set_xlim(4, 10)
    ax = axes[1]
    for i, start in enumerate(range(0, 24, 6)):
        values = included[f"h6_{start:02d}_coverage"].to_numpy() * 100
        jitter = np.linspace(-.15, .15, len(values))
        ax.scatter(i + jitter, np.sort(values), s=15, color=COLORS[1], alpha=.55)
        ax.plot([i-.23, i+.23], [np.median(values)] * 2, color=COLORS[3], lw=2.5)
    ax.set(xticks=range(4), xticklabels=["00–06", "06–12", "12–18", "18–24"],
           xlabel="Clock time (hours)", ylabel="Valid minutes / recorded window (%)",
           title="B   Coverage across the day", ylim=(0, 105))
    return save(fig, "01-cohort")


def representation(subject):
    style()
    cfg = settings()
    record, _, _ = glucose_record(ROOT / f"data/raw/CGMacros-{subject:03d}.csv", cfg)
    feat = pd.read_csv(ROOT / "data/processed/features.csv").set_index("subject").loc[subject]
    fig = plt.figure(figsize=(10, 6.2), layout="constrained")
    grid = fig.add_gridspec(2, 2, height_ratios=[1, 1.2])
    ax = fig.add_subplot(grid[0, :])
    hours = (record.index - record.index[0]).total_seconds() / 3600
    show = hours < 48
    ax.plot(hours[show], record[show], lw=1.2, color=COLORS[1])
    ax.set(xlabel="Hours since the first recorded minute", ylabel="Glucose (mg/dL)",
           title=f"A   Participant {subject:03d} · first 48 hours", xlim=(0, 48))
    ax = fig.add_subplot(grid[1, 0])
    labels = [f"{a}–<{b}" for a, b in zip(cfg["glucose_bins"][:-1], cfg["glucose_bins"][1:])]
    vals = feat[[f"global_b{j}" for j in range(len(labels))]].to_numpy() * 100
    ax.bar(range(len(labels)), vals, color=COLORS[2], width=.75)
    ax.set(xticks=range(len(labels)), xticklabels=labels, ylabel="Valid readings (%)",
           xlabel="Glucose bin (mg/dL)", title="B   Overall distribution")
    ax.tick_params(axis="x", rotation=40)
    ax = fig.add_subplot(grid[1, 1])
    matrix = np.array([[feat[f"h6_{h:02d}_b{j}"] for j in range(len(labels))] for h in range(0, 24, 6)]) * 100
    im = ax.imshow(matrix, cmap="YlGnBu", aspect="auto", vmin=0, vmax=max(50, matrix.max()))
    for row in range(4):
        for col in range(len(labels)):
            ax.text(col, row, f"{matrix[row, col]:.0f}", ha="center", va="center", fontsize=8,
                    color="white" if matrix[row, col] > im.norm.vmax * .55 else "#203747")
    ax.set(xticks=range(len(labels)), xticklabels=labels, yticks=range(4),
           yticklabels=["00–06", "06–12", "12–18", "18–24"],
           xlabel="Same glucose bins", ylabel="Clock time", title="C   Keep time of day")
    ax.tick_params(axis="x", rotation=40)
    fig.colorbar(im, ax=ax, label="Within-period readings (%)", shrink=.8)
    return save(fig, "02-representation")


def performance():
    style()
    metrics = pd.read_csv(ROOT / "results/metrics.csv").set_index("model").loc[list(MODELS)]
    people = pd.read_csv(ROOT / "results/participant_errors.csv")
    contrast = pd.read_csv(ROOT / "results/contrasts.csv")
    fig, axes = plt.subplots(2, 2, figsize=(10, 7.4), layout="constrained")
    ax = axes[0, 0]
    for i, (name, row) in enumerate(metrics.iterrows()):
        ax.errorbar(row.mae, i, xerr=[[row.mae-row.mae_low], [row.mae_high-row.mae]],
                    fmt="o", color=COLORS[i], capsize=3, ms=7)
    ax.set(yticks=range(5), yticklabels=["Mean baseline", "Summaries", "+ Overall histogram", "+ Four periods", "+ Two periods*"],
           xlabel="MAE (HbA1c percentage points)", title="A   Held-out estimation error")
    ax.invert_yaxis()
    ax.set_xlim(left=0)
    ax = axes[0, 1]
    part = people[people.model == "time6"]
    limits = [min(part.observed.min(), part.predicted.min())-.2,
              max(part.observed.max(), part.predicted.max())+.2]
    ax.plot(limits, limits, "--", color="#A5ADB3", lw=1)
    ax.scatter(part.observed, part.predicted, color=COLORS[3], s=32, edgecolor="white", linewidth=.6)
    ax.set(xlim=limits, ylim=limits, xlabel="Observed HbA1c (%)", ylabel="Mean held-out estimate (%)",
           title="B   Four-period model · each person")
    ax = axes[1, 0]
    errors = people.pivot(index="subject", columns="model", values="ae")
    gains = (errors["global"]-errors["time6"]).sort_values()
    ax.bar(range(len(gains)), gains, color=np.where(gains >= 0, COLORS[2], COLORS[3]), width=.85)
    ax.axhline(0, color="#52636E", lw=.8)
    ax.set(xlabel="Participants, ordered by error reduction", ylabel="MAE reduction (percentage points)",
           title="C   Four periods versus overall histogram", xticks=[])
    ax = axes[1, 1]
    selected = contrast[contrast.reference == "global"].set_index("candidate").loc[["time6", "time12"]]
    for i, (_, row) in enumerate(selected.iterrows()):
        ax.errorbar(row.mae_reduction, i, xerr=[[row.mae_reduction-row.low], [row.high-row.mae_reduction]],
                    fmt="o", color=COLORS[i+3], capsize=4, ms=8)
    ax.axvline(0, ls="--", lw=1, color="#A5ADB3")
    ax.set(yticks=[0, 1], yticklabels=["Four periods", "Two periods*"], ylim=(-.6, 1.6),
           xlabel="MAE reduction versus overall histogram", title="D   Prespecified time-window comparison")
    ax.invert_yaxis()
    return save(fig, "03-performance")
