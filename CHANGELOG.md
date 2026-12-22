# Changelog

## 0.1.1 — data 2026.12.0 (2026-12-22)
### Data: every entry checked against its paper (2026-12-17)
- `status` is now `complete` or `incomplete` only; `verified_by` removed (who checked what, against
  which sections and tables, is in each entry's `changelog`). 24 entries `complete`; `incomplete`:
  Popesso2024 and Popesso2024_200c (need covariance or pivot halo mass).
- Vikhlinin2006 (+_2500c): H0 = 72, as in the journal version (Sect. 1, Table 4); arXiv v1 used 71.
- Zhang2011: masses are from galaxy velocity dispersions (Sect. 2.2): `mass.proxy` hydrostatic ->
  dynamical; IMF Salpeter.
- Grandis2024: rebuilt from Sect. 2.1 at full precision (WtG 0.125 +- 0.005, which Table 1 rounds);
  each row keeps the cosmology of its source paper in new `H0`/`Om0` columns; overlaps completed.
- Bulbul2024: rebuilt from CDS J/A+A/685/A106 (names, redshifts, z type, contamination probability,
  gas masses; same 10440 systems and values); cosmology = eRASS1 best fit (H0 67.77, Om0 0.29).
- Gonzalez2013, Grandis2024, Khalil2026, Landry2013, Reyes2012, Akino2022_relation, Kravtsov2018:
  cosmology, IMF and table sources recorded; Kravtsov2018 `M_gas_500c_tentative` -> `M_gas_500c`.
- Table sources corrected (Giodini2009 Table 2, Sanderson2013 Table 3, Sun2009 Table 3).
- Bulbul2024: `default_cut: pcont < 0.5` (Sect. 3.3, ~95% purity), applied by `load()`; the note
  lists the paper's alternatives (`ext_like > 6`, Sect. 6; `ext_like > 10`).
- Landry2013 (+_2500c): `z` column (Table 1) and the 10 non-Abell clusters of the 35 (Table 11).
- Chiu2018: redshifts of Table 1 (were from Simbad). Wicker2023: Planck names (Table A.1).
- Mulroy2019: the WL-mass option (`M_500c_WL`) documented. Sun2009: A2550 checked, caveat removed.
- New `default_cut` metadata block, `Dataset.select(expression)` and
  `load(apply_default_cuts=True)` (also `BaryonFractions(apply_default_cuts=...)`).

- Per-row cosmology for compilations: `H0`, `Om0` (optional `Ode0`) columns,
  `Dataset.row_cosmologies`; `to_cosmology`, `to_delta` and `get(h_units=True)` use each row's own.
- Docs: quick-start examples run at build time; the cosmology-rescaling derivation is a page; the
  per-entry assumptions table is generated from the metadata.

### Interfaces and repository
- CI: new `lint` job (`flake8`, settings in `.flake8`) beside schema validation and tests on every
  pull request.
- `tools/make_logo.py` removed from the repository (the logo files stay in `docs/logo/`).
- Fixed: plotting a selection whose entries are all hidden raised in matplotlib >= 3.10 (empty legend).
- `BaryonFractions` is keyed by entry id and covers every entry (module `barycon.quicklook`, was
  `barycon.compat`): data dictionaries hold `M` and the aperture `delta`; plots select one aperture
  (`delta="500c"` by default); `fit(ids, model=...)` returns a `FitResult`; IMF default `chabrier`.
- Fit models are named `power_law`, `saturating`, `double_power_law_z` only (aliases removed).
- Removed the raw text tables `data/*.dat` and `tools/migrate_from_text.py` (archived at git tag
  `raw-tables-dec-2026`) and the `baryon_fractions` import name.
- Entry metadata (caveats, changelogs) rewritten to describe each table on its own.

### Documentation
- Sphinx documentation in `docs/` (user guide, data catalogue with one generated page per entry,
  metadata-schema reference, API reference, step-by-step guide to contribute data), published to
  GitHub Pages by `.github/workflows/docs.yml`. Docstrings added for every public function and method.
- The metadata schema is now the single source of the field documentation: every property has a
  `description` and `examples`; a test fails on an undocumented field or an invalid example.

### Cosmology conversion (`to_cosmology`, `cosmology_factors`)
- The aperture is re-solved with the reference density of the entry's overdensity: Ω_m(z) ρ_c for
  `m` definitions and Δ_vir(z) ρ_c for `vir` (it was always ρ_c). No current entry is affected.
- The slope of the mass profile α_M is now the NFW slope at r_Δ for each halo (new
  `nfw_mass_slope`, c–M relation `cm_model`) instead of a fixed 0.9; it is ≈1.3 at r2500c. For
  Planck18 the masses change by at most 0.7% (Mantz2022, r2500c) and the fractions by less than
  0.1%. `alpha_M=` still overrides.
- New optional metadata: `mass.E_exponent` (explicit E(z)^γ of a scaling relation),
  `mass.calibration_redshift` (normalisation calibrated on direct masses that move with the
  cosmology), `gas.distance_exponent` (2.5 for X-ray, 2 for SZ-derived gas densities).
- Documented that a pure change of h leaves the aperture unchanged only for `distance_exponent: 1`,
  and that hydrostatic masses from SZ pressure and X-ray density have `distance_exponent: 0.5`.
- Derivation with numerical checks in `docs/notes/cosmology_rescaling.pdf` and in the docs;
  notation: cosmologies $\mathcal{C}^{(1)}$ (published) and $\mathcal{C}^{(2)}$ (target), distance
  ratio $s$, aperture ratio $t$, list of symbols.
- **Breaking:** `cosmology_factors` returns the distance ratio as `distance_ratio` (was `a`) and
  the angular aperture ratio as `aperture_ratio` (was `s`).

### Code and data conventions
- Upper and lower limits: `<quantity>_limit` column (`upper`/`lower`/empty) plus a `limits`
  metadata block (one-sided `confidence`, `note`). `Dataset.get` returns `limit`; plots draw arrows;
  `fit` excludes limits and reports how many; `barycon validate` checks the flags.
- Relation components are validated against the new `COMPONENT_SCHEMA` (on load and by `barycon validate`).
- Fixed: entries converted with `to_cosmology("Planck18")` (or any named astropy realisation) failed
  schema validation because of `cosmology.name`, so they could not be written and read back. `name` is
  now an allowed field, checked against H0 and Om0.
- `Dataset.write` / `Relation.write` validate before writing.

## 0.1.0 — data 2026.12.0 (2026-12-11)
First packaged release.

### Data
- 26 entries from 20 publications, ~11,100 systems, in a machine-readable format (ECSV + YAML)
  with full metadata.
- Checked against the papers (see each entry's caveats): Kravtsov+18 M500 column; Ettori+10 total
  M500 (not the dark-matter mass); Popesso+24 error band anchored at the pivot; Reyes+12
  percentiles; Vikhlinin+06 h = 0.71; Zhang+11 f★ h-scaling; Bulbul+24 units and bounds.
- Landry+13 and Sanderson+13 at r500c and r2500c; Vikhlinin+06 also at r2500c.
- Khalil+26 (r500c and r200c); Akino+22 per-cluster gas fractions for the 136 HSC-XXL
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
  (linear propagation, symmetric or asymmetric errors), used for every entry that derives fractions.
- `barycon.fitting`: `power_law` (fixed pivot), `saturating`, `double_power_law_z`, optional intrinsic scatter and mass errors.
- `BaryonFractions` dictionary interface on the metadata core.
- `barycon validate` lists every problem in a file and checks file name = id, unique ids,
  mass/quantity columns, DOI format and redshift range; unknown metadata keys are rejected.
- Plots: colour identifies the publication, marker the mass-proxy family; ticks on all four sides,
  no grid (`barycon.plotting.style_axes`); plots against redshift (`Collection.plot(..., x="z")`).

### Project
- JOSS paper in `paper/`, logo in `docs/logo/`.
- CI on Python 3.11–3.13 (`requires-python >= 3.11`); releases published to PyPI by
  `.github/workflows/release.yml`.
