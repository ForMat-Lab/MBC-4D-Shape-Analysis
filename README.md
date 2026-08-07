# MBC 4D Shape Analysis

## Overview

This repository contains the point-based surface reconstruction and curvature analysis used for the representative-sample analysis in the manuscript *4D Printing of Mycelium-Based Composites: Quantifying Shape-Change via 3D-DIC*.

Nine out-of-plane displacement values (P0-P8) are fitted to a quadric surface. The fitted geometry is used to calculate the two principal curvatures, mean curvature, Gaussian curvature, dominant radius of curvature, curvature anisotropy, and deformation mode.

---

## Table of Contents

- [Repository Structure](#repository-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Using Another Dataset](#using-another-dataset)
- [Input Data](#input-data)
- [Analysis](#analysis)
- [Generated Outputs](#generated-outputs)

---

## Repository Structure

```text
MBC-4D-Shape-Analysis/
├── data/
│   └── displacement_data.xlsx
├── examples/
│   ├── example_config.json
│   └── example_displacement_data.xlsx
├── img/
├── src/
│   ├── __init__.py
│   ├── curvature.py
│   └── report.py
├── .gitignore
├── config.json
├── main.py
├── README.md
└── requirements.txt
```

`main.py` is the only script that needs to be run. The numerical method is in `src/curvature.py`, and result/PDF generation is in `src/report.py`.

---

## Requirements

- Python 3.9 or later
- NumPy
- pandas
- openpyxl
- Matplotlib

---

## Installation

Create a local virtual environment and install the required packages.

Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The `.venv` folder is created locally and is not stored in the repository.

---

## Configuration

`config.json` defines the dataset and output settings without requiring edits to the Python code.

```json
{
  "experiment_name": "MBC Representative Sample Curvature Analysis",
  "date": "",
  "data_file": "data/displacement_data.xlsx",
  "experiment_sheet": "Experiment",
  "simulation_sheet": "Simulation",
  "output_folder": "results",
  "report_file": "curvature_analysis_report.pdf",
  "experiment_order": ["A", "B", "C", "A'", "B'", "C'"],
  "simulation_order": ["A'", "A", "C'"],
  "sample_labels": {
    "A": "A3",
    "B": "B3",
    "C": "C2",
    "A'": "A′2",
    "B'": "B′1",
    "C'": "C′2"
  }
}
```

The `simulation_sheet` can be set to `null` when a dataset contains experimental data only.

---

## Usage

Run the manuscript dataset with the default configuration:

```bash
python main.py
```

On Windows with the local virtual environment:

```powershell
.\.venv\Scripts\python.exe main.py
```

---

## Using Another Dataset

Another dataset can be analyzed without changing the source code, provided that it uses the same P0-P8 tracking-point layout and required columns.

1. Add the workbook to the repository or provide an absolute path.
2. Create a JSON configuration that names the workbook, worksheet(s), output folder, group order, and optional display labels.
3. Run:

```bash
python main.py --config path/to/config.json
```

A complete synthetic example is included:

```bash
python main.py --config examples/example_config.json
```

The example data are generated from known quadric surfaces and are included only to demonstrate the workflow. They are not experimental measurements.

---

## Input Data

Each worksheet uses the same columns:

| Column | Description |
|---|---|
| `Sample_group` | Sample or simulation group |
| `Time_index` | Measurement time index |
| `P0`-`P8` | Out-of-plane displacement W in mm |

The nine points occupy an approximately 120 x 120 mm grid centered on the 130 x 130 mm sample. A different dataset should use the same coordinates unless `src/curvature.py` is intentionally modified.

---

## Analysis

At each timepoint, the nine displacement values are fitted by least squares to

```text
z(x,y) = ax^2 + bxy + cy^2 + dx + ey + f
```

The quadratic coefficients are used to obtain the two principal curvatures `k1` and `k2`. The analysis then calculates:

```text
H  = (k1 + k2) / 2
K  = k1 * k2
R1 = 1 / k1
A  = k1 / k2
```

The surface is classified as flat, monoclastic, synclastic, or anticlastic from the principal curvatures and the sign of Gaussian curvature.

---

## Generated Outputs

Running `main.py` creates the configured output folder containing:

```text
experiment_curvature.csv
simulation_curvature.csv
curvature_analysis_report.pdf
```

The simulation CSV is omitted when no simulation worksheet is configured.

In the PDF, experimental pages are titled only with the sample identifier, such as `A3`. Simulation pages use the form `A (simulation)`. Each result row includes its corresponding reconstructed surface and labeled principal curvature directions.
