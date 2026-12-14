# Photo-z inference with incomplete observations

*A five-to-ten-minute discussion for astronomers, statisticians and machine learning researchers.*

## The problem

Weak-lensing analyses need the redshift distribution of each source group, including its width and tails. We see six LSST and three Roman broadband measurements with uncertainties. Redshift stretches the observed wavelength scale. Intrinsic spectral variation and unknown brightness can trade off against redshift once filters integrate the spectrum. We also have a selected set of reference redshifts, an additional many-band proxy for some galaxies, and objects with photometry alone.

The NZ challenge asks three related questions. **A** assigns an observed galaxy to one of five tomographic groups. **B** estimates the redshift distribution of all galaxies assigned to each group by that actual rule. **C** draws the five distributions jointly to represent uncertainty shared across the groups. A predictor can improve A without improving B, for example if small coherent shifts in each object's posterior accumulate into a group mean bias. C needs an explicit source of shared uncertainty.

## The experiments

- **Rounds 1–2 set strong controls.** Direct LightGBM classification averaged 0.8814 balanced accuracy versus 0.8269 for regression followed by binning on the original within-DDF comparison. A full-rank magnitude–color change made an axis-aligned tree substantially easier to fit without adding information. Quadratic logistic regression also worked well locally. Sparse local-reference counts benefited from shrinkage, but moving the calibration source changed the result. A dictionary trained on shuffled redshifts could reconstruct a withheld band while failing at redshift prediction. [Reports and audits](reports/round-1.md).
- **Round 3 asked what explained the gains.** Low-dimensional spectral variation improved some faint-reference panels, but allowing two templates in one galaxy explained much of the improvement over single templates. Statistical Student-t and Gaussian fits showed why individual scoring and ensemble moments can disagree. Matching regularization removed a stable advantage for a joint individual-plus-population training objective. [Round 3 and its audit](reports/round-3.md).
- **Round 4 and its independent audit focused on reuse.** Four atoms yielded 22 one- and two-atom states. Training the atoms for use in pairs reduced finite-window CRPS from 0.05539 to 0.04109 against frozen pairs in all eight audit scenarios. Cold independently learned 22-state means reached 0.03668, and a smaller experiment favored a continuous simplex with checked quadrature. A Student-t mixture reached 0.02404. Physical tangent directions helped relative to matched reversed directions and splines at the middle penalty. Optimizer, prior, regularization and observation model all change the conclusions. [Round 4 audit](audits/round-4.md).

## What would change our minds?

**Better prediction can coexist with incorrect spectra.** In a simulation with known truth, changing the amplitude prior moved fitted mass in poorly observed wavelength knots from 88.9% to 11.4% versus 11.7% in truth. Relative spectral error changed from 3.64 to 0.077 with nearly unchanged flux fit and support classification. A common shift in log rest wavelength can also trade against redshift. Learned motif content scarcely improved a shift-only control. This motivates independent wavelength constraints and repeat-measurement error models.

**Weak labels are useful where we can evaluate them.** Actual many-band proxies on reference-missing training objects beat within-feature shuffles and a teacher by roughly 0.03 CRPS on faint objects with visible references. Selection and correlated proxy errors limit what this says about the much larger population without references. Physical-dictionary gains were smaller and partly accounted for by updating the population prior.

**Additional information is more valuable than a larger codebook.** With known selection, an unlabeled target observable can identify the prevalence of a class entirely missing from the reference sample in the audited finite example. The earlier optimizer had stalled near zero. With unknown selection, the audit constructs worlds with identical observables and missing fractions of 8%, 20% and 36%. Separately, local reference calibration helped fixed-group distributions while unregularized inversion achieved better code moments and much worse redshift KL. In a simulated uncertainty study, preserving the correct conditional transfer made even very coarse codes useful.

## Evidence boundary

The DDF comparisons are retrospective and use public, selected references. Nearly every original Round 4 outer object had been used in earlier fitting. A disjoint suffix for current fitting and stopping narrows one source of leakage, with earlier exposure and correlated simulated skies still present. WFD feature streams only test predictions and mechanics. There are no independent-sky scores, official results or recovered true physical latents. Synthetic coverage checks apply to their generators.

## Discussion at the Rally

Could a small, prospectively sampled set of faint or missing-band objects with logged failures identify the proxy and selection kernels? Which spectral subspaces could independent Roman measurements or repeated exposures anchor? Could an estimator report bounds on the weak-lensing functionals the observations constrain, while carrying selection and calibration uncertainty jointly? See [open questions](open_questions.md), [the mathematical framework](mathematical_framework.md) and [reproduction](reproduction.md).
