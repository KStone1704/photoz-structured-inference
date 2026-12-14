import unittest

import numpy as np
from scipy.integrate import quad
from scipy.stats import halfnorm, norm

from src.dictionary import amplitude_moments, band_operator, pair_states, posterior
from src.population import solve_response
from src.scores import color_coordinates, crps, fixed_group_kl


class CoreTests(unittest.TestCase):
    def test_band_and_pair_normalization(self):
        knots = np.geomspace(1000, 10000, 32)
        w = np.array([4000, 4200, 4400])
        op = band_operator([0, .6, 1.2], knots, [(w, [0, 1, 0])])
        np.testing.assert_allclose(op.sum(axis=-1), 1)
        weights = pair_states(4)
        self.assertEqual(weights.shape, (22, 4))
        np.testing.assert_allclose(weights.sum(axis=1), 1)

    def test_amplitude_integral_and_moments(self):
        u, f, error, scale = 1.25, .83, .29, .95
        logp, a, a2 = amplitude_moments(np.array([u]), np.array([f]), np.array([error**-2]), scale)
        moments = [quad(lambda v: v**k * halfnorm.pdf(v, scale=scale)
                   * norm.pdf(f, loc=u * v, scale=error), 0, np.inf)[0] for k in range(3)]
        full = logp + norm.logpdf(f, scale=error)
        np.testing.assert_allclose([np.exp(full), a, a2],
                                   [moments[0], moments[1] / moments[0], moments[2] / moments[0]])

    def test_masked_band_restores_prior_with_no_observations(self):
        op = np.ones((2, 1, 1))
        result, state = posterior(op, np.ones((1, 1)), np.eye(1), np.array([.35, .65]),
                                  np.array([[0.]]), np.array([[0.]]))
        np.testing.assert_allclose(result, [[.35, .65]])
        np.testing.assert_allclose(state, [[1.]])

    def test_colors_are_invertible(self):
        mag = np.arange(18.).reshape(2, 9)
        color = color_coordinates(mag)
        relative = np.column_stack([np.zeros(len(mag)), -color[:, 1:].cumsum(axis=1)])
        np.testing.assert_allclose(relative - relative[:, 3:4] + color[:, :1], mag)

    def test_crps_uniform_at_middle_and_boundaries(self):
        masses = np.ones((3, 1))
        np.testing.assert_allclose(crps(np.array([0., 1.]), masses, np.array([0., .5, 1.])),
                                   [1/3, 1/12, 1/3])

    def test_raw_group_stacks(self):
        masses = np.array([[0.5, 0], [0, 0.5], [0.6, 0], [0, 0.6]])
        groups = np.array([0, 0, 1, 1])
        truth = np.array([.5, 1.5, .5, 1.5])
        score = fixed_group_kl(groups, masses, truth, [0., 1., 2.], n_groups=2)
        self.assertAlmostEqual(score, 0)
        self.assertTrue(np.isnan(fixed_group_kl(groups, masses, truth, [0., 1., 2.])))

    def test_kl_occupancy_includes_out_of_window_assignment(self):
        masses = np.array([[0.25, 0.75], [0.25, 0.75], [1., 0.]])
        groups = np.array([0, 0, 1])
        truth = np.array([.5, 2.5, .5])
        score = fixed_group_kl(groups, masses, truth, [0., 1., 2.], n_groups=2)
        self.assertAlmostEqual(score, 4 / 3, places=9)

    def test_response_simplex(self):
        response = np.array([[.8, .15], [.2, .85]])
        truth = np.array([.25, .75])
        estimate, gap, ok = solve_response(response, np.eye(2), response @ truth, np.ones(2)/2, 0)
        self.assertTrue(ok)
        self.assertLess(gap, 1e-7)
        np.testing.assert_allclose(estimate, truth, atol=1e-7)


if __name__ == "__main__":
    unittest.main()
