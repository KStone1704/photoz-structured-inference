# Mathematical framework

## Observation and selection

Let $Z$ be redshift, $F$ the flux vector, $X$ the allowed photometry and errors, $R$ an indicator for a visible reference redshift, and $W$ an optional many-band proxy. A working model for band $b$ of a positive rest-frame spectral density $D$ is

$$
[T_z D]_b =
\frac{\int t_b(\lambda)D(\lambda/(1+z))\,d\lambda/\lambda}
{\int t_b(\lambda)\,d\lambda/\lambda},\qquad
F=aT_z D+\epsilon .
$$

Here $D$ is expressed in $f_\nu$ and a common redshift-dependent normalization is absorbed in $a\ge0$. A diagonal Gaussian error with a flux-dependent floor was the historical working likelihood. A mask restricts the likelihood to observed bands. Censoring requires separate detection probabilities. Shared exposures and proxy construction can invalidate independent-error assumptions.

A reference sample estimates $p(z\mid X,R=1)$. Equating it with the target conditional needs overlap and defensible assumptions about $R$ and domain shift. W may add supervision through a noisy channel $Q(W\mid z,X)$, estimated where Z and W overlap. A proxy formed from bands correlated with $X$ can violate a model using $Q(W\mid z)$ independently of the photometric likelihood. An X-only observation can constrain the feature marginal under a generative model. Its conditional law is still underdetermined in general.

## Geometry and structured representations

Magnitude differences annihilate the common additive direction. Keeping a reference magnitude makes the transformation invertible. Unpenalized linear logits can be reparameterized under this change. Tree coordinate splits, penalties, kernels and finite-sample priors depend on the chart. Weakly weighted directions can still matter for prediction. Magnitudes map to the research flux units by $10^{-0.4(m-22)}$.

The main physical dictionary writes $D=\sum_k c_kD_k$ with nonnegative, mean-one atoms and $c$ on the simplex. The discrete rule includes the vertices and three points on each edge. A simplex L1 penalty is constant. Edge and interior coefficient integrals are continuous controls. For a candidate projected mean $u$, set $A=u^T\Lambda u+s_a^{-2}$ and $b=u^T\Lambda F$. Integrating a half-normal amplitude of scale $s_a$ yields the log marginal up to a term common to the bank:

$$
\ell(u)=\frac{b^2}{2A}+\log\Phi(b/\sqrt{A})-\tfrac12\log A+\log(2/s_a).
$$

Fitting at a reference redshift sums state likelihoods at that redshift and differentiates through the projection and normalization. Prediction multiplies by the joint redshift/state prior and normalizes on the joint grid. Intrinsic variation can enter through random directions within each state, changing the covariance with amplitude. Quadrature must be checked in both training and prediction. Profiling amplitude has a different objective.

At fixed redshift a single nine-band observation has a large spectral null space. Stacking projections at many known redshifts can constrain shared directions under a model. Unknown amplitudes, dictionary symmetries and selection still allow alternative explanations. For any state matrix $C$ with row sums one and $L=0.8I+0.05\mathbf{1}\mathbf{1}^T$ for four atoms, $(CL)D=C(LD)$. This algebraic equivalence makes support interpretation basis-dependent. For $x=\log\lambda$, redshift shifts by $\log(1+z)$. For a translated whole spectrum, a rest-frame shift and redshift enter through their sum. Fixed continua and wavelength anchors can break this equivalence.

Observational compression summarizes a measurement or posterior. A computational code controls expert selection. A soft gate can transmit continuous information and experts can retain direct access to $X$. Payload, encoder evaluation and the true set of evaluated experts are separate costs.

## Individual and population estimands

**A.** Integrate a calibrated density over the five intervals or train a direct class-probability predictor. Balanced accuracy averages recall across represented true classes. Inverse-prior decisions correspond to equal class weighting under the associated stable class-conditionals and calibrated posterior assumptions. Probability scores use the original probabilities. CRPS integrates $(F_Z(t\mid X)-\mathbf 1[Z\le t])^2$ and evaluates finite-window predictive shape here.

**B.** For fixed grouping $g$, the estimand is $n_k=p_{\rm target}(z\mid g(X)=k)$. By the law of total probability, integrating the target $p(z\mid X)$ over target photometry in group $k$ recovers it. The calibration diagnostics use observed groups, raw grid mass stacking, count-floor KL in bits, and separate moment errors. A response equation $Bn=y$ uses $B_{cj}=E[C_c(X)\mid Z\in j,g]$ and target code means $y$. It requires conditional stability. In an exact known finite system, a linear functional that annihilates the null space of the response and simplex constraint is estimable. Nonnegativity can further tighten the feasible set. A full numerical rank measured from a noisy calibration sample can be misleading. Permutation, perturbation and prior-only controls are part of the evidence.

**C.** The required draw is $(n_1^{(s)},\ldots,n_5^{(s)})$. Shared latent fields, uncertain selection and calibration can generate cross-group dependence. Drawing these independently changes the joint law. Coverage of individual or simultaneous means tests one set of functionals. Width, tails, joint covariance and downstream lensing functionals probe different failures.

See [scoring and reproduction](reproduction.md), [audit evidence](audits/round-4.md) and [known-versus-unknown selection](key_findings.md#known-selection-and-observational-equivalence).
