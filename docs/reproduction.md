# Reproduction and provenance

## Run from a clean checkout

Use Python 3.13 and install [requirements.txt](../requirements.txt). From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m experiments.selection_replay
python -m experiments.synthetic_dictionary
python -m experiments.figures
```

- **Selection replay** regenerates the historical seeded sample stream, including proxy draws in branches that do not enter the released panel. It evaluates 60 rows of the 20%-missing, zero-selection, identical-emission experiment. It compares the older logit fit and corrected probability-coordinate fit to the archived TV values and checks the interior analytic solution and fixed-observable worlds.
- **Dictionary smoke test** generates nine toy filters, four analytic mean-one spectra and Gaussian flux errors. It refits single and joint atoms, evaluates frozen pairs, and checks redshift/state normalization. Inputs and optimizer caps are in [the synthetic configuration](../configs/synthetic_dictionary.json). This checks the portable implementation under a known synthetic mixture.
- **Figures and numerical summaries** use CSVs of existing aggregate results. The code re-aggregates scene means, checks matched composition/routing contrasts, and renders the README figures. These steps replay summaries and do not train on DDF catalogs.
- **Unit checks** cover the half-normal integral and posterior moments against numerical integration, masked bands, CRPS, population moments and the simplex solver.

## Reproduce a DDF experiment with authorized resources

1. Obtain the catalogs from their source using the official [setup and download instructions](https://nz-data-challenge.readthedocs.io/en/latest/#installation-and-setup). The [pinned documentation source](https://github.com/LSSTDESC/nz_data_challenge/blob/dda8db2432167e7c472025295d3334e0d31c4603/docs/index.rst) also gives each field and dataset role. To fetch only the public archive through the pinned upstream package, install the checkout and run `python scripts/download_public.py` from its root. Keep inputs outside version control. Confirm terms for any catalog and ancillary spectral or throughput file before use.
2. See the [historical data roles and scoring contract](audits/round-4.md#data-roles-and-scoring) for sample selection, label access, grid and split details. For a mechanism replication, construct a disjoint bright or complete-reference train and evaluation split before preprocessing. Group multi-depth and cross-task versions of a galaxy by identity within each simulation. Reserve WFD for allowed feature diagnostics.
3. Supply authorized rest-frame $f_\nu$ templates and wavelength/throughput arrays to [the public dictionary functions](../src/dictionary.py). For the main historical composition constants use four atoms, 48 knots from 730 to 19,000 Å, 150 redshift midpoints, half-normal amplitude scale 30, shape penalty 0.08 and fractional flux floor 0.05. The historical state prior was uniform and the redshift prior was a smoothed reference histogram plus 0.15 per cell. Fit single atoms, freeze them for one pair comparison, and initialize a joint pair fit from the single atoms. Compare on the same rows and use [the scoring routines](../src/scores.py).
4. Exact historical DDF refits require the separately retained research workspace, original role and identity manifests, historic caches and fits for dependent comparisons, and the permitted spectral and filter assets. The retained entry points there are `bash round4/reproduce.sh --refit` and `bash audit4/reproduce.sh --refit` (or `--full`) from the historical research root. Historical hashes and same-environment replay records exist there. A fresh external data download plus the public code supports a new replication of mechanisms. Exact recreation of all historical numbers from this bundle alone is unavailable.

No live WFD scoring is part of the portable commands. Reproducing a model run confirms computational behavior under its inputs. Independent validation needs independent data.

## Provenance, rights and AI use

This public selection was prepared from the local four-round study. Aggregate evidence and figure data are identified by historical track and table in [the result manifest](../results/README.md). Reports and audit notes here are English consolidations of the historical notes, retaining corrections and counterexamples. The full original-language records, experiment logs and artifacts remain in the historical workspace.

The official challenge source has an [MIT license](https://github.com/LSSTDESC/nz_data_challenge/blob/dda8db2432167e7c472025295d3334e0d31c4603/LICENSE). That notice governs upstream software. This snapshot links to it and uses a local diagnostic implementation of the mathematical scoring conventions. It does not bundle upstream code. Catalogs are available from the challenge's source. Linked public availability and the software license do not establish redistribution rights for catalogs or embedded assets. Historical CWW/Kinney spectral templates, passband files, RAIL assets, survey simulations, variants of third-party wrappers and papers are excluded. Obtain those separately under their original terms. No repository-wide license has been granted.

Public commands install rather than vendor NumPy and SciPy (BSD-family licenses) and Matplotlib (PSF-derived license). Matplotlib and its dependencies retain their own notices. SVG figures use rendered labels and derived aggregates. Historical analyses also consulted RAIL, PhotErr, speclite, Astropy, astroML and scikit-learn. Their packages and embedded resources are excluded. [NumPy license](https://numpy.org/doc/stable/license.html), [SciPy license](https://github.com/scipy/scipy/blob/main/LICENSE.txt), [Matplotlib license](https://matplotlib.org/stable/project/license.html)

The research used AI assistance in literature triage, experiment design, implementation, result analysis and drafting. The independent Round 4 audit was a separate retrospective computational review of the first Round 4 record, with analytic, numerical and refit checks. It was also AI-assisted. It does not represent external peer review. For this snapshot, AI assistance was used to consolidate the documentation and adapt selected public reproduction code. The evidence tables, scope and checks are supplied so readers can inspect the work directly.
