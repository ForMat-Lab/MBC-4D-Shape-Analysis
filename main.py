import argparse
import json
from pathlib import Path

import pandas as pd

from src.curvature import POINT_COLUMNS, analyze
from src.report import build_report, format_table

ROOT = Path(__file__).resolve().parent

OUTPUT_COLUMNS = [
    "sample", "group", "time_index", "k1", "k2", "H", "K", "R1", "A", "mode",
    "a", "b", "c", "d", "e", "f", "v1x", "v1y", "v2x", "v2y",
]


def resolve(path):
    path = Path(path)
    return path if path.is_absolute() else ROOT / path


def load_config(path):
    with open(path, encoding="utf-8") as file:
        config = json.load(file)
    if "data_file" not in config:
        raise KeyError(f"'data_file' is not set in {path}")
    return config


def analyze_sheet(workbook, sheet, order=None, labels=None, time_label=None):
    """Fit every row of a worksheet and return one row of results per timepoint."""
    data = pd.read_excel(workbook, sheet_name=sheet).dropna(how="all")

    missing = [c for c in ("Sample_group", "Time_index", *POINT_COLUMNS) if c not in data.columns]
    if missing:
        raise ValueError(f"sheet '{sheet}' is missing columns: {', '.join(missing)}")
    if data.empty:
        raise ValueError(f"sheet '{sheet}' contains no data")

    labels = labels or {}
    rows = []
    for _, row in data.iterrows():
        group = str(row["Sample_group"]).strip()
        index = int(row["Time_index"])
        rows.append({
            "sample": labels.get(group, group),
            "group": group,
            "time_index": index,
            "time": time_label or f"T{index}",
            **analyze(row[POINT_COLUMNS].to_numpy(dtype=float)),
        })
    results = pd.DataFrame(rows)

    order = order or sorted(results["group"].unique())
    rank = {group: i for i, group in enumerate(order)}
    results["_rank"] = results["group"].map(rank).fillna(len(order))
    results = results.sort_values(["_rank", "time_index"], kind="stable").drop(columns="_rank")
    return results.reset_index(drop=True)


def save_tables(results, folder, name):
    results[OUTPUT_COLUMNS].to_csv(folder / f"{name}_curvature.csv", index=False, encoding="utf-8-sig")
    format_table(results).to_csv(folder / f"{name}_table.csv", index=False, encoding="utf-8-sig")


def main():
    parser = argparse.ArgumentParser(description="Point-based quadric surface curvature analysis.")
    parser.add_argument("--config", default="config.json", help="JSON configuration file (default: config.json)")
    args = parser.parse_args()

    config = load_config(resolve(args.config))
    workbook = resolve(config["data_file"])
    output = resolve(config.get("output_folder", "results"))
    report = output / config.get("report_file", "curvature_analysis_report.pdf")

    if not workbook.exists():
        raise FileNotFoundError(f"input workbook not found: {workbook}")
    output.mkdir(parents=True, exist_ok=True)

    experiment = analyze_sheet(
        workbook,
        config.get("experiment_sheet", "Experiment"),
        order=config.get("experiment_order"),
        labels=config.get("sample_labels"),
    )
    save_tables(experiment, output, "experiment")
    print(f"Experiment: {len(experiment)} timepoints, {experiment['sample'].nunique()} samples")

    simulation = None
    if config.get("simulation_sheet"):
        simulation = analyze_sheet(
            workbook,
            config["simulation_sheet"],
            order=config.get("simulation_order"),
            time_label="FE final",
        )
        save_tables(simulation, output, "simulation")
        print(f"Simulation: {len(simulation)} results")

    build_report(
        report,
        experiment,
        simulation,
        title=config.get("experiment_name", ""),
        date=config.get("date", ""),
    )
    print(f"Results written to {output}")


if __name__ == "__main__":
    main()
