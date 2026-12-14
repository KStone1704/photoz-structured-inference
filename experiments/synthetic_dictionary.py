"""R4 composition smoke test using generated filters and spectra."""

import json
from pathlib import Path

import numpy as np

from src.dictionary import band_operator, fit_atoms, pair_states, posterior
from src.scores import crps

ROOT = Path(__file__).resolve().parents[1]


def run(config):
    rng = np.random.default_rng(config["seed"])
    edges = np.linspace(0, config["redshift_max"], config["redshift_cells"] + 1)
    z = (edges[:-1] + edges[1:]) / 2
    wave = np.geomspace(1000, 18500, config["wavelength_knots"])
    filters = []
    for center in np.geomspace(3600, 15200, 9):
        w = np.linspace(0.88 * center, 1.12 * center, 81)
        throughput = 1 - np.abs(np.linspace(-1, 1, len(w)))
        filters.append((w, throughput))
    operator = band_operator(z, wave, filters)
    locations = np.linspace(3450, 7800, config["atoms"])[:, None]
    atoms = (wave / 5500) ** np.linspace(-0.5, 0.7, config["atoms"])[:, None]
    atoms *= 0.3 + 1.0 / (1 + np.exp((locations - wave) / 400))
    atoms /= atoms.mean(axis=1, keepdims=True)
    states = pair_states(config["atoms"])
    n = config["train"] + config["test"]
    cell = rng.integers(len(z), size=n)
    state = rng.integers(len(states), size=n)
    scale = config["amplitude_scale"]
    amplitude = np.abs(rng.normal(0, scale, n))
    flux = amplitude[:, None] * np.einsum("nbw,nw->nb", operator[cell], (states @ atoms)[state])
    error = config["flux_error"]
    flux += rng.normal(0, error, flux.shape)
    precision = np.full_like(flux, error**-2)
    initial = atoms * np.exp(rng.normal(0, 0.12, atoms.shape))
    train = slice(0, config["train"])
    test = slice(config["train"], n)
    kwargs = {"scale": scale, "maxiter": config["maxiter"], "penalty": config["penalty"]}
    singles = np.eye(config["atoms"])
    fitted_single, fit_single = fit_atoms(operator, initial, singles, cell[train],
                                          flux[train], precision[train], **kwargs)
    fitted_pair, fit_pair = fit_atoms(operator, fitted_single, states, cell[train],
                                      flux[train], precision[train], **kwargs)
    print(f"Single fit: {fit_single.message}. Joint fit: {fit_pair.message}.")
    prior = np.bincount(cell[train], minlength=len(z)) + 0.15
    prior /= prior.sum()
    for label, bank, weights in [
        ("single", fitted_single, singles),
        ("frozen pairs", fitted_single, states),
        ("joint pairs", fitted_pair, states),
    ]:
        q, state_p = posterior(operator, bank, weights, prior, flux[test], precision[test], scale)
        np.testing.assert_allclose(q.sum(axis=1), 1)
        np.testing.assert_allclose(state_p.sum(axis=1), 1)
        print(f"{label:12s} synthetic test CRPS {crps(edges, q, z[cell[test]]).mean():.5f}")


if __name__ == "__main__":
    run(json.loads((ROOT / "configs" / "synthetic_dictionary.json").read_text()))
