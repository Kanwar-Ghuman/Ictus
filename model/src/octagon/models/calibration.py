"""Isotonic calibration of raw win probabilities.

Fit on train-era walk-forward OOS predictions only, then frozen for valid/test.
"""

import numpy as np
from sklearn.isotonic import IsotonicRegression


def fit_isotonic(y: np.ndarray, p: np.ndarray) -> IsotonicRegression:
    """Map raw probabilities -> calibrated ones, clipped away from 0/1.

    y_min/y_max keep the calibrator from ever outputting exactly 0 or 1 —
    an isotonic step that happens to be pure wins would otherwise claim
    certainty, and one upset would cost infinite log loss.
    """
    iso = IsotonicRegression(y_min=0.02, y_max=0.98, out_of_bounds="clip")
    iso.fit(np.asarray(p, dtype=float), np.asarray(y, dtype=float))
    return iso


def apply(iso: IsotonicRegression, p: np.ndarray) -> np.ndarray:
    calibrated = iso.predict(np.asarray(p, dtype=float))
    # Preserve exact corner symmetry on the 0.5 point: isotonic regression
    # has no reason to map 0.5 -> 0.5, but a coin-flip prediction should
    # stay a coin flip. We re-center by symmetrizing the map.
    mirrored = 1.0 - iso.predict(1.0 - np.asarray(p, dtype=float))
    return (calibrated + mirrored) / 2.0


def walk_forward(dates, labels, raw, windows):
    """Calibrate each validation window with earlier out-of-sample fights."""
    import pandas as pd

    result = pd.Series(np.nan, index=raw.index)
    for start, end in windows:
        past = raw.notna() & (dates < start)
        current = raw.notna() & dates.between(start, end)
        if labels[past].nunique() == 2 and current.any():
            result.loc[current] = apply(fit_isotonic(labels[past], raw[past]), raw[current])
    return result
