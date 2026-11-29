from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def settings():
    import yaml

    return yaml.safe_load((ROOT / "config/analysis.yaml").read_text())


def directory(name):
    path = ROOT / name
    path.mkdir(parents=True, exist_ok=True)
    return path


MODELS = {
    "mean": "Training mean",
    "summary": "CGM summaries",
    "global": "+ Overall distribution",
    "time6": "+ Four time periods",
    "time12": "+ Two time periods",
}
