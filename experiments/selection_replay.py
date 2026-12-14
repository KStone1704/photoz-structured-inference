"""Recompute two historical solvers on the synthetic A4 selection panel."""

import csv
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize
from scipy.special import softmax

ROOT = Path(__file__).resolve().parents[1]


def norm(vector):
    return vector / vector.sum()


def experiment():
    """Replay the historical random stream, including unused proxy draws."""
    rng = np.random.default_rng(14321)
    for sep in [0.0, 0.25, 1.0]:
        for weight in [0.025, 0.2]:
            for rate in [0.0, 0.1, 1.0]:
                b0 = norm(np.array([0.4, 0.25, 0.15, 0.05, 0.02, 0.01]))
                B = np.array(
                    [
                        b0,
                        b0[::-1],
                        (1 - sep) * b0
                        + sep * norm(np.array([0.01, 0.04, 1, 1, 0.02, 0.01])),
                    ]
                )
                pi = np.array([0.6 * (1 - weight), 0.4 * (1 - weight), weight])
                S = np.array([1.0, 0.42, rate])
                for rep in range(20):
                    H = rng.multinomial(
                        600, norm(((pi * S)[:, None] * B).ravel())
                    ).reshape(3, 6)
                    U = rng.multinomial(4000, pi @ B)
                    for case in [
                        "uncorrected",
                        "selected",
                        "missing",
                        "wrong",
                        "known",
                        "proxy",
                        "drift",
                        "no_shift",
                    ]:
                        Q = 0.88 * np.eye(3) + 0.12 / 3
                        trueQ = Q.copy()
                        if case == "drift":
                            trueQ[2] = Q[0]
                        P = (
                            rng.multinomial(300, pi @ trueQ)
                            if case in ["proxy", "drift"]
                            else np.zeros(3)
                        )
                        if case in ["known", "proxy", "drift", "wrong", "missing"]:
                            op = B.copy()
                            if case == "wrong":
                                op[2] = B[1]
                            if case == "missing":
                                op[2] = B[0]
                            yield (
                                sep,
                                weight,
                                rate,
                                rep,
                                case,
                                pi,
                                H.sum(1),
                                U,
                                P,
                                S,
                                op,
                                Q,
                                B,
                            )


def solve(pi, counts, target, proxy, selection, emission, channel):
    def loss(theta):
        value = (
            counts @ np.log(theta)
            - counts.sum() * np.log(theta @ selection)
            + target @ np.log(theta @ emission)
            + proxy @ np.log(theta @ channel)
        )
        gradient = (
            counts / theta
            - counts.sum() * selection / (theta @ selection)
            + emission @ (target / (theta @ emission))
            + channel @ (proxy / (theta @ channel))
        )
        return -value / 1000, -gradient / 1000

    def logit_loss(logits):
        theta = softmax(np.r_[logits, 0])
        val, gradient = loss(theta)
        return val, (theta * (gradient - theta @ gradient))[:2]

    initial = norm(counts + 0.1)
    old = minimize(logit_loss, np.log(initial[:2] / initial[-1]), jac=True,
                   bounds=[(-15, 15)] * 2, method="L-BFGS-B")
    previous = softmax(np.r_[old.x, 0])
    candidates = [
        minimize(loss, start, jac=True, method="SLSQP", bounds=[(1e-12, 1)] * 3,
                 constraints={"type": "eq", "fun": lambda p: p.sum() - 1,
                              "jac": lambda p: np.ones(3)},
                 options={"ftol": 1e-13, "maxiter": 400})
        for start in (previous, np.ones(3) / 3, np.array([0.45, 0.2, 0.35]))
    ]
    corrected = norm(min(candidates, key=lambda fit: fit.fun).x)
    gradient = loss(corrected)[1]
    return (
        np.abs(previous - pi).sum() / 2, np.abs(corrected - pi).sum() / 2,
        corrected, corrected @ gradient - gradient.min(),
    )


def worlds():
    """Unknown selection and equal emissions give identical observables."""
    base = norm(np.array([0.4, 0.25, 0.15, 0.05, 0.02, 0.01]))
    emission = np.array([base, base[::-1], base])
    channel = 0.88 * np.eye(3) + 0.04
    channel[2] = channel[0]
    for first in (0.32, 0.48, 0.60):
        theta = np.array([first, 0.32, 0.68 - first])
        selected = norm(theta * [1, 0.42 * first / 0.48, 0])
        yield theta[-1], np.r_[selected, theta @ emission, theta @ channel]


def run():
    with (ROOT / "results" / "selection_replay.csv").open(newline="") as handle:
        expected = {(row["case"], int(row["rep"])): row for row in csv.DictReader(handle)}
    collected = {case: [] for case, _ in expected}
    discrepancies = []
    analytic_errors = []
    for sep, weight, rate, rep, case, pi, counts, target, proxy, selection, emission, channel, _ in experiment():
        if (sep, weight, rate) != (0.0, 0.2, 0.0) or (case, rep) not in expected:
            continue
        old, new, theta, gap = solve(pi, counts, target, proxy, selection, emission, channel)
        row = expected[case, rep]
        discrepancies.append(max(abs(old - float(row["oldTV"])), abs(new - float(row["tv"]))))
        collected[case].append((old, new, gap))
        if case == "known":
            delta = emission[1] - emission[0]
            b = brentq(lambda p: target @ (delta / (emission[0] + p * delta)), 0, 1)
            a = 0.42 * counts[0] / counts[1] * b
            if 1 - a - b > 0:
                analytic_errors.append(np.max(np.abs(theta - [a, b, 1 - a - b])))
    for case, values in collected.items():
        assert len(values) == 20
        old, new, _ = np.array(values).mean(axis=0)
        print(f"{case:6s} mean TV: historical={old:.5f}, corrected={new:.5f}")
    assert max(discrepancies) < 5e-5
    assert max(analytic_errors) < 2e-6
    assert max(gap for rows in collected.values() for _, _, gap in rows) < 1e-5
    print(f"60 archived rows, maximum absolute TV discrepancy {max(discrepancies):.3g}")
    print(f"Maximum interior analytic discrepancy {max(analytic_errors):.3g}")
    items = list(worlds())
    np.testing.assert_allclose([x[1] for x in items], [items[0][1]] * len(items))
    print("Identical observable distributions with missing fractions:", [round(x[0], 2) for x in items])


if __name__ == "__main__":
    run()
