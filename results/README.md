# Aggregate evidence included in the public snapshot

CSV rows are selected from the independent Round 4 audit. Fields are limited to aggregates, configuration tags and synthetic replicate IDs. No CSV contains photometry, coordinates, galaxy IDs or object-level predictions. Scenario IDs are defined in [the audit](../docs/audits/round-4.md#data-roles-and-scoring). Method IDs remain close to the historical tables for traceability.

| Released table | Historical audit source and selection |
| --- | --- |
| [Composition](composition.csv) | `BENCHMARK_RESULTS.csv`, single/frozen/joint pair, t5 and MLP means over eight 1,200-object suffix panels. |
| [State capacity](state_capacity.csv) | `count0..7.csv`, suffix rows. `coldFree` is cold independent 22 states, `one192` its restricted control, and `diffuse` adds positive background. |
| [Physical geometry](physical_geometry.csv) | `geometry0..7.csv`, with scene 7 low-penalty spline replaced by its `geofix.csv` continuation. |
| [Continuous integral](continuous_integral.csv) | `terminal_integral.csv`, observation-space and projected rank-one fits, 600-object suffixes. |
| [Weak labels](weak_labels.csv) | `terminal_many.csv`, three seeds in each TS2 scenario. Roles `test`/ `other`/ `bright` are faint DDF00, pooled faint other DDFs and bright DDF00. `near` permutes within feature cells, `shuffle` within magnitude bins, `no` adds a constant score. |
| [Routing](routes.csv) | `terminal_routes.csv`, seed 15401, MLP, soft gate and learned hard VQ after continuing capped fits. Blank legacy mode marks some continued fits. |
| [Posterior compression](compression.csv) | `rate0..7.csv`, full teacher and 3/5/7-bit fixed-payload encodings. |
| [Population transfer](population_transfer.csv) | `transfer0..7.csv`, quadratic grouping, 500 or 1,500 nominal labels from local or other DDF00 blocks. |
| [Population inversion](population_inversion.csv) | `inversion0..7.csv`, all 1,008 aggregate rows. The prior-only row uses the named anchor. Lower residual is better moment fit. Lower KL is closer to the empirical target histogram. |
| [Selection replay](selection_replay.csv) and [equivalent worlds](selection_worlds.csv) | `selection.csv` and `worlds.csv`, synthetic. Replay contains the known/valid-proxy/drift arms in the 20%-prevalence, zero-selection, identical-emission case. |
| [Spectral recovery](spectral_recovery.csv) | `amplitude.csv`, synthetic. Support at known vs predicted redshift, true and fitted weakly observed knot mass, relative spectral error (`atom`) and reconstruction RMSE. |
| [Joint coverage](joint_coverage.csv) | `joint.csv`, simulated trials, subset at 1,200 draws and 200 repetitions per method. `mean` indicates simultaneous coverage of the five group means, `all20` covers four functionals in five groups. `corr04` is the first-to-last mean correlation. |
| [Historical exposure](historical_exposure.csv) | `lineage.csv`, outer validation role only. Counts describe previously used keys, not positions. |

Figure scripts use equal scenario weight (and balanced equal seed replication where applicable). Tables contain historical fits with related observations and shared simulations. Rows do not confer independent studies or a WFD score.
