"""Portable core of the R2 projection and R4 positive spectral dictionary."""

from itertools import combinations

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_ndtr, logsumexp


def band_operator(redshift, knots, passbands, step=2.0):
    """Map a rest f_nu on wavelength knots into normalized band fluxes.

    Passband entries are (observed wavelength, throughput) arrays in the
    same wavelength units as knots. step is in those units (historically Å).
    """
    knots = np.asarray(knots)
    redshift = np.atleast_1d(redshift)
    response = np.zeros((len(redshift), len(passbands), len(knots)))
    for band, (wavelength, throughput) in enumerate(passbands):
        observed = np.arange(wavelength[0], wavelength[-1] + step * 0.05, step)
        weight = np.interp(observed, wavelength, throughput) / observed
        observed = observed[weight > 0]
        weight = weight[weight > 0]
        if not len(weight):
            raise ValueError("Band has no positive throughput")
        weight /= weight.sum()
        for row, z in enumerate(redshift):
            rest = observed / (1 + z)
            if rest[0] < knots[0] or rest[-1] > knots[-1]:
                raise ValueError("Rest wavelength lies outside the spectral knots")
            high = np.searchsorted(knots, rest).clip(1, len(knots) - 1)
            share = (rest - knots[high - 1]) / (knots[high] - knots[high - 1])
            response[row, band] = (
                np.bincount(high - 1, weights=weight * (1 - share), minlength=len(knots))
                + np.bincount(high, weights=weight * share, minlength=len(knots))
            )
    return response


def pair_states(atoms):
    """Include one-hot states and three ratios per unordered atom pair."""
    singles = np.eye(atoms)
    pairs = [w * singles[i] + (1 - w) * singles[j]
             for i, j in combinations(range(atoms), 2) for w in (0.25, 0.5, 0.75)]
    return np.vstack([singles, *pairs])


def amplitude_moments(model_flux, flux, precision, scale):
    """Half-normal log marginal and amplitude moments for aligned objects.

    Arrays broadcast over object and state; bands occupy the last axis.
    The log marginal omits the additive terms common to all states.
    Zero precision masks a band, with a finite placeholder flux.
    """
    cross = (flux * precision * model_flux).sum(axis=-1)
    a = (precision * model_flux**2).sum(axis=-1) + scale**-2
    u = cross / np.sqrt(a)
    log_cdf = log_ndtr(u)
    mean = (u + np.exp(-0.5 * u**2 - 0.5 * np.log(2 * np.pi) - log_cdf)) / np.sqrt(a)
    log_marginal = 0.5 * u**2 + log_cdf + np.log(2 / scale) - 0.5 * np.log(a)
    return log_marginal, mean, (1 + cross * mean) / a


def fit_atoms(operator, initial_atoms, state_weights, redshift_cell, flux, precision,
              *, scale=30.0, penalty=0.08, maxiter=400):
    """Fit the shared positive atoms with observed redshift cells.

    The support and uniform state prior are fixed. The optimizer status is
    returned to the caller with the fitted atoms.
    """
    n_atoms, n_knots = initial_atoms.shape
    curvature = np.diff(np.eye(n_knots), n=2, axis=0)
    log_initial = np.log(initial_atoms)
    observed = operator[redshift_cell]
    flux = flux[:, None, :]
    precision = precision[:, None, :]

    def atoms_at(offset):
        log_atoms = log_initial + offset
        return n_knots * np.exp(log_atoms - logsumexp(log_atoms, axis=1, keepdims=True))

    def objective(parameters):
        offset = parameters.reshape(n_atoms, n_knots)
        atoms = atoms_at(offset)
        projected = np.einsum("nbw,sw->nsb", observed, state_weights @ atoms)
        logp, mean, second = amplitude_moments(projected, flux, precision, scale)
        log_sum = logsumexp(logp, axis=1, keepdims=True)
        responsibility = np.exp(logp - log_sum)
        score = (second[..., None] * projected - mean[..., None] * flux) * precision
        score *= responsibility[..., None] / len(flux)
        atom_gradient = state_weights.T @ np.einsum("nsb,nbw->sw", score, observed)
        # Pull back through the mean-one exponential parameterization.
        gradient = atoms * (atom_gradient - (atoms * atom_gradient).mean(axis=1, keepdims=True))
        bend = offset @ curvature.T
        loss = -(log_sum - np.log(len(state_weights))).mean()
        loss += penalty * ((offset**2).sum() + 3 * (bend**2).sum()) / (2 * n_atoms)
        gradient += penalty * (offset + 3 * bend @ curvature) / n_atoms
        return loss, gradient.ravel()

    fit = minimize(objective, np.zeros(n_atoms * n_knots), jac=True,
                   method="L-BFGS-B", options={"maxiter": maxiter, "ftol": 2e-8})
    return atoms_at(fit.x.reshape(n_atoms, n_knots)), fit


def posterior(operator, atoms, state_weights, redshift_prior, flux, precision, scale=30.0):
    """Return redshift and state masses, marginalizing the positive amplitude."""
    model = operator @ (state_weights @ atoms).T
    model = model.transpose(0, 2, 1)
    log_prob, _, _ = amplitude_moments(
        model[None], flux[:, None, None, :], precision[:, None, None, :], scale
    )
    log_prob += np.log(redshift_prior)[None, :, None]
    joint = np.exp(log_prob - logsumexp(log_prob, axis=(1, 2), keepdims=True))
    return joint.sum(axis=2), joint.sum(axis=1)
