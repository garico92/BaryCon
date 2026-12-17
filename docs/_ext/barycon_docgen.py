"""Sphinx extension that generates the data pages of the BaryCon documentation.

At every build it reads the bundled entries and the metadata schema and writes, under
``docs/generated/`` (git-ignored):

* ``catalogue_table.rst``  - one row per entry, linking to its page;
* ``entries/<id>.rst``     - one page per entry (metadata, columns, caveats, figure, BibTeX);
* ``schema_fields.rst``    - reference table of every metadata field, built from
  :data:`barycon.schema.SCHEMA` (its ``description`` and ``examples`` keywords);
* ``component_fields.rst`` - the same for :data:`barycon.schema.COMPONENT_SCHEMA`;
* ``overview_*.png``       - homogenised overview figures.

The schema is the single source of the field documentation; a field without a
``description`` raises a build warning (and fails ``tests/test_schema_limits.py``).

It also resolves cross-references to re-exported names (``barycon.Dataset`` ->
``barycon.dataset.Dataset``).
"""

from __future__ import annotations

import re
import warnings
from pathlib import Path

from sphinx.util import logging

logger = logging.getLogger(__name__)

REPO_URL = "https://github.com/garico92/BaryCon"


def _esc(s) -> str:
    """Escape free text for reStructuredText."""
    s = str(s)
    for ch in ("\\", "*", "`", "|", "_"):
        s = s.replace(ch, "\\" + ch)
    return s.replace("\n", " ")


def _lit(v) -> str:
    v = "null" if v is None else str(v).lower() if isinstance(v, bool) else str(v)
    return f"``{v}``"


def _example(v) -> str:
    """Render an example value as it is written in YAML (quotes only where YAML needs them)."""
    import yaml

    txt = yaml.safe_dump(v, default_flow_style=True, width=10_000, allow_unicode=True).strip()
    if txt.endswith("\n..."):
        txt = txt[: -len("\n...")]
    return f"``{txt}``"


def _bounds(spec) -> str:
    lo = spec.get("minimum", spec.get("exclusiveMinimum"))
    hi = spec.get("maximum", spec.get("exclusiveMaximum"))
    if lo is None and hi is None:
        return ""
    lop = "≥" if "minimum" in spec else ">"
    hip = "≤" if "maximum" in spec else "<"
    parts = ([f"{lop} {lo:g}"] if lo is not None else []) + ([f"{hip} {hi:g}"] if hi is not None else [])
    return ", ".join(parts)


def _schema_rows(schema, prefix="", required=()):
    for key, spec in schema["properties"].items():
        path = prefix + key
        req = "yes" if key in required else "no"
        types = spec.get("type")
        allowed = ""
        if "enum" in spec:
            allowed = ", ".join(_lit(v) for v in spec["enum"])
            types = types or "enum"
        if "pattern" in spec:
            allowed = f"regex ``{spec['pattern']}``"
        if _bounds(spec):
            allowed = _bounds(spec)
        if spec.get("type") == "array" and "items" in spec:
            it = spec["items"]
            if "enum" in it:
                allowed = "each one of " + ", ".join(_lit(v) for v in it["enum"])
            else:
                allowed = f"list of {it.get('type')}" + (f" ({_bounds(it)})" if _bounds(it) else "")
            if "minItems" in spec and spec.get("maxItems") == spec["minItems"]:
                allowed += f", exactly {spec['minItems']}"
            elif "minItems" in spec:
                allowed += f" (at least {spec['minItems']})"
        if "minLength" in spec:
            allowed = f"at least {spec['minLength']} characters"
        if isinstance(types, list):
            types = " or ".join(types)
        yield path, req, types or "", allowed, spec
        if spec.get("type") == "object" and "properties" in spec:
            yield from _schema_rows(spec, path + ".", spec.get("required", ()))


def _write_schema_table(rows, path: Path, labels: bool):
    lines = [
        ".. list-table::",
        "   :header-rows: 1",
        "   :widths: 16 6 10 22 46",
        "   :class: schema-table",
        "",
        "   * - Field",
        "     - Required",
        "     - Type",
        "     - Allowed values",
        "     - Meaning (example)",
    ]
    for fpath, req, typ, allowed, spec in rows:
        desc = spec.get("description", "(undocumented)")
        ex = ", ".join(_example(v) for v in spec.get("examples", []))
        depth = fpath.count(".")
        name = ("\u2003" * depth) + f"``{fpath.split('.')[-1]}``"
        first = (
            [f"   * - .. _field-{fpath.replace('.', '-')}:", "", f"       {name}"]
            if labels
            else [f"   * - {name}"]
        )
        lines += first + [
            f"     - {'**yes**' if req == 'yes' else 'no'}",
            f"     - {typ}",
            f"     - {allowed or '--'}",
            f"     - {desc}" + (f" *Example:* {ex}" if ex else ""),
        ]
    path.write_text("\n".join(lines) + "\n")


def write_schema_fields(out: Path):
    from barycon.schema import COMPONENT_SCHEMA, SCHEMA

    rows = list(_schema_rows(SCHEMA, "", SCHEMA["required"]))
    comp_rows = list(_schema_rows(COMPONENT_SCHEMA, "", COMPONENT_SCHEMA["required"]))
    for path, *_, spec in rows + comp_rows:
        if not spec.get("description"):
            logger.warning(f"barycon_docgen: schema field '{path}' has no description")
    for fname, labels in (("schema_fields.rst", True), ("schema_fields_nolabel.rst", False)):
        _write_schema_table(rows, out / fname, labels)
    _write_schema_table(comp_rows, out / "component_fields.rst", labels=False)


# --------------------------------------------------------------------------------------------
# Column descriptions
# --------------------------------------------------------------------------------------------
_COLDOC = [
    (r"^name$", "object name"),
    (r"^z$", "redshift"),
    (r"^mass_proxy$", "per-row mass proxy (schema value)"),
    (r"^H0$", "per-row Hubble constant [km/s/Mpc] of the source paper (overrides meta cosmology)"),
    (r"^Om0$", "per-row matter density of the source paper (overrides meta cosmology)"),
    (r"^Ode0$", "per-row dark-energy density of the source paper"),
    (r"^mass_proxy_details$", "per-row mass-proxy details"),
    (r"^M_(\d+[cm]|vir)$", r"total mass within r\1"),
    (r"^M_gas_(\d+[cm]|vir)$", r"gas mass within r\1"),
    (r"^M_star_(\d+[cm]|vir)$", r"stellar mass within r\1"),
    (r"^M_gas_(\w+)$", r"gas mass (\1)"),
    (r"^M_star_(\w+)$", r"stellar mass (\1)"),
    (r"^R_(\d+[cm])_(\w+)$", r"radius r\1 [\2]"),
    (r"^slope_(f_\w+?)(_lo|_hi)?$", r"local log-slope of \1"),
    (r"^(f_\w+?)_limit$", r"limit flag of \1 (upper / lower / blank = measurement)"),
    (r"^(f_\w+?)$", r"fraction \1"),
]


def describe_column(c, meta):
    base = c
    suffix = ""
    for suf, txt in (
        ("_lo", "lower 1-sigma error of "),
        ("_hi", "upper 1-sigma error of "),
        ("_err", "1-sigma error of "),
    ):
        if c.endswith(suf) and not c.startswith("slope_"):
            base, suffix = c[: -len(suf)], txt
            break
    desc = None
    for pat, rep in _COLDOC:
        if re.match(pat, base):
            desc = re.sub(pat, rep, base)
            break
    if c.startswith("slope_") and c.endswith(("_lo", "_hi")):
        desc = ("lower" if c.endswith("_lo") else "upper") + " error of " + desc
    if desc is None:
        return "additional column (see description)"
    if suffix:
        desc = suffix + ("``" + base + "``")
    role = []
    if c == meta["mass"]["column"]:
        role.append("**mass column**")
    if c in meta["quantities"]:
        role.append("**quantity**" + (" (derived)" if c in meta.get("derived_quantities", []) else ""))
    text = desc if suffix else _esc(desc)
    return text + (" -- " + ", ".join(role) if role else "")


# --------------------------------------------------------------------------------------------
# Entry pages
# --------------------------------------------------------------------------------------------
def _bib_blocks(path: Path) -> dict:
    blocks = {}
    for blk in path.read_text().split("\n@"):
        blk = blk if blk.startswith("@") else "@" + blk
        if "{" in blk:
            key = blk.split("{", 1)[1].split(",", 1)[0].strip()
            blocks[key] = blk.strip()
    return blocks


def _fmt_range(a):
    import numpy as np

    a = np.asarray(a)
    if a.dtype.kind not in "fiu":
        return "--"
    a = a[np.isfinite(a)]
    if not len(a):
        return "--"
    return f"{a.min():.4g} -- {a.max():.4g}"


def _figure(entry, figdir: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from barycon import Collection

    qs = entry.quantities
    fig, axes = plt.subplots(1, len(qs), figsize=(4.4 * len(qs), 3.5), constrained_layout=True, squeeze=False)
    for ax, q in zip(axes[0], qs):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            Collection([entry]).plot(q, ax=ax, h_units=False, legend=False, include_hidden=True)
        if q in entry.meta.get("derived_quantities", []):
            ax.set_title(f"{q} (derived)", fontsize=9)
    fn = figdir / f"{entry.id}.png"
    fig.savefig(fn, dpi=110)
    plt.close(fig)
    return fn.name


def write_entry_page(e, out: Path, bib: dict, all_ids):
    from astropy.table import Table
    from barycon.dataset import Dataset

    m = e.meta
    L = []
    title = e.id
    L += [f".. _entry-{e.id}:", "", title, "=" * len(title), ""]
    st = m["status"]
    badge = {"verified": "success", "needs_check": "warning"}[st]
    L += [
        f":bdg-{badge}:`{st}` :bdg-info:`{m['data_type']}` :bdg-primary:`{m['kind']}` "
        + " ".join(f":bdg-light:`{q}`" for q in m["quantities"]),
        "",
    ]
    L += [f"**{_esc(m['reference'])}**", ""]
    links = []
    if m.get("doi"):
        links.append(f"`doi:{m['doi']} <https://doi.org/{m['doi']}>`__")
    if m.get("arxiv"):
        links.append(f"`arXiv:{m['arxiv']} <https://arxiv.org/abs/{m['arxiv']}>`__")
    if m.get("bibcode"):
        links.append(f"`ADS <https://ui.adsabs.harvard.edu/abs/{m['bibcode']}>`__")
    links.append(f"`source file <{REPO_URL}/blob/main/src/barycon/data/observations/{Path(e.path).name}>`__")
    L += [" | ".join(links), "", _esc(m["description"]), ""]

    if m.get("default_cut"):
        cut = m["default_cut"]
        L += [".. admonition:: Default cut", "   :class: note", "",
              f"   ``{cut['expression']}``, applied by ``barycon.load()``: {_esc(cut['note'])}.", "",
              "   All rows: ``barycon.load(apply_default_cuts=False)``; another cut: ``entry.select(...)``"
              " (see :ref:`default-cuts`).", ""]
    if m.get("caveats"):
        L += [".. admonition:: Caveats", "   :class: warning", ""]
        L += [f"   * {_esc(c)}" for c in m["caveats"]]
        L += [""]

    ap, ms, cz, rz = m["aperture"], m["mass"], m["cosmology"], m["redshift"]
    stl = m.get("stellar") or {}
    region = ap["region"]
    if region == "shell":
        region += f" {ap.get('r_inner')}--{ap.get('r_outer')} r\\ :sub:`{ap['delta']}`"
    rows = [
        (
            "Quantities",
            ", ".join(f"``{q}``" for q in m["quantities"])
            + (
                f" (derived: {', '.join('``%s``' % q for q in m['derived_quantities'])})"
                if m.get("derived_quantities")
                else ""
            ),
        ),
        ("Aperture", f"``{ap['delta']}``, {region}"),
        (
            "Total mass",
            f"``{ms['definition']}`` from ``{ms['proxy']}``"
            + (f" -- {_esc(ms['proxy_details'])}" if ms.get("proxy_details") else ""),
        ),
        (
            "Mass column",
            f"``{ms['column']}`` (distance exponent {ms.get('distance_exponent', 1.0)}"
            + (f", E(z) exponent {ms['E_exponent']}" if ms.get("E_exponent") else "")
            + (
                f", calibrated at z = {ms['calibration_redshift']}"
                if ms.get("calibration_redshift") is not None
                else ""
            )
            + (
                f"; gas distance exponent {m['gas']['distance_exponent']}"
                if (m.get("gas") or {}).get("distance_exponent") is not None
                else ""
            )
            + ")",
        ),
        (
            "Cosmology (authors')",
            f"H0 = {cz['H0']}, Om0 = {cz['Om0']}"
            + (f", Ode0 = {cz['Ode0']}" if cz.get("Ode0") is not None else "")
            + (f" -- {_esc(cz['note'])}" if cz.get("note") else ""),
        ),
        (
            "Redshift",
            f"{rz.get('min')} -- {rz.get('max')}"
            + (f" (effective {rz['effective']})" if rz.get("effective") is not None else ""),
        ),
    ]
    if any(v is not None for v in stl.values()):
        rows.append(
            (
                "Stellar",
                f"IMF ``{stl.get('imf')}``, BCG included: ``{stl.get('includes_bcg')}``, "
                f"ICL included: ``{stl.get('includes_icl')}``",
            )
        )
    if m.get("limits"):
        rows.append(
            (
                "Limits",
                f"one-sided confidence {m['limits']['confidence']:g}"
                + (f" -- {_esc(m['limits']['note'])}" if m["limits"].get("note") else ""),
            )
        )
    if isinstance(e, Dataset):
        rows.append(("Rows", str(len(e))))
    for k, lab in (("selection", "Selection"), ("table_source", "Table source")):
        if m.get(k):
            rows.append((lab, _esc(m[k])))
    rows.append(("Extracted from a figure", "yes" if m["extracted"] else "no"))
    rows.append(("Contributors", _esc(", ".join(m.get("contributors", []))) or "--"))
    if m.get("added"):
        rows.append(("Added", m["added"]))
    if m.get("overlaps_with"):
        rows.append(
            (
                "Overlaps with",
                ", ".join(
                    f":ref:`{o} <entry-{o}>`" if o in all_ids else f"``{o}``" for o in m["overlaps_with"]
                ),
            )
        )
    L += ["Metadata", "--------", "", ".. list-table::", "   :widths: 25 75", "   :class: meta-table", ""]
    for k, v in rows:
        L += [f"   * - **{k}**", f"     - {v}"]
    L += [""]

    if m.get("changelog"):
        L += ["**Changelog**", ""] + [f"* {_esc(c)}" for c in m["changelog"]] + [""]

    figname = _figure(e, out / "entries" / "_fig")
    width = min(100, 45 * len(m["quantities"]) + 10)
    L += [
        "Data",
        "----",
        "",
        f".. figure:: _fig/{figname}",
        f"   :width: {width}%",
        "   :align: center",
        "",
        "   As stored: authors' cosmology, physical :math:`M_\\odot` (no homogenisation). "
        "Colour = publication, marker = mass-proxy family.",
        "",
    ]

    if isinstance(e, Dataset):
        raw = Table.read(e.path, format="ascii.ecsv")
        L += [
            "Columns",
            "-------",
            "",
            ".. list-table::",
            "   :header-rows: 1",
            "   :widths: 22 14 10 18 36",
            "",
            "   * - Column",
            "     - Unit (file)",
            "     - Valid rows",
            "     - Range (file units)",
            "     - Meaning",
        ]
        import numpy as np

        for c in raw.colnames:
            col = raw[c]
            unit = str(col.unit) if col.unit is not None else "--"
            if col.dtype.kind in "fiu":
                nval = int(np.isfinite(np.asarray(col, float)).sum())
            else:
                nval = int(sum(1 for v in col if str(v) not in ("", "--")))
            L += [
                f"   * - ``{c}``",
                f"     - {_esc(unit)}",
                f"     - {nval}/{len(raw)}",
                f"     - {_fmt_range(col)}",
                f"     - {describe_column(c, m)}",
            ]
        L += [""]
    else:
        L += [
            "Components",
            "----------",
            "",
            ".. list-table::",
            "   :header-rows: 1",
            "",
            "   * - quantity",
            "     - label",
            "     - A (norm)",
            "     - B (slope)",
            "     - pivot [Msun]",
            "     - mass range [Msun]",
            "     - corr",
        ]
        for c in e.components:
            L += [
                f"   * - ``{c['quantity']}``",
                f"     - {_esc(c.get('label', ''))}",
                f"     - {c['norm']:.4g} -{c.get('norm_err_lo', 0):.2g}/+{c.get('norm_err_hi', 0):.2g}",
                f"     - {c['slope']:.4g} -{c.get('slope_err_lo', 0):.2g}/+{c.get('slope_err_hi', 0):.2g}",
                f"     - {float(c['pivot_mass']):.3g}",
                f"     - {float(c['mass_range'][0]):.2g} -- {float(c['mass_range'][1]):.2g}",
                f"     - {c.get('corr', 0.0)}",
            ]
        L += [""]

    q = m["quantities"][0]
    L += [
        "Use it",
        "------",
        "",
        ".. code-block:: python",
        "",
        "   import barycon as bc",
        f'   e = bc.load()["{e.id}"]',
        "   print(e.info())",
        '   e_p18 = e.to_cosmology("Planck18")          # explicit, logged in e_p18.history',
        f'   ax = e_p18.plot("{q}")',
        "",
    ]
    if isinstance(e, Dataset):
        L += [
            f'   d = e_p18.get("{q}", h_units=True)        # dict of arrays: M, M_lo, M_hi, f, f_lo, f_hi, z',
            "",
        ]
    key = e.id.split("_")[0]
    if key in bib:
        L += ["Cite", "----", "", "Please cite the original paper:", "", ".. code-block:: bibtex", ""]
        L += ["   " + ln for ln in bib[key].splitlines()] + [""]
    (out / "entries" / f"{e.id}.rst").write_text("\n".join(L))


PROXY_SHORT = {
    "hydrostatic": "HSE",
    "weak_lensing": "WL",
    "xray_scaling_relation": "X-ray SR",
    "sz_scaling_relation": "SZ SR",
    "optical_scaling_relation": "optical SR",
    "dynamical": "dyn.",
    "abundance_matching": "AM",
    "simulation": "sim.",
    "mixed": "mixed",
}
STATUS_BADGE = {"verified": "success", "needs_check": "warning"}


def _zr(zr):
    f = lambda v: "?" if v is None else f"{v:.2g}"  # noqa: E731
    return f"{f(zr.get('min'))}--{f(zr.get('max'))}"


def write_catalogue(col, out: Path):
    from barycon.dataset import Dataset

    L = [
        ".. list-table::",
        "   :header-rows: 1",
        "   :widths: 20 8 15 10 9 10 10 7 11",
        "   :class: catalogue-table",
        "",
        "   * - id",
        "     - type",
        "     - quantities",
        "     - aperture",
        "     - mass",
        "     - H0, Om0",
        "     - z",
        "     - N",
        "     - status",
    ]
    for e in col:
        m = e.meta
        ap = m["aperture"]
        aps = ap["delta"] + ("" if ap["region"] == "sphere" else f" ({ap['region']})")
        qs = ", ".join(q + ("*" if q in m.get("derived_quantities", []) else "") for q in m["quantities"])
        zr = m["redshift"]
        L += [
            f"   * - :ref:`{e.id} <entry-{e.id}>`",
            f"     - {m['data_type']}",
            f"     - {_esc(qs)}",
            f"     - {aps}",
            f"     - {PROXY_SHORT.get(m['mass']['proxy'], m['mass']['proxy'])}",
            f"     - {m['cosmology']['H0']:g}, {m['cosmology']['Om0']:g}",
            f"     - {_zr(zr)}",
            f"     - {len(e) if isinstance(e, Dataset) else 'fit'}",
            f"     - :bdg-{STATUS_BADGE[m['status']]}:`{m['status']}`",
        ]
    (out / "catalogue_table.rst").write_text("\n".join(L) + "\n")
    n_sys = sum(len(e) for e in col if isinstance(e, Dataset))
    pubs = len({e.id.split("_")[0] for e in col})
    (out / "catalogue_stats.rst").write_text(
        f"The bundled collection currently holds **{len(col)} entries** from **{pubs} publications** "
        f"(**{n_sys:,} tabulated systems or bins**, plus {sum(1 for e in col if not isinstance(e, Dataset))} "
        f"fitted relations).\n"
    )


def write_assumptions(col, out: Path):
    """Markdown table of the per-entry assumptions (included by docs/homologation.md)."""
    from barycon.dataset import Dataset

    short = {
        "hydrostatic": "HSE",
        "weak_lensing": "WL",
        "xray_scaling_relation": "X-ray SR",
        "sz_scaling_relation": "SZ SR",
        "optical_scaling_relation": "optical SR",
        "dynamical": "dynamics",
        "abundance_matching": "AM",
        "simulation": "simulation",
        "mixed": "mixed (per row)",
    }
    lines = [
        "| id | $H_0$ [km s$^{-1}$ Mpc$^{-1}$] | $\\Omega_{\\rm m}$ | aperture | total mass | IMF | $z$ "
        "| status |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for e in col:
        m = e.meta
        cz, ap, zr = m["cosmology"], m["aperture"], m["redshift"]
        H0, Om = f"{cz['H0']:g}", f"{cz['Om0']:g}"
        if isinstance(e, Dataset) and len(e.row_cosmologies()) > 1:
            hs = sorted({f"{c['H0']:g}" for _, c in e.row_cosmologies()})
            oms = sorted({f"{c['Om0']:g}" for _, c in e.row_cosmologies()})
            H0, Om = "per row: " + ", ".join(hs), "per row: " + ", ".join(oms)
        apt = f"$r_{{{ap['delta']}}}$"
        if ap["region"] == "shell":
            apt = f"shell {ap.get('r_inner')}–{ap.get('r_outer')} $r_{{{ap['delta']}}}$"
        imf = (m.get("stellar") or {}).get("imf") or "–"
        f = lambda v: "?" if v is None else f"{v:g}"  # noqa: E731
        lines.append(
            f"| {{ref}}`{e.id} <entry-{e.id}>` | {H0} | {Om} | {apt} | "
            f"{short.get(m['mass']['proxy'], m['mass']['proxy'])} | {imf} | "
            f"{f(zr.get('min'))}–{f(zr.get('max'))} | {m['status']} |"
        )
    (out / "assumptions_table.md").write_text("\n".join(lines) + "\n")


def write_overview(col, out: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    for q, fn, uni in (("f_gas", "overview_f_gas.png", 0.157), ("f_star", "overview_f_star.png", None)):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            sub = col.filter(quantity=q, delta="500c", region="sphere").homogenize(cosmology="Planck18")
            fig, ax = plt.subplots(figsize=(7.5, 5.6), constrained_layout=True)
            sub.plot(q, ax=ax, universal=uni)
            if q == "f_gas":
                ax.set_ylim(0, 0.25)
                ax.set_xlim(10**12.5, 4e15)
            else:
                ax.set_yscale("log")
        fig.savefig(out / fn, dpi=120)
        plt.close(fig)


def generate(app):
    import barycon as bc

    docs = Path(app.srcdir)
    out = docs / "generated"
    (out / "entries" / "_fig").mkdir(parents=True, exist_ok=True)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        col = bc.load(include_pending=True)
    for old in (out / "entries").glob("*.rst"):  # pages of entries that no longer exist
        if old.stem not in col:
            try:
                old.unlink()
            except OSError:
                logger.warning(f"barycon_docgen: could not remove stale page {old}")
    write_schema_fields(out)
    bib = _bib_blocks(bc.data_dir() / "references.bib")
    for e in col:
        write_entry_page(e, out, bib, set(col.ids))
    write_catalogue(col, out)
    write_assumptions(col, out)
    if not app.config.barycon_skip_figures:
        write_overview(bc.load(), out)
    logger.info(f"barycon_docgen: generated pages for {len(col)} entries")


def _missing_reference(app, env, node, contnode):
    """Resolve ``barycon.X`` (re-exported names) to the module where X is defined."""
    if node.get("refdomain") != "py":
        return None
    target = node.get("reftarget", "")
    parts = target.split(".")
    if len(parts) < 2 or parts[0] != "barycon":
        return None
    import barycon

    obj = getattr(barycon, parts[1], None)
    mod = getattr(obj, "__module__", None)
    if not mod or not mod.startswith("barycon") or mod == "barycon":
        return None
    new = ".".join([mod, parts[1]] + parts[2:])
    domain = env.get_domain("py")
    return domain.resolve_xref(env, node["refdoc"], app.builder, node["reftype"], new, node, contnode)


def _drop_builtin_docstrings(app, what, name, obj, options, lines):
    """Module constants (dicts, lists) would otherwise show the docstring of ``dict``/``list``."""
    if what in ("data", "attribute") and lines:
        tdoc = (type(obj).__doc__ or "").strip()
        if tdoc and "\n".join(lines).strip().startswith(tdoc.splitlines()[0].strip()):
            lines[:] = []


# --------------------------------------------------------------------------------------------
# ``.. barycon-run::`` : run example code at build time, show the code, its output and figures
# --------------------------------------------------------------------------------------------
_RUN_NAMESPACES: dict = {}


def _run_directive():
    import contextlib
    import io
    import traceback

    from docutils import nodes
    from docutils.parsers.rst import Directive, directives

    class BaryconRun(Directive):
        """Execute the code (one shared namespace per page) and show code, printed output and figures.

        Options: ``:hide-code:`` shows only the result; ``:width:`` of the figures (default 80%).
        """

        has_content = True
        option_spec = {"hide-code": directives.flag, "width": directives.unchanged}

        def run(self):
            import matplotlib

            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            env = self.state.document.settings.env
            docname = env.docname
            ns = _RUN_NAMESPACES.setdefault(docname, {"__name__": "__barycon_docs__"})
            code = "\n".join(self.content)
            buf = io.StringIO()
            plt.close("all")
            with warnings.catch_warnings(), contextlib.redirect_stdout(buf):
                warnings.simplefilter("ignore")
                try:
                    exec(compile(code, f"<{docname}>", "exec"), ns)
                except Exception:
                    logger.warning(
                        f"barycon-run in {docname} failed:\n{traceback.format_exc()}",
                        location=(docname, self.lineno),
                    )
            out_nodes = []
            if "hide-code" not in self.options:
                block = nodes.literal_block(code, code, language="python")
                out_nodes.append(block)
            text = buf.getvalue().rstrip()
            if text:
                res = nodes.literal_block(text, text, language="none")
                res["classes"].append("run-output")
                out_nodes.append(res)
            figdir = Path(env.srcdir) / "generated" / "run"
            figdir.mkdir(parents=True, exist_ok=True)
            n = env.new_serialno("barycon-run")
            for i, num in enumerate(plt.get_fignums()):
                fn = f"{docname.replace('/', '_')}_{n}_{i}.png"
                plt.figure(num).savefig(figdir / fn, dpi=110, bbox_inches="tight")
                img = nodes.image(uri=f"/generated/run/{fn}", width=self.options.get("width", "80%"))
                img["classes"].append("run-figure")
                out_nodes.append(img)
            plt.close("all")
            return out_nodes

    return BaryconRun


def _reset_namespace(app, env, docname):
    _RUN_NAMESPACES.pop(docname, None)


def setup(app):
    app.add_config_value("barycon_skip_figures", False, "env")
    app.add_directive("barycon-run", _run_directive())
    app.connect("env-purge-doc", _reset_namespace)
    app.connect("builder-inited", generate)
    app.connect("missing-reference", _missing_reference)
    app.connect("autodoc-process-docstring", _drop_builtin_docstrings)
    return {"version": "0.1", "parallel_read_safe": True}
