import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

from .curvature import POINT_COORDS, ZERO_TOL, quadric

MAGENTA = "#D92E7F"
PINK = "#F4B6D2"
BLUE = "#1F5AA6"
LIGHT_BLUE = "#BDD6EA"
ORANGE = "#F28C28"
DARK = "#2D2D2D"
GRAY = "#777777"
LIGHT_GRAY = "#E4E4E4"

PAGE_SIZE = (11.69, 8.27)
ROWS_PER_PAGE = 7
HALF_WIDTH = 65.0
Z_EXAGGERATION = 3.0
SURFACE_SIZE = 1.7

TABLE_COLUMNS = [
    "Sample", "T", "k₁ (mm⁻¹)", "k₂ (mm⁻¹)", "H (mm⁻¹)", "K (mm⁻²)",
    "R₁ (mm)", "A = k₁/k₂", "Mode",
]
HEADER_LABELS = [
    "Sample", "T", "$k_1$\n(mm$^{-1}$)", "$k_2$\n(mm$^{-1}$)", "$H$\n(mm$^{-1}$)",
    "$K$\n(mm$^{-2}$)", "$R_1$\n(mm)", "$A = k_1/k_2$", "Mode", "Reconstructed surface",
]
COLUMN_X = [0.070, 0.125, 0.190, 0.255, 0.320, 0.392, 0.465, 0.540, 0.620, 0.815]


def format_sig(value, digits=2):
    """Round to a number of significant digits, as reported in Table 1."""
    if np.isinf(value):
        return "∞"
    if abs(value) <= ZERO_TOL:
        return "0"
    decimals = digits - math.floor(math.log10(abs(value))) - 1
    return f"{value:.{max(decimals, 0)}f}"


def prime(label):
    return str(label).replace("'", "′")


def format_table(results):
    """Return the results as display strings with the columns of Table 1."""
    rows = []
    for _, row in results.iterrows():
        rows.append([
            prime(row["sample"]),
            row["time"],
            format_sig(row["k1"]),
            format_sig(row["k2"]),
            format_sig(row["H"]),
            format_sig(row["K"]),
            "∞" if np.isinf(row["R1"]) else f"{row['R1']:.1f}",
            "∞" if np.isinf(row["A"]) else f"{row['A']:.2f}",
            row["mode"],
        ])
    return pd.DataFrame(rows, columns=TABLE_COLUMNS)


def z_limits(results):
    grid = np.linspace(-60, 60, 25)
    X, Y = np.meshgrid(grid, grid)
    values = []
    for _, row in results.iterrows():
        Z = quadric(row[list("abcdef")].to_numpy(dtype=float), X, Y)
        values += [Z.min(), Z.max()]
    low, high = min(values), max(values)
    pad = 0.05 * max(high - low, 1.0)
    return low - pad, high + pad


def draw_surface(ax, row, zlim):
    coeffs = row[list("abcdef")].to_numpy(dtype=float)
    grid = np.linspace(-60, 60, 25)
    X, Y = np.meshgrid(grid, grid)
    Z = quadric(coeffs, X, Y)

    ax.plot_surface(X, Y, Z, color=PINK, alpha=0.5, linewidth=0, shade=False)
    ax.plot_wireframe(X, Y, Z, rstride=4, cstride=4, color=LIGHT_BLUE, linewidth=0.35)
    for edge in (np.s_[0, :], np.s_[-1, :], np.s_[:, 0], np.s_[:, -1]):
        ax.plot(X[edge], Y[edge], Z[edge], color=MAGENTA, linewidth=1.1)

    px, py = POINT_COORDS[:, 0], POINT_COORDS[:, 1]
    ax.scatter(px, py, quadric(coeffs, px, py), s=8, color=ORANGE, depthshade=False)

    t = np.linspace(-55, 55, 60)
    for key, color, label in (("v1", BLUE, "$k_1$"), ("v2", MAGENTA, "$k_2$")):
        vx, vy = row[f"{key}x"], row[f"{key}y"]
        cx, cy = t * vx, t * vy
        cz = quadric(coeffs, cx, cy)
        ax.plot(cx, cy, cz, color=color, linewidth=1.4)
        ax.text(cx[-6], cy[-6], cz[-6], label, color=color, fontsize=7, weight="bold")

    ax.set_xlim(-HALF_WIDTH, HALF_WIDTH)
    ax.set_ylim(HALF_WIDTH, -HALF_WIDTH)
    ax.set_zlim(*zlim)
    height = Z_EXAGGERATION * (zlim[1] - zlim[0]) / (2 * HALF_WIDTH)
    ax.set_box_aspect((1, 1, height), zoom=1.15)
    ax.set_facecolor("none")
    ax.view_init(elev=24, azim=-58)
    ax.set_axis_off()


def table_page(pdf, title, subtitle, results, zlim):
    table = format_table(results)
    fig = plt.figure(figsize=PAGE_SIZE)

    fig.text(0.045, 0.945, title, fontsize=17, weight="bold", color=DARK)
    if subtitle:
        fig.text(0.045, 0.912, subtitle, fontsize=8.5, color=GRAY)
    fig.add_artist(plt.Line2D([0.045, 0.955], [0.895, 0.895], color=BLUE, linewidth=0.8))

    header_y = 0.862
    for x, label in zip(COLUMN_X, HEADER_LABELS):
        fig.text(x, header_y, label, fontsize=7.5, weight="bold", ha="center", va="center", color=DARK)
    fig.add_artist(plt.Line2D([0.045, 0.955], [0.832, 0.832], color=BLUE, linewidth=0.9))

    top, bottom = 0.832, 0.085
    row_h = (top - bottom) / ROWS_PER_PAGE
    for i, ((_, row), (_, text)) in enumerate(zip(results.iterrows(), table.iterrows())):
        y = top - (i + 0.5) * row_h
        for x, value in zip(COLUMN_X, text):
            fig.text(x, y, value, fontsize=7.5, ha="center", va="center", color=DARK)

        w, h = SURFACE_SIZE / PAGE_SIZE[0], SURFACE_SIZE / PAGE_SIZE[1]
        ax = fig.add_axes([COLUMN_X[-1] - w / 2, y - h / 2, w, h], projection="3d")
        draw_surface(ax, row, zlim)
        fig.add_artist(plt.Line2D([0.045, 0.955], [top - (i + 1) * row_h] * 2, color=LIGHT_GRAY, linewidth=0.6))

    fig.text(
        0.045, 0.045,
        "Blue: $k_1$ direction.  Magenta: $k_2$ direction.  Orange: P0–P8.  "
        f"Vertical scale exaggerated {Z_EXAGGERATION:g}×.",
        fontsize=7.5, color=GRAY,
    )
    pdf.savefig(fig)
    plt.close(fig)


def build_report(path, experiment, simulation=None, title="", date=""):
    """Write the PDF report: one page per experimental sample, then the FE results."""
    path = Path(path)
    subtitle = " · ".join(part for part in (title, date) if part)

    with PdfPages(path) as pdf:
        info = pdf.infodict()
        info["Title"] = title or "Surface curvature analysis"
        info["Subject"] = "Point-based quadric surface curvature analysis"

        zlim = z_limits(experiment)
        for sample, rows in experiment.groupby("sample", sort=False):
            for start in range(0, len(rows), ROWS_PER_PAGE):
                table_page(pdf, prime(sample), subtitle, rows.iloc[start:start + ROWS_PER_PAGE], zlim)

        if simulation is not None and not simulation.empty:
            zlim = z_limits(simulation)
            for start in range(0, len(simulation), ROWS_PER_PAGE):
                table_page(pdf, "FE simulation", subtitle, simulation.iloc[start:start + ROWS_PER_PAGE], zlim)
