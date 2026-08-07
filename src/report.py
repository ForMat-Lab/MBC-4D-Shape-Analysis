import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd

from .curvature import K_TOL, POINT_COORDS, evaluate_direction_curve, evaluate_surface

# Visual language adapted to the reconstruction graphics in the manuscript.
MAGENTA = "#D92E7F"
PINK = "#F4B6D2"
BLUE = "#1F5AA6"
LIGHT_BLUE = "#BDD6EA"
ORANGE = "#F28C28"
DARK = "#2D2D2D"
GRAY = "#777777"
LIGHT_GRAY = "#ECECEC"

def format_sig(value, digits=2):
    if abs(value) <= K_TOL:
        return "0"
    decimals = digits - math.floor(math.log10(abs(value))) - 1
    return f"{value:.{max(decimals, 0)}f}"


def paper_sample_label(group, sheet_name, sample_labels=None):
    sample_labels = sample_labels or {}
    if sheet_name == "Experiment":
        return sample_labels.get(group, group).replace("'", "′")
    return group.replace("'", "′")


def display_table(results, sheet_name, sample_labels=None):
    rows = []
    for _, row in results.iterrows():
        rows.append({
            "Sample": paper_sample_label(row["Sample_group"], sheet_name, sample_labels),
            "T": f"T{int(row['Time_index'])}" if sheet_name == "Experiment" else "FE final",
            "k₁ (mm⁻¹)": format_sig(row["k1"]),
            "k₂ (mm⁻¹)": format_sig(row["k2"]),
            "H (mm⁻¹)": format_sig(row["H"]),
            "K (mm⁻²)": format_sig(row["K"]),
            "R₁ (mm)": "∞" if np.isinf(row["R1"]) else f"{row['R1']:.1f}",
            "A = k₁/k₂": "∞" if np.isinf(row["A"]) else f"{row['A']:.2f}",
            "Mode": row["Mode"],
        })
    return pd.DataFrame(rows)


def _clean_3d_axis(ax):
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([])
    ax.grid(False)
    ax.set_axis_off()


def draw_reconstructed_surface(ax, row, z_scale=3.0, label_curvatures=True, z_limits=None):
    coeffs = row[["a", "b", "c", "d", "e", "f"]].to_numpy(dtype=float)
    grid = np.linspace(-60, 60, 29)
    X, Y = np.meshgrid(grid, grid)
    Z = evaluate_surface(coeffs, X, Y, z_scale=z_scale)

    ax.plot_surface(
        X, Y, Z,
        rstride=2,
        cstride=2,
        color=PINK,
        alpha=0.52,
        linewidth=0,
        antialiased=True,
        shade=False,
    )
    ax.plot_wireframe(X, Y, Z, rstride=4, cstride=4, color=LIGHT_BLUE, linewidth=0.35)
    ax.plot(X[0, :], Y[0, :], Z[0, :], color=MAGENTA, linewidth=1.15)
    ax.plot(X[-1, :], Y[-1, :], Z[-1, :], color=MAGENTA, linewidth=1.15)
    ax.plot(X[:, 0], Y[:, 0], Z[:, 0], color=MAGENTA, linewidth=1.15)
    ax.plot(X[:, -1], Y[:, -1], Z[:, -1], color=MAGENTA, linewidth=1.15)

    # Plot the nine measured P0-P8 locations on the fitted surface.
    px = POINT_COORDS[:, 0]
    py = POINT_COORDS[:, 1]
    pz = evaluate_surface(coeffs, px, py, z_scale=z_scale)
    ax.scatter(px, py, pz, s=7, color=ORANGE, depthshade=False)

    # Principal curvature directions through the sample center.
    v1 = np.array([row["v1x"], row["v1y"]], dtype=float)
    v2 = np.array([row["v2x"], row["v2y"]], dtype=float)
    x1, y1, z1 = evaluate_direction_curve(coeffs, v1, z_scale=z_scale)
    x2, y2, z2 = evaluate_direction_curve(coeffs, v2, z_scale=z_scale)
    ax.plot(x1, y1, z1, color=BLUE, linewidth=1.5)
    ax.plot(x2, y2, z2, color=MAGENTA, linewidth=1.35)

    if label_curvatures:
        ax.text(x1[-8], y1[-8], z1[-8], r"$k_1$", color=BLUE, fontsize=6.5, weight="bold")
        ax.text(x2[-8], y2[-8], z2[-8], r"$k_2$", color=MAGENTA, fontsize=6.5, weight="bold")

    ax.set_xlim(-65, 65)
    ax.set_ylim(-65, 65)
    if z_limits is not None:
        ax.set_zlim(*z_limits)
    ax.view_init(elev=24, azim=-58)
    try:
        ax.set_box_aspect((1, 1, 0.55))
    except Exception:
        pass
    _clean_3d_axis(ax)



def surface_z_limits(results, z_scale=3.0):
    grid = np.linspace(-60, 60, 29)
    X, Y = np.meshgrid(grid, grid)
    values = []
    for _, row in results.iterrows():
        coeffs = row[["a", "b", "c", "d", "e", "f"]].to_numpy(dtype=float)
        Z = evaluate_surface(coeffs, X, Y, z_scale=z_scale)
        values.extend([float(np.nanmin(Z)), float(np.nanmax(Z))])
    if not values:
        return None
    zmin, zmax = min(values), max(values)
    span = max(zmax - zmin, 1.0)
    pad = 0.06 * span
    return zmin - pad, zmax + pad

def _page_header(fig, title, subtitle=None):
    fig.text(0.045, 0.957, title, fontsize=16.5, weight="bold", color=DARK)
    if subtitle:
        fig.text(0.045, 0.925, subtitle, fontsize=8.5, color=GRAY)
    fig.add_artist(plt.Line2D([0.045, 0.955], [0.905, 0.905], transform=fig.transFigure, color=BLUE, linewidth=0.8))


def _draw_table_header(fig, col_x, y):
    headers = [
        ("Sample", "center"), ("T", "center"), ("$k_1$\n(mm$^{-1}$)", "center"),
        ("$k_2$\n(mm$^{-1}$)", "center"), ("H\n(mm$^{-1}$)", "center"),
        ("K\n(mm$^{-2}$)", "center"), ("$R_1$\n(mm)", "center"),
        ("$A=k_1/k_2$", "center"), ("Mode", "center"), ("Reconstructed surface", "center"),
    ]
    for x, (text, align) in zip(col_x, headers):
        fig.text(x, y, text, fontsize=7.2, weight="bold", ha=align, va="center", color=DARK)
    fig.add_artist(plt.Line2D([0.045, 0.955], [y - 0.018, y - 0.018], transform=fig.transFigure, color=BLUE, linewidth=0.9))


def _draw_row_text(fig, row_display, col_x, y):
    values = [
        row_display["Sample"], row_display["T"], row_display["k₁ (mm⁻¹)"], row_display["k₂ (mm⁻¹)"],
        row_display["H (mm⁻¹)"], row_display["K (mm⁻²)"], row_display["R₁ (mm)"],
        row_display["A = k₁/k₂"], row_display["Mode"],
    ]
    for x, value in zip(col_x[:-1], values):
        fig.text(x, y, str(value), fontsize=6.8, ha="center", va="center", color=DARK)


def add_experiment_sample_page(pdf, numerical_group, display_group, sample_label, z_limits):
    fig = plt.figure(figsize=(11.69, 8.27))
    _page_header(fig, sample_label)

    col_x = [0.075, 0.125, 0.184, 0.246, 0.306, 0.374, 0.447, 0.525, 0.620, 0.812]
    _draw_table_header(fig, col_x, 0.875)

    n = len(numerical_group)
    top = 0.825
    bottom = 0.075
    row_h = (top - bottom) / n

    for i, ((_, num_row), (_, disp_row)) in enumerate(zip(numerical_group.iterrows(), display_group.iterrows())):
        y_center = top - (i + 0.5) * row_h
        y_line = top - (i + 1) * row_h

        _draw_row_text(fig, disp_row, col_x, y_center)

        ax = fig.add_axes([0.685, y_center - row_h * 0.44, 0.255, row_h * 0.88], projection="3d")
        draw_reconstructed_surface(ax, num_row, z_scale=3.0, label_curvatures=True, z_limits=z_limits)

        fig.add_artist(plt.Line2D([0.045, 0.955], [y_line, y_line], transform=fig.transFigure, color=LIGHT_GRAY, linewidth=0.55))

    fig.text(0.045, 0.032, r"Blue curve: $k_1$ direction. Magenta curve: $k_2$ direction. Orange points: P0-P8.", fontsize=7.6, color=GRAY)
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def add_simulation_sample_page(pdf, numerical_group, display_group, sample_label, z_limits):
    fig = plt.figure(figsize=(11.69, 8.27))
    _page_header(fig, f"{sample_label} (simulation)")

    col_x = [0.075, 0.135, 0.197, 0.259, 0.321, 0.389, 0.462, 0.540, 0.635, 0.820]
    _draw_table_header(fig, col_x, 0.78)

    num_row = numerical_group.iloc[0]
    disp_row = display_group.iloc[0]
    y_center = 0.53
    _draw_row_text(fig, disp_row, col_x, y_center)

    ax = fig.add_axes([0.665, 0.35, 0.29, 0.35], projection="3d")
    draw_reconstructed_surface(ax, num_row, z_scale=3.0, label_curvatures=True, z_limits=z_limits)

    fig.add_artist(plt.Line2D([0.045, 0.955], [0.36, 0.36], transform=fig.transFigure, color=LIGHT_GRAY, linewidth=0.55))
    fig.text(0.045, 0.13, r"Blue curve: $k_1$ direction. Magenta curve: $k_2$ direction. Orange points: P0-P8.", fontsize=7.6, color=GRAY)
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def build_pdf_report(
    report_file,
    experiment,
    simulation,
    experiment_table,
    simulation_table,
    experiment_order=None,
    simulation_order=None,
    sample_labels=None,
    experiment_name="Surface Curvature Analysis",
    experiment_date="",
):
    report_file = Path(report_file)
    sample_labels = sample_labels or {}

    experiment_z_limits = surface_z_limits(experiment, z_scale=3.0)
    simulation_z_limits = None if simulation is None or simulation.empty else surface_z_limits(simulation, z_scale=3.0)

    if experiment_order is None:
        experiment_order = list(dict.fromkeys(experiment["Sample_group"].tolist()))
    if simulation is not None and simulation_order is None:
        simulation_order = list(dict.fromkeys(simulation["Sample_group"].tolist()))

    with PdfPages(report_file) as pdf:
        metadata = pdf.infodict()
        metadata["Title"] = experiment_name
        if experiment_date:
            metadata["Subject"] = f"Surface curvature analysis - {experiment_date}"

        for group in experiment_order:
            numerical_group = experiment[experiment["Sample_group"] == group].reset_index(drop=True)
            sample_label = paper_sample_label(group, "Experiment", sample_labels)
            display_group = experiment_table[experiment_table["Sample"] == sample_label].reset_index(drop=True)
            if numerical_group.empty:
                continue
            add_experiment_sample_page(pdf, numerical_group, display_group, sample_label, experiment_z_limits)

        if simulation is not None and simulation_table is not None and not simulation.empty:
            for group in simulation_order:
                numerical_group = simulation[simulation["Sample_group"] == group].reset_index(drop=True)
                sample_label = paper_sample_label(group, "Simulation", sample_labels)
                display_group = simulation_table[simulation_table["Sample"] == sample_label].reset_index(drop=True)
                if numerical_group.empty:
                    continue
                add_simulation_sample_page(pdf, numerical_group, display_group, sample_label, simulation_z_limits)
