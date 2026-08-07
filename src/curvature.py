"""Quadric surface reconstruction and curvature calculation.

This module contains the numerical method supporting the point-based surface
curvature analysis. It intentionally contains no file I/O and no PDF code so
that the mathematical workflow can be read and reused independently.
"""

import numpy as np

POINT_COLUMNS = [f"P{i}" for i in range(9)]
K_TOL = 1e-9

# P0-P8 form a 120 x 120 mm grid centered on the 130 x 130 mm sample.
POINT_COORDS = np.array([
    [-60.0,  60.0], [0.0,  60.0], [60.0,  60.0],
    [-60.0,   0.0], [0.0,   0.0], [60.0,   0.0],
    [-60.0, -60.0], [0.0, -60.0], [60.0, -60.0],
])

# For z(x,y) = ax^2 + bxy + cy^2 + dx + ey + f, each point contributes
# one row [x^2, xy, y^2, x, y, 1] to the 9 x 6 design matrix M.
x = POINT_COORDS[:, 0]
y = POINT_COORDS[:, 1]
DESIGN_MATRIX = np.column_stack((x**2, x*y, y**2, x, y, np.ones_like(x)))


def fit_quadric(displacements):
    """Fit the nine W displacements to a quadric surface by least squares.

    Returns the coefficients [a, b, c, d, e, f] of

        z(x,y) = ax^2 + bxy + cy^2 + dx + ey + f.
    """
    z = np.asarray(displacements, dtype=float)
    if z.shape != (9,):
        raise ValueError("Each row must contain exactly nine P0-P8 values.")
    coefficients, *_ = np.linalg.lstsq(DESIGN_MATRIX, z, rcond=None)
    return coefficients


def principal_curvatures(coefficients):
    """Return k1, k2 and their in-plane principal directions.

    Following the manuscript formulation, the quadratic coefficients define

        C = [[2a, b],
             [ b, 2c]].

    The eigenvalues of C are used as the two principal curvatures. k1 is the
    curvature with the larger absolute magnitude. The associated normalized
    eigenvectors are returned for plotting the k1 and k2 directions.
    """
    a, b, c = coefficients[:3]
    C = np.array([[2.0 * a, b], [b, 2.0 * c]])
    values, vectors = np.linalg.eigh(C)

    order = np.argsort(np.abs(values))[::-1]
    k1, k2 = values[order]
    v1 = vectors[:, order[0]]
    v2 = vectors[:, order[1]]
    return float(k1), float(k2), v1, v2


def classify_mode(k1, k2):
    """Classify the surface from the two principal curvatures."""
    k1_zero = abs(k1) <= K_TOL
    k2_zero = abs(k2) <= K_TOL

    if k1_zero and k2_zero:
        return "Flat"
    if k1_zero or k2_zero:
        return "Monoclastic"
    return "Synclastic" if k1 * k2 > 0 else "Anticlastic"


def curvature_descriptors(coefficients):
    """Calculate k1, k2, H, K, R1, A and deformation mode."""
    k1, k2, v1, v2 = principal_curvatures(coefficients)
    H = (k1 + k2) / 2.0
    K = k1 * k2
    R1 = np.inf if abs(k1) <= K_TOL else 1.0 / k1
    A = np.inf if abs(k2) <= K_TOL else k1 / k2

    return {
        "k1": k1,
        "k2": k2,
        "H": H,
        "K": K,
        "R1": R1,
        "A": A,
        "Mode": classify_mode(k1, k2),
        "v1x": float(v1[0]),
        "v1y": float(v1[1]),
        "v2x": float(v2[0]),
        "v2y": float(v2[1]),
    }


def analyze_displacements(displacements):
    """Fit one surface and return coefficients plus curvature descriptors."""
    coefficients = fit_quadric(displacements)
    result = curvature_descriptors(coefficients)
    for name, value in zip(("a", "b", "c", "d", "e", "f"), coefficients):
        result[name] = float(value)
    return result


def evaluate_surface(coefficients, X, Y, z_scale=1.0):
    """Evaluate a fitted quadric on an x-y grid."""
    a, b, c, d, e, f = coefficients
    return z_scale * (a * X**2 + b * X * Y + c * Y**2 + d * X + e * Y + f)


def evaluate_direction_curve(coefficients, direction, extent=55.0, points=80, z_scale=1.0):
    """Evaluate a centerline through the surface along one principal direction."""
    t = np.linspace(-extent, extent, points)
    direction = np.asarray(direction, dtype=float)
    xs = t * direction[0]
    ys = t * direction[1]
    zs = evaluate_surface(coefficients, xs, ys, z_scale=z_scale)
    return xs, ys, zs
