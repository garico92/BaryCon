"""Metadata schema for BaryCon entries and a validator.

Every data file (``.ecsv`` for tabulated points, ``.yaml`` for fitted
relations) carries the same metadata block. The schema is deliberately
explicit about everything needed to *homogenise* measurements: assumed
cosmology, overdensity/aperture, how the total mass was obtained, IMF, etc.

The schema is also the single source of the field documentation: every
property has a ``description`` (reST markup) and, where useful, ``examples``.
The documentation tables are generated from it, and a test checks that no
field is left undocumented.
"""

from __future__ import annotations

import jsonschema

__all__ = [
    "QUANTITIES",
    "MASS_PROXIES",
    "LIMIT_FLAGS",
    "SCHEMA",
    "COMPONENT_SCHEMA",
    "validate_meta",
    "validate_component",
    "check_entry",
]

QUANTITIES = ["f_gas", "f_star", "f_bcg", "f_sat", "f_icl", "f_b", "f_cold"]
MASS_PROXIES = [
    "hydrostatic",
    "weak_lensing",
    "xray_scaling_relation",
    "sz_scaling_relation",
    "optical_scaling_relation",
    "dynamical",
    "abundance_matching",
    "simulation",
    "mixed",
]
#: Values of a ``<quantity>_limit`` column: a limit, or a measurement ("" or "none").
LIMIT_FLAGS = ["upper", "lower", "", "none"]

_NUM_OR_NULL = {"type": ["number", "null"]}
_STR_OR_NULL = {"type": ["string", "null"]}
_DELTA_PATTERN = r"^(\d+[cm]|vir)$"

SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "BaryCon entry metadata",
    "type": "object",
    "additionalProperties": False,
    "required": [
        "id",
        "reference",
        "url",
        "description",
        "kind",
        "data_type",
        "quantities",
        "aperture",
        "mass",
        "cosmology",
        "redshift",
        "extracted",
        "status",
    ],
    "properties": {
        "id": {
            "type": "string",
            "pattern": r"^[A-Za-z]+[0-9]{4}[A-Za-z0-9_]*$",
            "description": "Unique identifier, ``FirstAuthorYEAR`` plus an optional suffix (``_2500c``, "
            "``_relation``, ``_clusters``). It **must equal the file name** (without extension) "
            "and must not be used by another entry. The BibTeX key is the id up to the first "
            "underscore.",
            "examples": ["Eckert2019", "Eckert2019_200c"],
        },
        "reference": {
            "type": "string",
            "minLength": 5,
            "description": "Human-readable reference: authors, year, journal, volume, page.",
            "examples": ["Arnaud, M., Pointecouteau, E., Pratt, G. W. 2007, A&A 474, L37"],
        },
        "bibcode": dict(
            _STR_OR_NULL,
            description="NASA ADS bibcode, used by ``tools/fetch_bibtex.py``; " "``null`` if unknown.",
            examples=["2007A&A...474L..37A"],
        ),
        "doi": dict(
            _STR_OR_NULL,
            description="DOI of the published paper, **without** ``https://doi.org/``. "
            "Must start with ``10.``; do not put a bibcode here.",
            examples=["10.1051/0004-6361:20078541"],
        ),
        "arxiv": dict(
            _STR_OR_NULL,
            description="arXiv identifier, as a **quoted** string (unquoted, YAML " "reads it as a number).",
            examples=["0709.1561"],
        ),
        "url": {
            "type": "string",
            "description": "Link to the paper (journal or arXiv abstract page).",
            "examples": ["https://arxiv.org/abs/0709.1561"],
        },
        "description": {
            "type": "string",
            "minLength": 10,
            "description": "One paragraph: sample, selection, instrument, how the total and baryonic masses "
            "were measured, anything non-standard in the definitions.",
        },
        "kind": {
            "enum": ["observation", "simulation", "emulator"],
            "description": "Origin of the numbers: ``observation`` for measurements; ``simulation`` and "
            "``emulator`` are reserved for model predictions (open an issue first).",
            "examples": ["observation"],
        },
        "data_type": {
            "enum": ["points", "binned", "relation"],
            "description": "``points``: one row per object; ``binned``: one row per mass bin or stack (both "
            "``.ecsv``); ``relation``: published fits f = A (M/M_piv)^B (``.yaml``).",
            "examples": ["points"],
        },
        "quantities": {
            "type": "array",
            "items": {"enum": QUANTITIES},
            "minItems": 1,
            "description": "Quantities provided, each a table column (or a relation component): ``f_gas`` "
            "hot gas (ICM); ``f_star`` total stellar (BCG + satellites, + ICL if "
            "``stellar.includes_icl``); ``f_bcg`` BCG only; ``f_sat`` satellites only; ``f_icl`` "
            "intracluster light; ``f_b`` total baryons; ``f_cold`` cold gas.",
            "examples": [["f_gas", "f_star"]],
        },
        "derived_quantities": {
            "type": "array",
            "items": {"enum": QUANTITIES},
            "description": "Subset of ``quantities`` that is **not directly measured** (e.g. inferred from "
            "scaling relations). Excluded by ``Collection.filter`` unless "
            "``exclude_derived=False``.",
            "examples": [["f_gas"]],
        },
        "aperture": {
            "type": "object",
            "additionalProperties": False,
            "required": ["delta", "region"],
            "description": "Region inside which the fractions are measured.",
            "properties": {
                "delta": {
                    "type": "string",
                    "pattern": _DELTA_PATTERN,
                    "description": "Overdensity of the aperture: a number followed by ``c`` (critical "
                    "density) or ``m`` (mean matter density), or ``vir`` (Bryan & Norman "
                    "1998).",
                    "examples": ["500c", "2500c", "200m"],
                },
                "region": {
                    "enum": ["sphere", "shell", "cylinder"],
                    "description": "``sphere`` for f(<r); ``shell`` for a radial shell (never converted "
                    "to another aperture); ``cylinder`` for projected quantities.",
                    "examples": ["sphere"],
                },
                "r_inner": dict(
                    _NUM_OR_NULL,
                    description="Inner radius in units of r_delta (``null`` for a " "sphere).",
                    examples=[0.8],
                ),
                "r_outer": dict(
                    _NUM_OR_NULL,
                    description="Outer radius in units of r_delta (``1.0`` for a " "sphere within r_delta).",
                    examples=[1.2],
                ),
            },
        },
        "mass": {
            "type": "object",
            "additionalProperties": False,
            "required": ["column", "definition", "proxy", "unit"],
            "description": "Total mass that defines the aperture and the fraction.",
            "properties": {
                "column": {
                    "type": "string",
                    "description": "Table column holding the total mass (for relations, a nominal "
                    "``M_<delta>``).",
                    "examples": ["M_500c"],
                },
                "definition": {
                    "type": "string",
                    "pattern": _DELTA_PATTERN,
                    "description": "Overdensity of the total mass (usually equal to " "``aperture.delta``).",
                    "examples": ["500c"],
                },
                "proxy": {
                    "enum": MASS_PROXIES,
                    "description": "How the total mass was obtained: ``hydrostatic`` (X-ray HSE), "
                    "``weak_lensing`` (individual or stacked shear), "
                    "``xray_scaling_relation`` (L_X, T_X, Y_X, M_gas -> M), "
                    "``sz_scaling_relation`` (Y_SZ or SPT xi -> M), "
                    "``optical_scaling_relation`` (richness, luminosity), ``dynamical`` "
                    "(velocity dispersion, caustics), ``abundance_matching``, "
                    "``simulation``, ``mixed`` (several: add per-row ``mass_proxy`` "
                    "columns).",
                    "examples": ["hydrostatic"],
                },
                "proxy_details": {
                    "type": "string",
                    "description": "Free text: instrument, method, calibration of the scaling "
                    "relation, whether a hydrostatic bias was already applied.",
                    "examples": ["XMM-Newton HSE, NFW fit"],
                },
                "unit": {
                    "enum": ["Msun"],
                    "description": "Always ``Msun`` (physical, authors' cosmology). ECSV columns may carry "
                    "a unit such as ``1e14 solMass``; they are converted on load.",
                    "examples": ["Msun"],
                },
                "distance_exponent": {
                    "type": "number",
                    "description": "p_M in M(<theta) ~ d_A^p_M at fixed observables, used by "
                    "``to_cosmology``. ``1.0`` (default): hydrostatic masses with spectroscopic "
                    "temperatures, weak lensing (to first order), dynamical masses, and scaling "
                    "relations whose calibration follows the cosmology. ``0.5``: hydrostatic masses "
                    "from SZ pressure and X-ray density. ``k*beta`` for a relation "
                    "M ~ (O d_A^k)^beta with a fixed normalisation (e.g. ~1.4 for M-Y_X, 0 for "
                    "M-T_X). Only ``1.0`` leaves the aperture unchanged for a pure change of h.",
                    "examples": [1.0, 0.5],
                },
                "E_exponent": {
                    "type": "number",
                    "description": "gamma of an explicit E(z)^gamma factor in the mass-observable "
                    "relation (``0``, the default, for direct mass estimates). Used by "
                    "``to_cosmology``; matters only when Omega_m or w change.",
                    "examples": [0.0, -1.0],
                },
                "calibration_redshift": dict(
                    _NUM_OR_NULL,
                    description="Redshift of the sample that calibrated a scaling relation, when the "
                    "calibration masses themselves scale linearly with distance (HSE, lensing). Then "
                    "the normalisation moves with the cosmology and the mass factor is "
                    "a^p_M a_c^(1-p_M) (R/R_c)^gamma, with R = E_new/E_old; ``null`` (default) keeps "
                    "the normalisation fixed: a^p_M R^gamma.",
                    examples=[0.2],
                ),
            },
        },
        "cosmology": {
            "type": "object",
            "additionalProperties": False,
            "required": ["H0", "Om0"],
            "description": "Cosmology **assumed by the authors** (values are stored as published, never "
            "rescaled). After ``to_cosmology`` it describes the target cosmology.",
            "properties": {
                "H0": {
                    "type": "number",
                    "minimum": 40,
                    "maximum": 100,
                    "description": "Hubble constant in km/s/Mpc.",
                    "examples": [70.0],
                },
                "Om0": {
                    "type": "number",
                    "minimum": 0.05,
                    "maximum": 1.0,
                    "description": "Matter density today.",
                    "examples": [0.3],
                },
                "Ode0": dict(
                    _NUM_OR_NULL,
                    description="Dark-energy density. ``null`` or 1 - Om0 means flat "
                    "LambdaCDM; otherwise a non-flat LambdaCDM is used.",
                    examples=[0.7],
                ),
                "name": dict(
                    _STR_OR_NULL,
                    description="Name of an astropy realisation (``Planck18``, ``WMAP9`` ...). When "
                    "given, that exact cosmology (with radiation and neutrinos) is used, "
                    "and its H0 and Om0 must agree with the numbers above. Written by "
                    "``to_cosmology``; contributors normally leave it out.",
                    examples=["Planck18"],
                ),
                "note": {
                    "type": "string",
                    "description": "Free text, e.g. how the cosmology was inferred when the paper is not "
                    "explicit (then also ``status: incomplete``).",
                    "examples": ["h=0.7 assumed (Sect. 2)"],
                },
            },
        },
        "gas": {
            "type": "object",
            "additionalProperties": False,
            "description": "Gas-mass conventions (optional; defaults apply to X-ray gas masses).",
            "properties": {
                "distance_exponent": {
                    "type": "number",
                    "description": "p_gas in M_gas(<theta) ~ d_A^p_gas, used by ``to_cosmology``. "
                    "``2.5`` (default) for X-ray emission-measure gas masses; ``2.0`` for gas "
                    "densities from SZ pressure divided by an X-ray temperature.",
                    "examples": [2.5, 2.0],
                },
            },
        },
        "stellar": {
            "type": "object",
            "additionalProperties": False,
            "description": "Stellar-mass conventions (stellar entries; ``null`` values otherwise).",
            "properties": {
                "imf": {
                    "enum": ["chabrier", "salpeter", "kroupa", "diet_salpeter", None],
                    "description": "IMF of the stellar masses, ``null`` if unknown or not applicable. "
                    "Used by ``to_imf``.",
                    "examples": ["chabrier"],
                },
                "includes_bcg": {
                    "type": ["boolean", "null"],
                    "description": "Whether f_star includes the BCG.",
                    "examples": [True],
                },
                "includes_icl": {
                    "type": ["boolean", "null"],
                    "description": "Whether f_star includes the intracluster light.",
                    "examples": [False],
                },
            },
        },
        "redshift": {
            "type": "object",
            "additionalProperties": False,
            "required": ["min", "max"],
            "description": "Redshift coverage. If the table has a ``z`` column, its values must lie in "
            "[min, max].",
            "properties": {
                "min": dict(
                    _NUM_OR_NULL,
                    description="Lowest redshift of the sample (``null`` if unknown).",
                    examples=[0.03],
                ),
                "max": dict(
                    _NUM_OR_NULL,
                    description="Highest redshift of the sample (``null`` if unknown).",
                    examples=[0.16],
                ),
                "effective": dict(
                    _NUM_OR_NULL,
                    description="Redshift used for rows without ``z`` and for "
                    "relations (default: middle of the range).",
                    examples=[0.1],
                ),
            },
        },
        "limits": {
            "type": "object",
            "additionalProperties": False,
            "required": ["confidence"],
            "description": "Required when a ``<quantity>_limit`` column flags upper or lower limits: how the "
            "limits are defined.",
            "properties": {
                "confidence": {
                    "type": "number",
                    "exclusiveMinimum": 0,
                    "exclusiveMaximum": 1,
                    "description": "One-sided confidence level of the limits (0.95 for a 95% "
                    "upper limit; 0.9973 for 3 sigma).",
                    "examples": [0.95],
                },
                "note": {
                    "type": "string",
                    "description": "How the limits were derived (non-detection, prior edge ...).",
                    "examples": ["non-detections of the ICL below 0.1 r500"],
                },
            },
        },
        "default_cut": {
            "type": "object",
            "additionalProperties": False,
            "required": ["expression", "note"],
            "description": "Row selection applied by ``barycon.load()`` (``apply_default_cuts=False`` keeps "
            "every row; ``entry.select(...)`` applies another cut). The expression uses column names, "
            "numbers, comparisons and ``&``, ``|``, ``~``. The table file always keeps every row.",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Rows to keep, e.g. ``pcont < 0.5`` or "
                    "``(pcont < 0.5) & (ext_like > 6)``.",
                    "examples": ["pcont < 0.5"],
                },
                "note": {
                    "type": "string",
                    "description": "Why this cut, with the paper's section, and the alternatives.",
                    "examples": ["contamination below 50%, Bulbul+24 Sect. 3.3"],
                },
            },
        },
        "show_in_plots": {
            "type": "boolean",
            "description": "``false`` leaves the entry out of ``Collection.plot`` (overview plots) unless "
            "``include_hidden=True``; the data are still loaded, filtered, fitted and exported. Use it for "
            "entries that are better represented by another one (say which in ``caveats``). "
            "Default ``true``.",
            "examples": [False],
        },
        "selection": {
            "type": "string",
            "description": "How the sample was selected (flux limit, relaxed systems, SZ-selected ...).",
            "examples": ["X-ray flux limited, relaxed"],
        },
        "extracted": {
            "type": "boolean",
            "description": "``true`` if the numbers were read off a figure rather than a table.",
            "examples": [False],
        },
        "table_source": {
            "type": "string",
            "description": "Where the numbers come from: table / equation / figure, paper version.",
            "examples": ["Table 2 (journal version)"],
        },
        "caveats": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Everything a careful user must know (assumptions, known issues, overlaps, "
            "what is approximate). Shown by ``info()`` and in the docs.",
            "examples": [["f_gas within the WL r500"]],
        },
        "status": {
            "enum": ["complete", "incomplete"],
            "description": "``complete``: metadata and table values checked against the paper, nothing "
            "needed is missing (what was checked is in ``changelog``); ``incomplete``: not yet checked, "
            "or something missing or unclear, described in ``caveats``. New entries start as "
            "``incomplete``.",
            "examples": ["incomplete"],
        },
        "contributors": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Names of the people who built the entry.",
            "examples": [["Your Name"]],
        },
        "added": {
            "type": "string",
            "description": "Date the entry was added, ``'YYYY-MM-DD'`` (quoted).",
            "examples": ["2026-12-17"],
        },
        "changelog": {
            "type": "array",
            "items": {"type": "string"},
            "description": "One string per later change (date + what changed).",
            "examples": [["2026-12-20: fixed z of A1795"]],
        },
        "overlaps_with": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Ids of entries sharing objects or measurements, to avoid double "
            "counting in joint fits.",
            "examples": [["Vikhlinin2006", "Sun2009"]],
        },
    },
}

_NONNEG = {"type": "number", "minimum": 0}

COMPONENT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "BaryCon relation component",
    "type": "object",
    "additionalProperties": False,
    "required": ["quantity", "norm", "slope", "pivot_mass", "mass_range"],
    "properties": {
        "quantity": {
            "enum": QUANTITIES,
            "description": "Quantity described by this component (one of the " "entry's ``quantities``).",
            "examples": ["f_gas"],
        },
        "label": {
            "type": "string",
            "description": "Short label: sample, aperture, sub-population.",
            "examples": ["gas"],
        },
        "norm": {
            "type": "number",
            "exclusiveMinimum": 0,
            "description": "Normalisation A at the pivot mass.",
            "examples": [0.09],
        },
        "norm_err_lo": dict(
            _NONNEG, description="1-sigma lower error on A (positive delta; 0 if unknown).", examples=[0.01]
        ),
        "norm_err_hi": dict(_NONNEG, description="1-sigma upper error on A.", examples=[0.01]),
        "slope": {"type": "number", "description": "Logarithmic slope B.", "examples": [0.25]},
        "slope_err_lo": dict(_NONNEG, description="1-sigma lower error on B.", examples=[0.05]),
        "slope_err_hi": dict(_NONNEG, description="1-sigma upper error on B.", examples=[0.05]),
        "pivot_mass": {
            "type": "number",
            "exclusiveMinimum": 0,
            "description": "Pivot M_piv in physical Msun (authors' cosmology). If the paper gives "
            "f = A M^B without pivot, store ``norm = A * pivot_mass**B``.",
            "examples": [3.0e14],
        },
        "mass_range": {
            "type": "array",
            "items": {"type": "number", "exclusiveMinimum": 0},
            "minItems": 2,
            "maxItems": 2,
            "description": "[min, max] in Msun where the fit is valid (plots stop there).",
            "examples": [[5.0e13, 1.0e15]],
        },
        "corr": {
            "type": "number",
            "minimum": -1,
            "maximum": 1,
            "description": "Correlation between ln(A) and B (default 0).",
            "examples": [0.0],
        },
    },
}


def validate_meta(meta: dict) -> None:
    """Raise :class:`jsonschema.ValidationError` if ``meta`` is invalid."""
    jsonschema.validate(meta, SCHEMA)


def validate_component(comp: dict) -> None:
    """Raise :class:`jsonschema.ValidationError` if a relation component is invalid."""
    jsonschema.validate(comp, COMPONENT_SCHEMA)


def _limit_flags(column) -> set:
    return {str(v).strip().lower() for v in column if str(v).strip() not in ("--",)}


def check_entry(entry, other_ids=()) -> list[str]:
    """Consistency checks beyond the schema; returns a list of problems (empty if OK).

    ``entry`` is a Dataset or Relation; ``other_ids`` are the ids of the *other*
    entries in the collection, used to catch id collisions.
    """
    from pathlib import Path

    import numpy as np

    problems = []
    meta = entry.meta
    stem = Path(entry.path).stem if entry.path is not None else None
    # templates (*_template.*) are copied and renamed by contributors: their name is not an id
    if stem is not None and stem != entry.id and not stem.endswith("_template"):
        problems.append(f"file name '{stem}' must equal the id '{entry.id}'")
    if entry.id in set(other_ids):
        problems.append(f"id '{entry.id}' is already used by another entry")
    doi = meta.get("doi")
    if doi and not str(doi).startswith("10."):
        problems.append(f"doi '{doi}' does not look like a DOI (it should start with '10.')")
    problems += _check_cosmology_name(meta.get("cosmology") or {})
    table = getattr(entry, "table", None)
    if table is not None:
        cols = table.colnames
        mc = meta["mass"]["column"]
        if mc not in cols:
            problems.append(f"mass.column '{mc}' is not a column (columns: {cols})")
        for q in meta["quantities"]:
            if q not in cols:
                problems.append(f"quantity '{q}' is not a column")
        zr = meta["redshift"]
        if "z" in cols and zr.get("min") is not None and zr.get("max") is not None:
            z = np.asarray(table["z"], float)
            zmin, zmax = np.nanmin(z), np.nanmax(z)
            if zmin < zr["min"] - 1e-3 or zmax > zr["max"] + 1e-3:
                problems.append(
                    f"z column spans {zmin:g}-{zmax:g}, outside redshift.min/max "
                    f"{zr['min']:g}-{zr['max']:g}"
                )
        # default cut: must parse and use existing columns
        cut = meta.get("default_cut")
        if cut:
            try:
                select_mask(table, cut["expression"])
            except (ValueError, KeyError, SyntaxError) as err:
                problems.append(f"default_cut: {err}")
        # per-row cosmology (compilations)
        if ("H0" in cols) != ("Om0" in cols):
            problems.append("per-row cosmology needs both an H0 and an Om0 column")
        elif "H0" in cols:
            H, Om = np.asarray(table["H0"], float), np.asarray(table["Om0"], float)
            if not (np.all((H >= 40) & (H <= 100)) and np.all((Om >= 0.05) & (Om <= 1))):
                problems.append("H0 / Om0 columns: every row needs 40 <= H0 <= 100 and 0.05 <= Om0 <= 1")
        # upper / lower limits
        limit_cols = [c for c in cols if c.endswith("_limit")]
        any_limit = False
        for c in limit_cols:
            q = c[: -len("_limit")]
            if q not in meta["quantities"]:
                problems.append(f"column '{c}' flags limits of '{q}', which is not in quantities")
            flags = _limit_flags(table[c])
            bad = sorted(flags - set(LIMIT_FLAGS))
            if bad:
                problems.append(f"column '{c}' has values {bad}; use 'upper', 'lower' or '' (a measurement)")
            any_limit |= bool(flags & {"upper", "lower"})
        if any_limit and not meta.get("limits"):
            problems.append(
                "limits are flagged in the table: add `limits: {confidence: ...}` to the metadata"
            )
        if meta.get("limits") and not any_limit:
            problems.append("`limits` is in the metadata but no `<quantity>_limit` column flags a limit")
    components = getattr(entry, "components", None)
    if components is not None:
        v = jsonschema.Draft202012Validator(COMPONENT_SCHEMA)
        for i, comp in enumerate(components):
            for err in v.iter_errors(comp):
                where = ".".join(map(str, err.path)) or "component"
                problems.append(f"components[{i}].{where}: {err.message}")
            q = comp.get("quantity") if isinstance(comp, dict) else None
            if q is not None and q not in meta["quantities"]:
                problems.append(f"components[{i}]: quantity '{q}' is not in quantities")
            mr = comp.get("mass_range") if isinstance(comp, dict) else None
            if isinstance(mr, list) and len(mr) == 2 and not float(mr[0]) < float(mr[1]):
                problems.append(f"components[{i}].mass_range: min must be smaller than max")
        missing = sorted(
            set(meta["quantities"]) - {c.get("quantity") for c in components if isinstance(c, dict)}
        )
        if missing:
            problems.append(f"quantities {missing} have no component")
    return problems


def _check_cosmology_name(cz: dict) -> list[str]:
    """A named astropy realisation must exist and agree with the stored H0 and Om0."""
    name = cz.get("name")
    if not name:
        return []
    import astropy.cosmology as ac

    real = getattr(ac, str(name), None)
    if not isinstance(real, ac.FLRW):
        return [f"cosmology.name '{name}' is not an astropy realisation (e.g. Planck18, WMAP9)"]
    out = []
    if abs(real.H0.value - float(cz["H0"])) > 0.05:
        out.append(f"cosmology.name '{name}' has H0={real.H0.value:g}, but H0={cz['H0']} is stored")
    if abs(real.Om0 - float(cz["Om0"])) > 1e-3:
        out.append(f"cosmology.name '{name}' has Om0={real.Om0:g}, but Om0={cz['Om0']} is stored")
    return out


_ALLOWED_NODES = None


def select_mask(table, expression: str):
    """Boolean mask of the rows of ``table`` that satisfy ``expression``.

    The expression may use column names, numbers, comparisons (``< <= > >= == !=``), the
    element-wise operators ``&``, ``|``, ``~`` and parentheses, e.g.
    ``"(pcont < 0.5) & (ext_like > 6)"``. Anything else (function calls, attributes, ...) is
    refused, so expressions read from data files cannot run code.
    """
    import ast
    import operator

    import numpy as np

    ops = {
        ast.Lt: operator.lt,
        ast.LtE: operator.le,
        ast.Gt: operator.gt,
        ast.GtE: operator.ge,
        ast.Eq: operator.eq,
        ast.NotEq: operator.ne,
        ast.BitAnd: operator.and_,
        ast.BitOr: operator.or_,
    }

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Name):
            if node.id not in table.colnames:
                raise KeyError(f"no column '{node.id}' (columns: {table.colnames})")
            col = table[node.id]
            return np.asarray(col, float) if col.dtype.kind in "fiub" else np.asarray(col).astype(str)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float, str)):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Invert):
            return ~np.asarray(ev(node.operand), bool)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -ev(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in (ast.BitAnd, ast.BitOr):
            return ops[type(node.op)](np.asarray(ev(node.left), bool), np.asarray(ev(node.right), bool))
        if isinstance(node, ast.Compare):
            left, out = ev(node.left), None
            for op, comp in zip(node.ops, node.comparators):
                if type(op) not in ops:
                    raise ValueError(f"operator {type(op).__name__} not allowed")
                right = ev(comp)
                res = ops[type(op)](left, right)
                out = res if out is None else out & res
                left = right
            return out
        raise ValueError(f"not allowed in a cut expression: {ast.dump(node)[:60]}")

    mask = np.asarray(ev(ast.parse(expression, mode="eval")))
    if mask.dtype != bool or mask.shape != (len(table),):
        raise ValueError(f"'{expression}' does not give one True/False per row")
    return mask
