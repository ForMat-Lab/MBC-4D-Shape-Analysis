import numpy as np
import pytest

from main import ROOT, analyze_sheet
from src.curvature import POINT_COORDS, analyze, fit_quadric, quadric


def test_fit_recovers_quadric():
    coeffs = np.array([4e-4, -1.5e-4, 2e-4, 3e-3, -2e-3, 0.4])
    w = quadric(coeffs, POINT_COORDS[:, 0], POINT_COORDS[:, 1])
    assert np.allclose(fit_quadric(w), coeffs)


def test_descriptors_of_known_surface():
    # z = 0.0005 x^2 - 0.0002 y^2 has k1 = 0.001 and k2 = -0.0004.
    w = quadric([5e-4, 0, -2e-4, 0, 0, 0], POINT_COORDS[:, 0], POINT_COORDS[:, 1])
    result = analyze(w)
    assert result["k1"] == pytest.approx(1e-3)
    assert result["k2"] == pytest.approx(-4e-4)
    assert result["H"] == pytest.approx(3e-4)
    assert result["K"] == pytest.approx(-4e-7)
    assert result["R1"] == pytest.approx(1000.0)
    assert result["A"] == pytest.approx(-2.5)
    assert result["mode"] == "Anticlastic"


@pytest.mark.parametrize("group, time_index, mode", [
    ("S1", 0, "Flat"),
    ("S2", 10, "Monoclastic"),
    ("S1", 30, "Synclastic"),
    ("S3", 30, "Anticlastic"),
])
def test_example_modes(group, time_index, mode):
    results = analyze_sheet(ROOT / "examples" / "example_displacement_data.xlsx", "Experiment")
    row = results[(results["group"] == group) & (results["time_index"] == time_index)].iloc[0]
    assert row["mode"] == mode


@pytest.mark.parametrize("group, time_index, r1, mode", [
    ("A", 79, 160.2, "Synclastic"),
    ("B", 79, 164.6, "Synclastic"),
    ("C", 39, 180.6, "Synclastic"),
    ("C", 79, 125.6, "Anticlastic"),
    ("C'", 79, 208.9, "Anticlastic"),
])
def test_manuscript_table_1(group, time_index, r1, mode):
    results = analyze_sheet(ROOT / "data" / "displacement_data.xlsx", "Experiment")
    row = results[(results["group"] == group) & (results["time_index"] == time_index)].iloc[0]
    assert round(row["R1"], 1) == r1
    assert row["mode"] == mode
