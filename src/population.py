"""The constrained response solver used in the Round 4 audit."""

import numpy as np
from scipy.optimize import minimize


def solve_response(response, metric, measured, anchor, penalty):
    """Fit target masses on the simplex and return their first-order gap."""
    curvature = response.T @ metric @ response + penalty * np.eye(len(anchor))
    linear = response.T @ metric @ measured + penalty * anchor

    def objective(mass):
        return 0.5 * (mass @ curvature @ mass) - linear @ mass, curvature @ mass - linear

    result = minimize(
        objective, anchor, jac=True, method="SLSQP", bounds=[(0, 1)] * len(anchor),
        constraints={
            "type": "eq",
            "fun": lambda mass: mass.sum() - 1,
            "jac": lambda mass: np.ones(len(mass)),
        },
        options={"ftol": 1e-13, "maxiter": 800},
    )
    mass = result.x.clip(0)
    mass /= mass.sum()
    gradient = objective(mass)[1]
    return mass, mass @ gradient - gradient.min(), result.success
