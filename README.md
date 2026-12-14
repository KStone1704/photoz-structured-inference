# Structured inference for photometric redshifts

Broadband photometry gives us nine noisy measurements of a galaxy. Redshift moves spectral features through the filters, but different rest-frame spectra and redshifts can produce nearly the same colors. Reliable redshift references are also concentrated in a much brighter and more complete part of the catalog. This project asks which **shared, compositional representations** help us learn under those constraints, and which population conclusions still require new information.

This is independent research in progress using the LSST Dark Energy Science Collaboration (DESC) Photometric Redshift Ensemble (NZ) Data Challenge. It is intended for scientific discussion and potential collaboration at the Roman Rally. I welcome questions, counterexamples and collaboration proposals through [GitHub Issues](https://github.com/KStone1704/photoz-structured-inference/issues).

**Start with the [five-to-ten-minute overview](docs/research_overview.md).** See the [mathematical framework](docs/mathematical_framework.md), [findings and counterexamples](docs/key_findings.md), and [open questions](docs/open_questions.md) for a closer look.

## Three objectives

| Objective | Quantity | Scientific question |
| --- | --- | --- |
| **A · Tomographic assignment** | One of five groups for each galaxy, assigned by a rule $g(X)$ | How well do the assignments track the redshift intervals? |
| **B · Ensemble redshifts** | $n_k(z)=p_{mathrm{target}}(zmid g(X)=k)$ | What is the redshift distribution of the galaxies actually assigned to each group? |
| **C · Joint uncertainty** | Joint draws of all five $n_k(z)$ | How do the group distributions change together when selection, calibration and sampled structure are uncertain? |

The conditional density $p(zmid X)$ is useful for all three. B also needs calibration or a justified transport model. C needs a model for shared sources of error. The studies compare full-rank magnitude–color coordinates and statistical density models with an explicit observation model, $F=a\,T_z(\sum_k c_kD_k)+\epsilon$, where filters project a mixture of rest-frame atoms into flux at redshift $z$. We test the roles of coefficient constraints, local spectral structure, measurement error, predictive compression and additional weak labels.

## What the comparisons show

![Three panels comparing a shared spectral dictionary with independent states, a continuous predictor with routed predictors, and actual weak labels with shuffled, teacher and no-label controls.](figures/prediction.svg)

*Mean conditional CRPS, lower is better. Panels use distinct matched comparisons. The weak-label panel is limited to visible faint references in four TS2 scenarios.*

- **Composition helped the constrained dictionary.** With 4,000 references per scenario, the Round 4 audit found CRPS **0.07382 → 0.05539 → 0.04109** for single atoms, frozen pairs and jointly learned pairs. Cold unrestricted 22-state fits reached **0.03668**, the Student-t mixture **0.02404**. A smaller matched experiment also favored a continuously integrated simplex over finite pairs.
- **Colors and physical directions can change learning difficulty.** Re-expressing nine magnitudes as one magnitude plus eight colors improved tree balanced accuracy by **7.00 percentage points** across 32 historical spatial comparisons. In a separate matched projection test, physical tangents scored CRPS **0.03881** versus **0.04340** for splines at one penalty. A stronger penalty produced a scene-level reversal.
- **Weak labels added information on visible faint references.** Actual many-band labels reached **0.05988** CRPS against **0.09298** with within-feature permutation, **0.09145** with the tested teacher and **0.09222** with no auxiliary labels. The reference-free objects supply the weak labels. Their own true errors remain unobserved.
- **Predictive compression was useful at fixed payload.** A 7-bit code for a trained MLP's CDF obtained **0.02518** CRPS against **0.02439** for the full teacher. The encoder still evaluates the MLP. Matched learned hard routing lost to the MLP on CRPS in all eight scenarios.

![Population KL with local and external calibration, and simultaneous mean coverage under several synthetic selection models.](figures/population.svg)

*Left, DDF00 calibration with the same grouping rule and 1,500 nominal labels per source. External calibration here uses other spatial blocks of DDF00. Right, 200 simulated surveys and 1,200 joint draws per survey.*

Local calibration improved fixed-group KL over raw stacking (**0.20764 → 0.14048 bits** for 64 color cells). The relative ordering changed with the calibration source. Unpenalized inversion fit the measured code moments better and raised KL to **5.70180 bits**. In simulation, propagating a shared selection slope raised simultaneous mean coverage from **56.0% to 94.5%**. Independent group-wise slopes produced much weaker first-to-last mean correlation despite high coverage.

![Historical and corrected population estimates in the synthetic selection experiment, and three indistinguishable worlds under unknown selection.](figures/identification.svg)

*The independent audit corrected a near-boundary optimization failure. Mean total variation for the 20% missing-class setting with known selection fell from 0.20002 to 0.05240. With unknown selection, the three constructed worlds have identical observable laws.*

## Interpretation and limits

The empirical scores concern visible **Deep Drilling Field (DDF)** references. The eight scenarios cross two task sets, two simulations, and one- and four-year simulated photometry. Same-sky objects can recur across scenes. **2,398–2,400 of each 2,400-object Round 4 outer panel had appeared in earlier fits.** The audit's 1,200-object primary suffix was isolated from current fitting and stopping, with historical exposure still present. Independent-sky accuracy and WFD redshift accuracy remain unmeasured. Wide-Fast-Deep (WFD) work used public features and predicted aggregates for diagnostics.

Synthetic broadband reconstruction could remain nearly unchanged while spectral error changed by over an order of magnitude. Local spectral-position flexibility also trades off with redshift. These are reasons to test any physical interpretation with wavelength anchors or independent spectroscopy. Ranked performance, real-survey joint coverage and cosmological precision remain open.

## Research progression

- [Round 1](docs/reports/round-1.md) established A/B baselines and mapped the reference selection gap. [Audit 1](docs/audits/round-1.md) repaired lost quantile mass and added heavy-tailed and depth controls.
- [Round 2](docs/reports/round-2.md) isolated coordinate geometry, learned templates and local calibration. [Audit 2](docs/audits/round-2.md) added spatial rotations and counterexamples to spectral and population interpretation.
- [Round 3](docs/reports/round-3.md) tested latent spectral variation, weak supervision and direct population inference. [Audit 3](docs/audits/round-3.md) matched regularization and strengthened pair, continuous and selection controls.
- [Round 4](docs/reports/round-4.md) tested whether spectral atoms, positions, routing and labels were genuinely reusable. [Independent Audit 4](docs/audits/round-4.md) is the controlling record for corrected estimates and interpretations.

## Reproduce and discuss

From the repository root with Python 3.13:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m experiments.selection_replay
python -m experiments.synthetic_dictionary
python -m experiments.figures
```

The selection replay regenerates the synthetic counts and refits the historical and corrected solvers. The dictionary check exercises the public projection and training code on generated filters and spectra. Figures and headline summaries are rebuilt from [aggregate evidence](results/README.md). Full historical DDF refits require the original inputs and provenance described in the [reproduction guide](docs/reproduction.md).

Collaboration priorities include prospective faint and missing-band references with measured selection, identifying spectral features through independent anchors, and estimating defensible population bounds under response and proxy drift. See the [discussion questions](docs/open_questions.md).

## References and acknowledgments

Thanks to LSST DESC and the NZ challenge contributors for the simulated data, protocol, metrics and public methods. See the [official challenge repository](https://github.com/LSSTDESC/nz_data_challenge), [protocol and setup documentation](https://nz-data-challenge.readthedocs.io/en/latest/), and [literature and software notes](docs/literature.md). This repository records a local research study. It has no official challenge submission or ranking. The [provenance note](docs/reproduction.md#provenance-rights-and-ai-use) describes third-party attribution and the AI-assisted workflow.
