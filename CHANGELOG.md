# Changelog

## 0.1.0 — data 2026.12.0 (2026-12-11)
First packaged release, migrated from the `baryon_fractions` compilation, which is kept, deprecated,
on the [`legacy`](https://github.com/garico92/BaryCon/tree/legacy) branch (tag `legacy-v0.1.0`).

### Data
- 26 entries from 20 publications, ~11,100 systems, in a machine-readable format (ECSV + YAML)
  with full metadata; raw text tables kept in `data/` (merged with M. Douspis's corrections) and
  entries rebuilt with `tools/migrate_from_text.py`.
- Fixed with respect to the legacy compilation: Kravtsov+18 M500 column; Ettori+10 total M500 (was
  the dark-matter mass); Popesso+24 error band (no pivot); Reyes+12 percentiles; Vikhlinin+06
  h = 0.71; Zhang+11 f★ h-scaling; Bulbul+24 units and bounds. See the
  [audit](https://github.com/garico92/BaryCon/blob/legacy/AUDIT.md) on the `legacy` branch.
- Added previously unusable entries: Landry+13, Sanderson+13 (r500 and r2500), Vikhlinin+06 r2500.
- New data: Khalil+26 (r500c and r200c); Akino+22 per-cluster gas fractions for the 136 HSC-XXL
  systems (`Akino2022_clusters`, M. Douspis / D. Eckert), with gas masses within the weak-lensing
  R500. The fitted relations of the same paper are `Akino2022_relation`, with the cosmology
  corrected to Ωm = 0.28, ΩΛ = 0.72.
- Names and redshifts for Sun, Vikhlinin, Gonzalez, Sanderson, Chiu, Kravtsov; DOIs for all
  entries. Mass methods: Kravtsov (Y_X), Gonzalez (T_X).
- Grandis+24 stored as points (one per survey, at the pivot mass) with the local slope and a per-row
  mass proxy; Popesso+24 reference updated to the published version (A&A 707, A362, 2026).
- Giodini+09 f_gas flagged as derived (excluded by default).

### Code
- `Dataset`, `Relation`, `Collection`; `to_cosmology`, `to_delta`, `to_imf`, `apply_hse_bias`;
  history logging; JSON-schema validation; CLI.
- `barycon.fraction_errors`: a fraction and its 1-sigma errors from component and total masses
  (linear propagation, symmetric or asymmetric errors), used by the build tool for every entry that
  derives fractions.
- `barycon.fitting`: `power_law` (fixed pivot), `saturating`, `double_power_law_z` (aliases
  `gas_frac_M_simple/double/z`), optional intrinsic scatter and mass errors.
- `BaryonFractions` dictionary interface re-implemented on the metadata core (`barycon.compat`);
  `baryon_fractions` import name kept as an alias.
- `barycon validate` lists every problem in a file and checks file name = id, unique ids,
  mass/quantity columns, DOI format and redshift range; unknown metadata keys are rejected.
- Plots: colour identifies the publication, marker the mass-proxy family; ticks on all four sides,
  no grid (`barycon.plotting.style_axes`); plots against redshift (`Collection.plot(..., x="z")`).

### Project
- JOSS paper in `paper/`, logo in `docs/logo/`.
- CI on Python 3.11–3.13 (`requires-python >= 3.11`); releases published to PyPI by
  `.github/workflows/release.yml`.
