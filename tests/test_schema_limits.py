"""Schema documentation, cosmology names, relation components and upper/lower limits."""

import copy

import jsonschema
import numpy as np
import pytest

import barycon as bc
from barycon.dataset import Dataset, Relation
from barycon.schema import COMPONENT_SCHEMA, SCHEMA, check_entry


@pytest.fixture(scope="module")
def col():
    return bc.load()


# ------------------------------------------------------------- schema = documentation
def _walk(schema, prefix=""):
    for key, spec in schema["properties"].items():
        yield prefix + key, spec
        if "properties" in spec:
            yield from _walk(spec, prefix + key + ".")


@pytest.mark.parametrize("schema", [SCHEMA, COMPONENT_SCHEMA])
def test_every_field_is_documented(schema):
    missing = [p for p, spec in _walk(schema) if len(spec.get("description", "")) < 10]
    assert not missing, f"fields without a description: {missing}"


def test_schema_examples_are_valid():
    """Every example given for a field must itself pass that field's schema."""
    for path, spec in list(_walk(SCHEMA)) + list(_walk(COMPONENT_SCHEMA)):
        sub = {k: v for k, v in spec.items() if k not in ("properties", "required", "additionalProperties")}
        for ex in spec.get("examples", []):
            jsonschema.validate(ex, sub)


# ------------------------------------------------------------- cosmology.name
def test_converted_entry_round_trips(col, tmp_path):
    e = col["Arnaud2007"].to_cosmology("Planck18")
    assert e.meta["cosmology"]["name"] == "Planck18"
    bc.validate_meta(e.meta)
    e.write(tmp_path / "Arnaud2007.ecsv")
    back = bc.read_entry(tmp_path / "Arnaud2007.ecsv")
    assert back.cosmology.name == "Planck18"
    assert check_entry(back) == []
    np.testing.assert_allclose(back._col("M_500c"), e._col("M_500c"), rtol=1e-5)


def test_cosmology_name_must_match_numbers(col):
    meta = copy.deepcopy(col["Arnaud2007"].meta)
    meta["cosmology"]["name"] = "WMAP9"  # H0=69.32, Om0=0.2865 vs stored 70, 0.3
    msgs = " | ".join(check_entry(Dataset(col["Arnaud2007"].table, meta)))
    assert "H0" in msgs and "Om0" in msgs
    meta["cosmology"]["name"] = "NotACosmology"
    assert "not an astropy realisation" in " ".join(check_entry(Dataset(col["Arnaud2007"].table, meta)))


def test_write_refuses_invalid_metadata(col, tmp_path):
    e = copy.deepcopy(col["Arnaud2007"])
    e.meta["status"] = "great"
    with pytest.raises(jsonschema.ValidationError):
        e.write(tmp_path / "x.ecsv")
    assert not (tmp_path / "x.ecsv").exists()


# ------------------------------------------------------------- relation components
def test_components_are_validated(col):
    rel = col["Popesso2024"]
    bad = copy.deepcopy(rel.components)
    bad[0]["norm"] = -0.1
    bad[0]["mass_range"] = [1e15, 1e13]
    bad[0]["pivot"] = 1e14  # typo for pivot_mass -> unknown key
    msgs = " | ".join(check_entry(Relation(bad, copy.deepcopy(rel.meta), validate=False)))
    for needle in ["norm", "mass_range", "pivot"]:
        assert needle in msgs, (needle, msgs)
    with pytest.raises(jsonschema.ValidationError):
        Relation(bad, copy.deepcopy(rel.meta), validate=True)


# ------------------------------------------------------------- upper / lower limits
@pytest.fixture()
def with_limits(col):
    base = col["Arnaud2007"]
    t = base.table.copy()
    flags = [""] * len(t)
    flags[0], flags[1] = "upper", "lower"
    t["f_gas_limit"] = flags
    for c in ("f_gas_lo", "f_gas_hi"):
        t[c][:2] = np.nan
    meta = copy.deepcopy(base.meta)
    meta["limits"] = {"confidence": 0.95, "note": "test"}
    return Dataset(t, meta)


def test_limits_are_valid_entries(with_limits):
    assert check_entry(with_limits) == []
    d = with_limits.get("f_gas")
    assert list(d["limit"][:2]) == ["upper", "lower"] and set(d["limit"][2:]) == {""}


def test_limits_checks(with_limits):
    no_meta = Dataset(with_limits.table, {k: v for k, v in with_limits.meta.items() if k != "limits"})
    assert any("limits" in m for m in check_entry(no_meta))
    t = with_limits.table.copy()
    t["f_gas_limit"][2] = "below"
    assert any("'below'" in m for m in check_entry(Dataset(t, with_limits.meta)))
    t = with_limits.table.copy()
    t.remove_column("f_gas_limit")
    assert any("no `<quantity>_limit`" in m for m in check_entry(Dataset(t, with_limits.meta)))


def test_limits_excluded_from_fit(with_limits):
    res = bc.fit(with_limits, "power_law")
    assert res.n == len(with_limits) - 2
    assert any("2 upper/lower limits excluded" in n for n in res.notes)


def test_limits_converted_with_the_rest(col, with_limits):
    p18 = with_limits.to_cosmology("Planck18")
    ref = col["Arnaud2007"].to_cosmology("Planck18")
    np.testing.assert_allclose(p18._col("f_gas"), ref._col("f_gas"))  # limits scaled like measurements
    assert list(p18.get("f_gas")["limit"][:2]) == ["upper", "lower"]


def test_limit_arrows_point_the_right_way(with_limits):
    import matplotlib

    matplotlib.use("Agg")
    ax = with_limits.plot("f_gas", h_units=False)
    arrows = [a for a in ax.texts if hasattr(a, "xyann")]
    assert len(arrows) == 2
    up_lim, lo_lim = arrows
    assert up_lim.xy[1] < up_lim.xyann[1]  # upper limit: arrow points down
    assert lo_lim.xy[1] > lo_lim.xyann[1]  # lower limit: arrow points up
    # limit rows keep their (horizontal) mass error bars
    from matplotlib.collections import LineCollection

    hbars = [
        seg
        for c in ax.collections
        if isinstance(c, LineCollection)
        for seg in c.get_segments()
        if abs(seg[0][1] - seg[-1][1]) < 1e-12
    ]
    assert len(hbars) == len(with_limits)


# ------------------------------------------------------------- needs_check marker
def test_needs_check_marked_in_legend(col):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sel = col.filter(ids=["Arnaud2007", "Khalil2026", "Grandis2024", "Popesso2024"], quantity="f_gas")
    ax = sel.plot("f_gas")
    labels = {t.get_text() for leg in ax.figure.legends for t in leg.get_texts()}
    assert {"Arnaud+07", "Khalil+26", "Grandis+24", "Popesso+24 (fit) (?)"} <= labels
    plt.close("all")
    ax = sel.plot("f_gas", mark_needs_check=False)
    labels = {t.get_text() for leg in ax.figure.legends for t in leg.get_texts()}
    assert not any("(?)" in lab for lab in labels)
    plt.close("all")


# ------------------------------------------------------------- show_in_plots
def test_hidden_entries_not_plotted(col):
    import warnings

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    assert col["Akino2022_clusters"].meta["show_in_plots"] is False
    sel = col.filter(ids=["Akino2022_clusters", "Akino2022_relation"], quantity="f_gas")
    ax = sel.plot("f_gas")
    labels = {t.get_text() for leg in ax.figure.legends for t in leg.get_texts()}
    assert labels == {"Akino+22 (fit)"}
    plt.close("all")
    ax = sel.plot("f_gas", include_hidden=True)
    labels = {t.get_text() for leg in ax.figure.legends for t in leg.get_texts()}
    assert len(labels) == 2 and "Akino+22 (fit)" in labels
    plt.close("all")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        col.filter(ids=["Akino2022_clusters"]).plot("f_gas")
    assert any("show_in_plots" in str(x.message) for x in w)
    plt.close("all")


# ------------------------------------------------------------- status and per-row cosmology
def test_status_is_verified_or_needs_check(col):
    assert {e.meta["status"] for e in col} <= {"verified", "needs_check"}
    assert not any("verified_by" in e.meta for e in col)
    meta = copy.deepcopy(col["Arnaud2007"].meta)
    meta["status"] = "unverified"
    with pytest.raises(jsonschema.ValidationError):
        bc.validate_meta(meta)


def test_per_row_cosmology(col):
    g = col["Grandis2024"]
    groups = g.row_cosmologies()
    assert len(groups) == 3 and sum(m.sum() for m, _ in groups) == len(g)
    # eFEDS pivot: 2e14 Msun for h = 0.7 is the published 1.4e14 h^-1 Msun
    names = list(g.table["name"])
    assert np.isclose(g.get("f_gas", h_units=True)["M"][names.index("eFEDS")], 1.4e14)
    # each row converted from its own cosmology: SPT (h = 0.68) moves less than the h = 0.7 rows
    p = g.to_cosmology("Planck18")
    ratio = p._col("f_gas") / g._col("f_gas")
    assert ratio[names.index("SPT")] < ratio[names.index("eFEDS")]
    assert np.allclose(p._col("H0"), p.cosmology.H0.value)
    # a single-cosmology entry is unaffected
    assert len(col["Arnaud2007"].row_cosmologies()) == 1


def test_default_cut_bulbul():
    import barycon as bc
    from barycon.schema import select_mask

    cut = bc.load()["Bulbul2024"]
    full = bc.load(apply_default_cuts=False)["Bulbul2024"]
    assert len(full) == 10440
    assert len(cut) == int((np.asarray(full.table["pcont"]) < 0.5).sum()) < len(full)
    assert any("pcont < 0.5" in h for h in cut.history)
    both = full.select("(pcont < 0.5) & (ext_like > 6)")
    assert len(both) < len(cut)
    for bad in ("__import__('os')", "pcont.max() > 0", "nocol > 1", "pcont"):
        with pytest.raises((ValueError, KeyError)):
            select_mask(full.table, bad)


def test_added_columns():
    import barycon as bc

    col = bc.load()
    assert "name" in col["Wicker2023"].table.colnames
    assert len(col["Landry2013"]) == 35 and np.isfinite(col["Landry2013"].table["z"]).all()
    assert col["Akino2022_clusters"].meta["status"] == "verified"
