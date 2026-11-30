# MBC-4D-Shape-Analysis: Curvature Analysis of 4D-Printed Mycelium-Based Composites

## Overview

**MBC-4D-Shape-Analysis** contains the point-based surface curvature analysis from the article *4D printing of mycelium-based composites: quantifying shape-change via 3D-DIC* (Mohseni et al., 2026, Frontiers in Bioengineering and Biotechnology). It was developed jointly by the Form and Matter (ForMat) Lab at The Pennsylvania State University and the Cluster of Excellence livMatS at the University of Freiburg.

Flat mycelium-based composite (MBC) samples were robotically printed and left to deform freely while drying. Their shape change was measured with robotic 3D digital image correlation (3D-DIC). For one representative sample per group, the out-of-plane displacement W at nine tracking points (P0–P8) is fitted with a quadric surface at each timepoint. From the fitted surface the code calculates the principal curvatures, mean and Gaussian curvature, the radius of curvature in the dominant bending direction, the curvature anisotropy ratio, and the deformation mode (flat, monoclastic, synclastic or anticlastic).

Running the code on the included data reproduces Table 1 and Supplementary Table S2 of the article.

[![Experimental workflow](img/workflow.jpg)](img/workflow.jpg)

*Experimental workflow: (A) robotic extrusion-based printing, (B) mycelial growth and (C) shape-change quantification with robotic 3D-DIC during drying (Figure 2 of the article).*

---

## Table of Contents

- [Repository Structure](#repository-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
  - [Configuration](#configuration)
  - [Using Another Dataset](#using-another-dataset)
  - [Running the Tests](#running-the-tests)
- [Input Data](#input-data)
- [Method](#method)
- [Outputs](#outputs)
- [Development](#development)
- [Acknowledgments](#acknowledgments)
- [Citation](#citation)
- [License](#license)

---

## Repository Structure

```text
MBC-4D-Shape-Analysis/
├── data/
│   └── displacement_data.xlsx            # P0-P8 displacements of the representative samples
├── examples/
│   ├── README.md
│   ├── example_config.json
│   └── example_displacement_data.xlsx    # Synthetic data from known quadric surfaces
├── img/                                  # Figures used in this README
├── src/
│   ├── __init__.py
│   ├── curvature.py                      # Quadric fit and curvature descriptors
│   └── report.py                         # Result tables and PDF report
├── tests/
│   └── test_curvature.py
├── CITATION.cff
├── LICENSE
├── README.md
├── config.json
├── main.py
└── requirements.txt
```

---

## Requirements

- Python 3.9 or later
- NumPy, pandas, openpyxl and Matplotlib (versions in `requirements.txt`)

---

## Installation

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/ForMat-Lab/MBC-4D-Shape-Analysis.git
cd MBC-4D-Shape-Analysis
python -m venv .venv
```

Install the dependencies.

Windows:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

macOS/Linux:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```

---

## Usage

Run the analysis from the repository root:

```bash
python main.py
```

On Windows, use `.\.venv\Scripts\python.exe main.py` if the environment is not activated.

This reads `config.json`, analyzes both worksheets of `data/displacement_data.xlsx` and writes the results to `results/`.

### Configuration

All settings are read from a JSON file, so another dataset can be analyzed without changing the code. Relative paths are resolved from the repository root.

| Key | Description |
|---|---|
| `experiment_name` | Title shown in the PDF report |
| `date` | Optional date shown in the PDF report |
| `data_file` | Excel workbook with the displacement data |
| `experiment_sheet` | Worksheet with the measured data (default `Experiment`) |
| `simulation_sheet` | Worksheet with FE results, or `null` if there are none |
| `output_folder` | Folder for the CSV files and the report (default `results`) |
| `report_file` | File name of the PDF report |
| `experiment_order` | Order in which the experimental groups are listed |
| `simulation_order` | Order in which the simulation groups are listed |
| `sample_labels` | Optional sample ID for each experimental group |

Configuration used for the article:

```json
{
  "experiment_name": "MBC Representative Sample Curvature Analysis",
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

### Using Another Dataset

1. Prepare a workbook with the columns described in [Input Data](#input-data).
2. Copy `config.json`, set `data_file` to the new workbook and adjust the sheet names, output folder and group order.
3. Run the analysis with the new configuration:

```bash
python main.py --config path/to/config.json
```

The synthetic dataset in `examples/` covers all four deformation modes and can be used to check the setup:

```bash
python main.py --config examples/example_config.json
```

If the tracking points are placed differently, change `POINT_COORDS` in `src/curvature.py`.

### Running the Tests

```bash
python -m pip install pytest
python -m pytest
```

The tests check the fit against known surfaces and compare the manuscript data with values reported in Table 1.

---

## Input Data

Each worksheet has one row per sample and timepoint:

| Column | Description |
|---|---|
| `Sample_group` | Sample group, e.g. `A` or `A'` |
| `Time_index` | Image index in the 3D-DIC series |
| `P0`–`P8` | Out-of-plane displacement W at each tracking point (mm) |

The nine points form a 3 × 3 grid with 60 mm spacing centered on the 130 × 130 mm sample. The coordinates in `src/curvature.py` follow Figure 5A of the article, with P0 at (−60, −60) mm and P8 at (60, 60) mm.

[![Tracking points and deformation modes](img/tracking_points.jpg)](img/tracking_points.jpg)

*(A) Tracking points P0–P8 on a printed sample. (B) Deformation modes classified by Gaussian curvature K: anticlastic (K < 0), monoclastic (K = 0) and synclastic (K > 0) (Figure 5 of the article).*

`data/displacement_data.xlsx` contains two worksheets:

- **Experiment**: the six representative samples at T0, T10, T20, T30, T39, T40 and T79. Stereo images were taken every 10 min, so T10 is 100 min after the first measurement and T39 is 390 min. T40 and T79 were recorded after a 12 h break, at 1110 and 1500 min.
- **Simulation**: the final state of FE simulations I–III (groups A′, A and C′), evaluated at the same nine points.

| Group | Print bead direction | Paper carrier layer |
|---|---|---|
| A | Unidirectional | Yes |
| B | Bidirectional | Yes |
| C | 90° layer orientation | Yes |
| A′ | Unidirectional | No |
| B′ | Bidirectional | No |
| C′ | 90° layer orientation | No |

In the workbook and in `config.json`, the prime is written as an apostrophe (`A'`).

---

## Method

At each timepoint, the nine displacements are fitted by least squares to

```math
z(x, y) = ax^2 + bxy + cy^2 + dx + ey + f
```

where a, b and c describe the curvature of the surface and d, e and f its tilt and offset. The principal curvatures k₁ and k₂ are the eigenvalues of

```math
C = \begin{bmatrix} 2a & b \\ b & 2c \end{bmatrix}
```

with k₁ taken as the one with the larger magnitude. The remaining descriptors are

```math
H = \frac{k_1 + k_2}{2}, \qquad K = k_1 k_2, \qquad R_1 = \frac{1}{k_1}, \qquad A = \frac{k_1}{k_2}
```

A surface is flat when both principal curvatures are zero, monoclastic when one of them is zero, synclastic when K > 0 and anticlastic when K < 0. Curvatures are given in mm⁻¹, K in mm⁻² and R₁ in mm. The equation numbers in `src/curvature.py` refer to Section 2.6 of the article.

---

## Outputs

Each run writes the following files to the output folder:

| File | Content |
|---|---|
| `experiment_curvature.csv` | Full-precision results: k1, k2, H, K, R1, A, mode, quadric coefficients a–f and principal directions |
| `experiment_table.csv` | The same results rounded and formatted as in Table 1 |
| `simulation_curvature.csv` | Full-precision results for the FE simulations |
| `simulation_table.csv` | FE results formatted as in Supplementary Table S2 |
| `curvature_analysis_report.pdf` | One page per sample with the results and the reconstructed surface at each timepoint, followed by the FE results |

The simulation files are written only when `simulation_sheet` is set.

[![Example report page](img/report_example.png)](img/report_example.png)

*Report page for sample C2 (group C). The surface is synclastic during the first drying period and anticlastic after the 12 h break.*

---

## Development

This software was developed jointly by the Form and Matter (ForMat) Lab at The Pennsylvania State University and the Cluster of Excellence livMatS at the University of Freiburg, as part of the collaborative research presented in the article.

- **Authors:** Alale Mohseni, Dennis Dombrovskij, Vincent Schmidt-Kittler, Lukas Wiese, Max D. Mylo, Benay Gürsoy
- **Maintainer:** Alale Mohseni
- **Institutions:**
  - Form and Matter (ForMat) Lab, Department of Architecture, The Pennsylvania State University, USA
  - Cluster of Excellence livMatS and Department of Microsystems Engineering, University of Freiburg, Germany
- **Year:** 2026

---

## Acknowledgments

We would like to acknowledge the support of the Convergence Center for Living Multifunctional Material Systems (LiMC2) and the Cluster of Excellence Living, Adaptive and Energy-autonomous Materials Systems (livMatS) through the Living Multifunctional Materials Collaborative Research Seed Grant Program. The Penn State team acknowledges the use of the facilities at the Mushroom Research Center, Penn State University, during the course of this research.

---

## Citation

If you use this code, please cite the article ([doi:10.3389/fbioe.2026.1973896](https://doi.org/10.3389/fbioe.2026.1973896)):

```bib
@article{mohseni2026mbc,
  title   = {{4D} printing of mycelium-based composites: quantifying shape-change via {3D-DIC}},
  author  = {Mohseni, Alale and Dombrovskij, Dennis and Schmidt-Kittler, Vincent and Wiese, Lukas and Mylo, Max D. and G{\"u}rsoy, Benay},
  journal = {Frontiers in Bioengineering and Biotechnology},
  volume  = {14},
  pages   = {1973896},
  year    = {2026},
  doi     = {10.3389/fbioe.2026.1973896}
}
```

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
