import argparse
import json
from pathlib import Path

import pandas as pd

from src.curvature import POINT_COLUMNS, analyze_displacements
from src.report import build_pdf_report, display_table

ROOT = Path(__file__).resolve().parent
DEFAULT_CONFIG = ROOT / "config.json"


def resolve_path(value):
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def load_config(config_path):
    with open(config_path, "r", encoding="utf-8") as file:
        return json.load(file)


def analyze_sheet(data_file, sheet_name, order=None):
    data = pd.read_excel(data_file, sheet_name=sheet_name).dropna(how="all")

    required = ["Sample_group", "Time_index", *POINT_COLUMNS]
    missing = [column for column in required if column not in data.columns]
    if missing:
        raise ValueError(f"{sheet_name} sheet is missing columns: {missing}")

    rows = []
    for _, row in data.iterrows():
        result = analyze_displacements(row[POINT_COLUMNS].to_numpy(dtype=float))
        rows.append({
            "Sample_group": str(row["Sample_group"]).strip(),
            "Time_index": int(row["Time_index"]),
            **result,
        })

    results = pd.DataFrame(rows)
    if results.empty:
        return results

    if order:
        rank = {group: i for i, group in enumerate(order)}
        results["_order"] = results["Sample_group"].map(rank).fillna(len(order))
        results = results.sort_values(["_order", "Time_index"]).drop(columns="_order")
    else:
        results = results.sort_values(["Sample_group", "Time_index"])

    return results.reset_index(drop=True)


def main():
    parser = argparse.ArgumentParser(description="Point-based quadric surface curvature analysis")
    parser.add_argument(
        "--config",
        default=str(DEFAULT_CONFIG),
        help="Path to a JSON configuration file (default: config.json)",
    )
    args = parser.parse_args()

    config_path = resolve_path(args.config)
    config = load_config(config_path)

    data_file = resolve_path(config["data_file"])
    results_dir = resolve_path(config.get("output_folder", "results"))
    report_file = results_dir / config.get("report_file", "curvature_analysis_report.pdf")

    experiment_sheet = config.get("experiment_sheet", "Experiment")
    simulation_sheet = config.get("simulation_sheet")
    experiment_order = config.get("experiment_order")
    simulation_order = config.get("simulation_order")
    sample_labels = config.get("sample_labels", {})

    if not data_file.exists():
        raise FileNotFoundError(f"Input workbook not found: {data_file}")

    results_dir.mkdir(parents=True, exist_ok=True)

    experiment = analyze_sheet(data_file, experiment_sheet, experiment_order)
    simulation = None
    if simulation_sheet:
        simulation = analyze_sheet(data_file, simulation_sheet, simulation_order)

    experiment_table = display_table(experiment, "Experiment", sample_labels)
    experiment_csv = results_dir / "experiment_curvature.csv"
    experiment_table.to_csv(experiment_csv, index=False, encoding="utf-8-sig")

    simulation_table = None
    simulation_csv = None
    if simulation is not None and not simulation.empty:
        simulation_table = display_table(simulation, "Simulation", sample_labels)
        simulation_csv = results_dir / "simulation_curvature.csv"
        simulation_table.to_csv(simulation_csv, index=False, encoding="utf-8-sig")

    build_pdf_report(
        report_file=report_file,
        experiment=experiment,
        simulation=simulation,
        experiment_table=experiment_table,
        simulation_table=simulation_table,
        experiment_order=experiment_order,
        simulation_order=simulation_order,
        sample_labels=sample_labels,
        experiment_name=config.get("experiment_name", "Surface Curvature Analysis"),
        experiment_date=config.get("date", ""),
    )

    print(f"Analysis: {config.get('experiment_name', 'Surface Curvature Analysis')}")
    print(f"Experiment: {len(experiment_table)} rows -> {experiment_csv}")
    if simulation_csv is not None:
        print(f"Simulation: {len(simulation_table)} rows -> {simulation_csv}")
    print(f"PDF report -> {report_file}")


if __name__ == "__main__":
    main()
