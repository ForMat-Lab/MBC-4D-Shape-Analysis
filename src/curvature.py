"""Quadric surface fitting and curvature descriptors for nine tracking points."""

import numpy as np

POINT_COLUMNS = [f"P{i}" for i in range(9)]

# (x, y) of P0-P8 in mm, relative to the sample center (Figure 5A).
POINT_COORDS = np.array([
    [-60.0, -60.0], [0.0, -60.0], [60.0, -60.0],
    [-60.0,   0.0], [0.0,   0.0], [60.0,   0.0],
    [-60.0,  60.0], [0.0,  60.0], [60.0,  60.0],
])

ZERO_TOL = 1e-9


def design_matrix(coords=POINT_COORDS):
    x, y = coords[:, 0], coords[:, 1]
    return np.column_stack((x**2, x * y, y**2, x, y, np.ones_like(x)))


def fit_quadric(w, coords=POINT_COORDS):
    """Least-squares fit of z(x, y) = ax^2 + bxy + cy^2 + dx + ey + f (Eq. 1).

    Parameters
    ----------
    w : array_like, shape (n,)
        Out-of-plane displacement at each point, in mm.
    coords : ndarray, shape (n, 2)
        Point coordinates in mm.

    Returns
    -------
    ndarray, shape (6,)
        Coefficients a, b, c, d, e, f.
    """
    w = np.asarray(w, dtype=float)
    if w.shape != (len(coords),):
        raise ValueError(f"expected {len(coords)} displacement values, got shape {w.shape}")
    if not np.all(np.isfinite(w)):
        raise ValueError("displacement values must be finite")
    coeffs, *_ = np.linalg.lstsq(design_matrix(coords), w, rcond=None)
    return coeffs


def principal_curvatures(coeffs):
    """Eigenvalues and eigenvectors of the shape operator C = [[2a, b], [b, 2c]] (Eq. 2).

    k1 is the principal curvature with the larger magnitude and k2 the other one.
    v1 and v2 are the corresponding unit directions in the x-y plane.

    Returns
    -------
    k1, k2 : float
    v1, v2 : ndarray, shape (2,)
    """
    a, b, c = coeffs[:3]
    values, vectors = np.linalg.eigh([[2.0 * a, b], [b, 2.0 * c]])
    i, j = np.argsort(np.abs(values))[::-1]
    return float(values[i]), float(values[j]), vectors[:, i], vectors[:, j]


def deformation_mode(k1, k2, tol=ZERO_TOL):
    """Classify the surface as flat, monoclastic, synclastic or anticlastic (Figure 5B)."""
    k1_zero = abs(k1) <= tol
    k2_zero = abs(k2) <= tol
    if k1_zero and k2_zero:
        return "Flat"
    if k1_zero or k2_zero:
        return "Monoclastic"
    return "Synclastic" if k1 * k2 > 0 else "Anticlastic"


def analyze(w, coords=POINT_COORDS):
    """Fit one set of displacements and return the curvature descriptors.

    Returns a dict with k1, k2, H, K, R1, A, mode, the quadric coefficients
    a-f and the principal directions (v1x, v1y, v2x, v2y). R1 and A are
    infinite when k1 or k2 is zero.
    """
    coeffs = fit_quadric(w, coords)
    k1, k2, v1, v2 = principal_curvatures(coeffs)

    result = {
        "k1": k1,
        "k2": k2,
        "H": (k1 + k2) / 2.0,
        "K": k1 * k2,
        "R1": 1.0 / k1 if abs(k1) > ZERO_TOL else np.inf,
        "A": k1 / k2 if abs(k2) > ZERO_TOL else np.inf,
        "mode": deformation_mode(k1, k2),
    }
    result.update(zip("abcdef", map(float, coeffs)))
    result.update(v1x=float(v1[0]), v1y=float(v1[1]), v2x=float(v2[0]), v2y=float(v2[1]))
    return result


def quadric(coeffs, x, y):
    """Evaluate the fitted surface at x, y."""
    a, b, c, d, e, f = coeffs
    return a * x**2 + b * x * y + c * y**2 + d * x + e * y + f
