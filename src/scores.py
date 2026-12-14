"""Local diagnostic scores for constant within-cell redshift densities."""

import numpy as np


def color_coordinates(magnitudes, reference_band=3):
    """Prepend the reference magnitude to adjacent differences."""
    return np.column_stack([magnitudes[:, reference_band], -np.diff(magnitudes, axis=1)])


def crps(edges, masses, truth):
    """Exact piecewise integral, conditional on mass and truth inside the grid."""
    if np.any((truth < edges[0]) | (truth > edges[-1])):
        raise ValueError("Exclude out-of-window truth before evaluating CRPS")
    masses = masses / masses.sum(axis=1, keepdims=True)
    start = np.column_stack([np.zeros(len(masses)), masses.cumsum(axis=1)[:, :-1]])
    width = np.diff(edges)
    split = np.clip((truth[:, None] - edges[:-1]) / width, 0, 1)
    mid = start + split * masses
    end = start + masses

    def integral(a, b):
        return (a * a + a * b + b * b) / 3

    return (width * (split * integral(start, mid) + (1 - split) * integral(mid - 1, end - 1))).sum(axis=1)


def fixed_group_kl(group, masses, truth, edges, n_groups=5, floor=1e-12):
    """Occupancy-weighted KL in bits, stacking raw mass over fixed groups."""
    values = []
    occupancy = []
    for k in range(n_groups):
        selected = group == k
        target, _ = np.histogram(truth[selected], edges)
        predicted = masses[selected].sum(axis=0)
        if target.sum() == 0 or predicted.sum() == 0:
            return float("nan")
        count = selected.sum()
        occupancy.append(count)
        p = (target + floor) / (target + floor).sum()
        predicted = predicted * count / predicted.sum()
        q = (predicted + floor) / (predicted + floor).sum()
        values.append(p @ np.log2(p / q))
    return np.average(values, weights=occupancy)
