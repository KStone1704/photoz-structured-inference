# Literature and upstream methods

The experiments use established methods and isolate particular mechanisms with matched comparisons. These references provide methodological context. Published survey numbers, public challenge wrappers and this project's local experiments use different inputs and protocols.

## Representation and conditional modeling

- Bovy, Hogg & Roweis (2011), *Extreme Deconvolution*, supplies latent mixture updates for heterogeneous measurement error. The research used working magnitude-error covariance and stress cases for missingness. [Paper](https://arxiv.org/abs/0905.2979)
- Izbicki & Lee (2017), *Converting high-dimensional regression to high-dimensional conditional density estimation*, motivates regression of conditional-density basis coefficients. The historical comparisons included FlexCode/FlexZBoost-related controls. [Paper](https://arxiv.org/abs/1704.08095)
- Jacobs et al. (1991), *Adaptive Mixtures of Local Experts*, and van den Oord et al. (2017), *Neural Discrete Representation Learning*, provide precedents for routing and vector quantization. The experiments distinguish a continuous gate, hard routing, and compression of an existing predictor. [Mixtures of experts](https://www.cs.toronto.edu/~hinton/absps/jjnh91.pdf), [Vector quantization](https://arxiv.org/abs/1711.00937)

## Spectra and incomplete supervision

- Benítez (2000) formalized population priors for Bayesian photo-z. EAZY combines templates and uses a wavelength-dependent template-error function. [BPZ](https://arxiv.org/abs/astro-ph/9811189), [EAZY](https://arxiv.org/abs/0807.1533)
- Budavári et al. (2000) and Crenshaw & Connolly (2020) learn spectra from broadband observations using known redshifts. Delight models flux–redshift relations jointly with spectra and filters. Leistedt et al. (2019) incorporate templates and photometric calibration into a hierarchical population model. [Budavári et al.](https://doi.org/10.1086/301514), [Crenshaw & Connolly](https://arxiv.org/abs/2008.04291), [Delight](https://arxiv.org/abs/1612.00847), [Hierarchical calibration](https://arxiv.org/abs/1807.01391)
- Spielman, Wang & Wright (2012) prove dictionary recovery under sparsity and structural assumptions. The object-dependent, rank-deficient broadband projections here require a different recovery analysis. Bristow & Lucey discuss convolutional sparse coding and shared motifs. [Dictionary recovery](https://proceedings.mlr.press/v23/spielman12.html), [Convolutional coding](https://arxiv.org/abs/1406.2407)
- Patrini et al. (2017) describe loss correction through a noisy-label channel. Label-shift methods motivate estimating and stress-testing response operators under stable conditionals. [Loss correction](https://arxiv.org/abs/1609.03683), [Label shift](https://arxiv.org/abs/1802.03916)

## Population redshifts and uncertainty

- Buchs et al. (2019) describe phenotypic redshift calibration. Myles et al. (2021) integrate deep-to-wide transfer and uncertainty pathways for DES Y3. These methods motivate grouping and conditional transfer controls. [Phenotypic redshifts](https://arxiv.org/abs/1901.05005), [DES Y3 calibration](https://arxiv.org/abs/2012.08566)
- Sánchez et al. (2020) propagate sample variance in redshift calibration using three-stage Dirichlet sampling. The historical research includes an approximate pooling control inspired by that analysis, with a separate known-kernel simulation. [Sample variance](https://arxiv.org/abs/2004.09542)

## Challenge software and public baselines

The official protocol, split design context and metric functions come from LSST DESC. Historical work pinned the challenge code at `dda8db2432167e7c472025295d3334e0d31c4603`. Round 4 checked the public wrappers and kept them distinct from stored submissions or external evaluation. This public bundle uses selected local metrics and analysis code without bundling the official evaluator. [Pinned source](https://github.com/LSSTDESC/nz_data_challenge/tree/dda8db2432167e7c472025295d3334e0d31c4603), [Protocol](https://nz-data-challenge.readthedocs.io/en/latest/)

| Public example | Mechanism examined historically |
| --- | --- |
| [FlexZBoost Naive](https://github.com/LSSTDESC/nz_data_challenge/pull/13) | Fills reference gaps from many-band labels, fits density coefficients and stacks predictions. |
| [Pontifex](https://github.com/LSSTDESC/nz_data_challenge/pull/21) and [AionPlus](https://github.com/LSSTDESC/nz_data_challenge/pull/24) | Engineered features, weighting, out-of-fold calibration and adjustments. AionPlus shares implementation with Pontifex. |
| [DEmP2026](https://github.com/LSSTDESC/nz_data_challenge/pull/27) | Combines label sources, student prediction and conditional generation with ensemble adjustments. |
| [ZNN](https://github.com/LSSTDESC/nz_data_challenge/pull/28) | External neural network, Student-t scale and correlated ensemble sampling. |

See [third-party software, data and rights](reproduction.md#provenance-rights-and-ai-use).
