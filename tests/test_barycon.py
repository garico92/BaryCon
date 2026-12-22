import numpy as np
import pytest

import barycon as bc
from barycon import conversions as cv
from barycon.dataset import Dataset


@pytest.fixture(scope="module")
def col():
    return bc.load()


# --------------------------------------------------------------------- data
def test_all_entries_valid_and_unique(col):
    ids = [e.id for e in col]
    assert len(ids) == len(set(ids))
    for e in col:
        bc.validate_meta(e.meta)
        assert e.path.stem == e.id, "file name must equal the entry id"


def test_every_entry_has_required_columns(col):
    for e in col:
        if isinstance(e, Dataset):
            mc = e.meta["mass"]["column"]
            assert mc in e.table.colnames, (e.id, mc)
            for q in e.quantities:
                assert q in e.table.colnames, (e.id, q)
                f = np.asarray(e.table[q], float)
                assert np.nanmax(f) < 1.0 and np.nanmin(f) > 0, (e.id, q)
            M = np.asarray(e.table[mc], float)
            assert 1e9 < np.nanmedian(M) < 1e16, (e.id, "mass units?")
        else:
            for c in e.components:
                assert c["quantity"] in e.quantities


def test_bibtex_for_every_entry(col):
    bib = col.bibtex()
    for e in col:
        assert e.id.split("_")[0] in bib, f"missing BibTeX for {e.id}"


# -------------------------------------------------------------- conversions
def test_pure_h_change_is_exact():
    f = cv.cosmology_factors(0.3, {"H0": 70, "Om0": 0.3}, {"H0": 67.66, "Om0": 0.3})
    r = 70 / 67.66
    assert np.allclose(f["aperture_ratio"], 1.0)
    assert np.allclose(f["mass"], r)          # M ∝ h^-1
    assert np.allclose(f["f_gas"], r**1.5)    # f_gas ∝ h^-3/2
    assert np.allclose(f["f_star"], r)        # f_star ∝ h^-1


def test_omega_m_change_small_at_low_z():
    f = cv.cosmology_factors(0.05, {"H0": 70, "Om0": 0.3}, {"H0": 70, "Om0": 0.25})
    assert abs(f["mass"][0] - 1) < 0.01 and abs(f["f_gas"][0] - 1) < 0.01


_FID = {"H0": 70, "Om0": 0.3}


def test_pure_h_change_moves_aperture_when_mass_not_linear_in_distance():
    # SZ-pressure + X-ray-density hydrostatic masses: p_M = 1/2, so t != 1 even for h alone
    s = 70 / 67.66
    f = cv.cosmology_factors(0.3, _FID, {"H0": 67.66, "Om0": 0.3}, mass_distance_exponent=0.5, alpha_M=0.9)
    t = s ** (-0.5 / 2.1)
    assert np.allclose(f["aperture_ratio"], t)
    assert np.allclose(f["mass"], s**0.5 * t**0.9)
    assert np.allclose(f["f_gas"], s**2.0 * t**0.3)


def test_reference_density_follows_delta():
    new = {"H0": 70, "Om0": 0.35}
    # pure h: t = 1 for critical, mean and virial definitions alike
    for d in ("500c", "200m", "vir"):
        f = cv.cosmology_factors(0.5, _FID, {"H0": 67.66, "Om0": 0.3}, delta=d)
        assert np.allclose(f["aperture_ratio"], 1.0)
    # Omega_m change: 200m uses rho_m = Om(z) rho_c, not rho_c
    fc = cv.cosmology_factors(1.0, _FID, new, delta="200c", alpha_M=0.9)
    fm = cv.cosmology_factors(1.0, _FID, new, delta="200m", alpha_M=0.9)
    s = fm["distance_ratio"]
    t_m = (s**-2 * 0.3 / 0.35) ** (1 / 2.1)  # rho_m ∝ Om0 h^2 (1+z)^3
    assert np.allclose(fm["aperture_ratio"], t_m)
    assert not np.allclose(fc["aperture_ratio"], fm["aperture_ratio"], rtol=1e-3)


def test_power_law_aperture_matches_exact_nfw():
    from scipy.optimize import brentq
    m = lambda x: np.log1p(x) - x / (1 + x)  # noqa: E731
    new = {"H0": 70, "Om0": 0.35}
    for z, c500 in [(1.0, 2.0), (2.0, 4.0)]:
        alpha = c500**2 / ((1 + c500) ** 2 * m(c500))
        f = cv.cosmology_factors(z, _FID, new, alpha_M=alpha)
        s = f["distance_ratio"][0]
        rr = cv.delta_threshold("500c", z, new)[0] / cv.delta_threshold("500c", z, _FID)[0]
        t = brentq(lambda t: m(c500 * t) / m(c500) - s**2 * rr * t**3, 0.5, 2.0)
        assert abs(f["mass"][0] / (s * m(c500 * t) / m(c500)) - 1) < 3e-4


def test_nfw_mass_slope():
    m = lambda x: np.log1p(x) - x / (1 + x)  # noqa: E731
    # at 200c with a given c200 the slope is analytic
    assert np.allclose(cv.nfw_mass_slope(1e14, 0.0, "200c", "Planck18", c=4.0), 16 / (25 * m(4.0)))
    # Duffy+08: slope at r500c between 0.7 and 1.05, decreasing concentration -> steeper with mass
    sl = cv.nfw_mass_slope(np.array([1e13, 1e14, 1e15]), 0.1, "500c", "Planck18")
    assert np.all((sl > 0.7) & (sl < 1.05)) and sl[0] < sl[2]
    f = cv.cosmology_factors([0.1, 0.1], _FID, "Planck18", mass=[1e13, 1e15])
    assert np.allclose(f["alpha_M"], cv.nfw_mass_slope([1e13, 1e15], 0.1, "500c", _FID))


def test_scaling_relation_E_exponent_and_calibration_redshift():
    new = {"H0": 70, "Om0": 0.35}
    z = 0.8
    R = np.sqrt(0.35 * (1 + z) ** 3 + 0.65) / np.sqrt(0.3 * (1 + z) ** 3 + 0.7)
    f0 = cv.cosmology_factors(z, _FID, new, alpha_M=0.9)
    f1 = cv.cosmology_factors(z, _FID, new, alpha_M=0.9, mass_E_exponent=-1.0)
    assert np.allclose(f1["Q"], f0["Q"] / R)
    # calibration at the object't redshift: the relation moves like a direct mass, Q = lambda
    f2 = cv.cosmology_factors(z, _FID, new, alpha_M=0.9, mass_distance_exponent=1.4,
                              mass_E_exponent=-1.0, mass_calibration_redshift=z)
    assert np.allclose(f2["Q"], f0["distance_ratio"]) and np.allclose(f2["mass"], f0["mass"])
    # a pure-h change never sees E(z)
    f3 = cv.cosmology_factors(z, _FID, {"H0": 67.66, "Om0": 0.3}, mass_E_exponent=-1.0)
    assert np.allclose(f3["aperture_ratio"], 1.0)


def test_gas_distance_exponent_from_metadata(col):
    d = col["Vikhlinin2006"]
    s = d.cosmology.h / 0.6766
    tgt = {"H0": 67.66, "Om0": d.meta["cosmology"]["Om0"], "Ode0": 1 - d.meta["cosmology"]["Om0"]}
    x = d.to_cosmology(tgt)
    d2 = d._copy()
    d2.meta["gas"] = {"distance_exponent": 2.0}  # SZ-derived gas densities
    y = d2.to_cosmology(tgt)
    assert np.allclose(np.asarray(x.table["f_gas"]) / np.asarray(d.table["f_gas"]), s**1.5, rtol=1e-6)
    assert np.allclose(np.asarray(y.table["f_gas"]) / np.asarray(d.table["f_gas"]), s**1.0, rtol=1e-6)
    assert "p_gas=2.0" in y.history[-1]


def test_nfw_round_trip_and_known_ratio():
    M = np.array([1e13, 1e14, 1e15])
    m500 = cv.convert_mass_definition(M, 0.0, "200c", "500c", "Planck18")
    back = cv.convert_mass_definition(m500, 0.0, "500c", "200c", "Planck18")
    assert np.allclose(back, M, rtol=1e-4)
    # c200=5 -> c500≈3.31, M500/M200 = 2.5 (c500/c200)^3 ≈ 0.722
    r = cv.convert_mass_definition(1e14, 0.0, "200c", "500c", "Planck18", c=5.0)[0] / 1e14
    assert abs(r - 0.722) < 0.003


def test_hse_bias_identity():
    f = cv.hse_bias_factors(0.0)
    assert np.isclose(f["mass"], 1) and np.isclose(f["f_gas"], 1)


def test_imf_factor():
    assert np.isclose(cv.imf_factor("salpeter", "chabrier"), 0.63)
    assert np.isclose(cv.imf_factor("chabrier", "chabrier"), 1.0)


# ---------------------------------------------------------------- datasets
def test_cosmology_round_trip(col):
    d = col["Vikhlinin2006"]
    back = d.to_cosmology("Planck18").to_cosmology(d.meta["cosmology"])
    assert np.allclose(back.table["f_gas"], d.table["f_gas"], rtol=1e-6)
    assert np.allclose(back.table["M_500c"], d.table["M_500c"], rtol=1e-6)
    assert len(d.to_cosmology("Planck18").history) == 1


def test_aperture_conversion_requires_explicit_model(col):
    d = col["Arnaud2007"]
    with pytest.raises(ValueError):
        d.to_delta("200c")
    m = d.to_delta("200c", masses_only=True)
    assert np.all(m.table["M_200c"] > d.table["M_500c"])
    g = d.to_delta("200c", eta_gas=0.3)
    assert np.all(g.table["f_gas"] > d.table["f_gas"])


def test_shell_cannot_be_converted(col):
    with pytest.raises(ValueError):
        col["Mantz2022"].to_delta("500c", eta_gas=0.3)


def test_filter_excludes_derived(col):
    gas = col.filter(quantity="f_gas", delta="500c")
    assert "Giodini2009" not in gas and "Vikhlinin2006" in gas
    assert "Giodini2009" in col.filter(quantity="f_gas", exclude_derived=False)


def test_to_table(col):
    t = col.filter(quantity="f_gas", delta="500c", data_type="points").to_table("f_gas", h_units=True)
    assert {"M", "f", "id"} <= set(t.colnames) and len(t) > 100


# --------------------------------------------------------------- relations
def test_write_keeps_non_ascii_as_utf8(col, tmp_path):
    # astropy and PyYAML escape non-ASCII metadata ("Aric\\xF2"); the writers store it as UTF-8
    col["Sun2009"].write(tmp_path / "x.ecsv")
    txt = (tmp_path / "x.ecsv").read_text(encoding="utf-8")
    assert "G. Aricò" in txt and "\\xF2" not in txt
    col["Popesso2024"].write(tmp_path / "p.yaml")
    assert "G. Aricò" in (tmp_path / "p.yaml").read_text(encoding="utf-8")


def test_popesso_matches_digitised_fit(col):
    r = col["Popesso2024"]
    M = np.array([1e13, 1e14, 3e14])
    # published A of Eq. 4 with the slope refitted to the best-fit curve of Fig. 8 (0.39 is rounded)
    assert np.allclose(r.evaluate(M, "f_gas"), 2.23e-7 * M**0.3883, rtol=1e-4)
    # within the rounding of the published slope, f_gas = 2.23e-7 M^0.39 (5.6% higher at 1e14)
    assert np.allclose(r.evaluate(M, "f_gas"), 2.23e-7 * M**0.39, rtol=0.07)
    lo, mid, hi = r.evaluate(np.array([1e15]), "f_gas", n_samples=4000)
    assert (hi - lo)[0] / mid[0] < 0.3  # error band anchored at the 1e14 pivot, not at M = 1 Msun


def test_relation_cosmology_shift(col):
    r = col["Akino2022_relation"]
    c = r.meta["cosmology"]
    # pure-h change (same Om0, Ode0 as the entry): exact scaling expected
    r2 = r.to_cosmology({"H0": 67.66, "Om0": c["Om0"], "Ode0": c.get("Ode0", 1 - c["Om0"])})
    M = np.array([1e14])
    # f_gas at the *same physical* object must scale as (h_old/h_new)^1.5
    f_old = r.evaluate(M, "f_gas")
    f_new = r2.evaluate(M * 0.7 / 0.6766, "f_gas")
    assert np.allclose(f_new / f_old, (0.7 / 0.6766) ** 1.5, rtol=2e-3)


# ------------------------------------------------- regression tests (table reading)
def test_kravtsov_uses_true_m500(col):
    t = col["Kravtsov2018"].table
    a2142 = t[t["name"] == "A2142"][0]
    assert np.isclose(a2142["M_500c"], 11.96e14)


def test_ettori_total_mass_from_r500(col):
    t = col["Ettori2010"].table
    assert np.all(np.isfinite(t["z"])) and len(t) == 44


def test_vikhlinin_h072(col):
    """The journal version (ApJ 640, 691, Sect. 1) uses h = 0.72; the arXiv v1 used 0.71."""
    for i in ("Vikhlinin2006", "Vikhlinin2006_2500c"):
        assert col[i].meta["cosmology"]["H0"] == 72.0


def test_bulbul_units(col):
    M = np.asarray(col["Bulbul2024"].table["M_500c"])
    assert 5e13 < np.median(M) < 5e14


# ----------------------------------------------------------------- fitting
def test_power_law_recovers_truth():
    from astropy.table import Table
    rng = np.random.default_rng(3)
    M = 10 ** rng.uniform(13.5, 15, 200)
    f = 0.12 * (M / 3e14) ** 0.25
    err = 0.05 * f
    fobs = f * (1 + 0.05 * rng.standard_normal(M.size))
    t = Table({"M_500c": M, "f_gas": fobs, "f_gas_lo": err, "f_gas_hi": err})
    meta = dict(bc.load()["Arnaud2007"].meta, id="Mock2026")
    d = Dataset(t, meta)
    r = bc.fit(d, "power_law", pivot=3e14, h_units=False)
    assert abs(r.params["A"] - 0.12) < 3 * r.errors["A"] + 1e-3
    assert abs(r.params["beta"] - 0.25) < 3 * r.errors["beta"] + 1e-3
    assert 0.6 < r.chi2 / r.dof < 1.5


def test_fit_models(col):
    sel = col.filter(ids=["Wicker2023", "Arnaud2007"]).homogenize("Planck18")
    r = sel.fit("power_law", pivot=1e14)
    assert r.model == "power_law" and r.pivot == 1e14 and len(r.params) == 2
    r = sel.fit("saturating")
    assert r.model == "saturating" and r.errors["M_t"] > 0.01 * r.params["M_t"]
    r = sel.fit("double_power_law_z")
    assert len(r.params) == 5
    with pytest.raises(ValueError):
        sel.fit("no_such_model")


def test_fit_with_scatter_has_sane_chi2(col):
    sel = col.filter(ids=["Wicker2023", "Arnaud2007", "Sun2009", "Vikhlinin2006"]).homogenize("Planck18")
    r = sel.fit("power_law", scatter=True)
    assert 0.7 < r.chi2 / r.dof < 1.3 and 0.05 < r.scatter < 0.4


def test_fit_refuses_mixed_apertures(col):
    with pytest.raises(ValueError):
        col.filter(ids=["Vikhlinin2006", "Vikhlinin2006_2500c"]).fit()
    with pytest.raises(ValueError):
        col.filter(ids=["Mantz2022"]).fit()


# ------------------------------------------------------- dictionary interface
def test_baryonfractions_keyed_by_id(col):
    bf = bc.BaryonFractions()
    assert set(bf.gas_data) | set(bf.gas_fits) == {e.id for e in col if "f_gas" in e.quantities}
    assert set(bf.stellar_data) | set(bf.stellar_fits) == {e.id for e in col if "f_star" in e.quantities}
    for k in ("Arnaud2007", "Wicker2023", "Sun2009", "Vikhlinin2006", "Ettori2010", "Khalil2026"):
        d = bf.gas_data[k]
        assert {"M", "f_gas", "f_gas_err", "delta", "reference"} <= set(d) and d["delta"] == "500c"
        assert np.all(d["M"] > 1e12) and np.all(d["f_gas"] < 0.3)
    assert bf.stellar_data["Reyes2012"]["delta"] == "200c"
    assert {"M", "f_gas", "f_gas_m", "f_gas_p"} <= set(bf.gas_fits["Popesso2024"])
    res = bf.fit(["Wicker2023", "Arnaud2007"], model="saturating")
    assert res.popt.shape == (2,) and res.cov.shape == (2, 2)
    with pytest.raises(ValueError):
        bf.fit(["Wicker2023", "Vikhlinin2006_2500c"])  # mixed apertures
    with pytest.raises(ValueError):
        bf.plot(sources=["wicker_2022"])  # old-style keys are gone
    # Vikhlinin: h = 0.72 and Planck18 rescaling, f_gas ∝ h^-3/2
    expect = np.asarray(col["Vikhlinin2006"].table["f_gas"])[0] * (0.72 / bf.hubble) ** 1.5
    assert np.isclose(bf.gas_data["Vikhlinin2006"]["f_gas"][0], expect, rtol=5e-3)


def test_khalil_entries(col):
    for eid in ("Khalil2026", "Khalil2026_200c"):
        t = col[eid].table
        assert np.all(np.isfinite(t["z"])) and np.median(t["f_gas"]) < 0.1
    assert col["Khalil2026_200c"].delta == "200c"


def test_grandis_points_with_local_slopes():
    """Grandis+24 is stored as one point per survey at its pivot, with the local slope."""
    from barycon import Dataset
    e = bc.load()["Grandis2024"]
    assert isinstance(e, Dataset)
    d = e.get("f_star")
    assert len(d["M"]) == 2 and np.allclose(d["slope"], -0.2)
    assert set(e.get("f_gas")["proxy"]) == {"sz_scaling_relation", "xray_scaling_relation", "weak_lensing"}
    moved = e.to_delta("200c", eta_gas=0.3, f_bcg=lambda M: 0.5 * np.ones_like(M))
    assert not any(c.startswith("slope_") for c in moved.table.colnames)


def test_plot_collection_runs():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from barycon.plotting import dataset_color, short_label
    col = bc.load().filter(quantity="f_gas", delta="500c", region="sphere")
    fig, ax = plt.subplots(layout="constrained")
    col.plot("f_gas", ax=ax, universal=0.157)
    assert short_label(bc.load()["Landry2013_2500c"]) == "Landry+13"
    assert dataset_color(bc.load()["Landry2013_2500c"]) == dataset_color(bc.load()["Landry2013"])
    plt.close(fig)


# --- checks added after PR #1 (Akino2022 points) -------------------------------

def test_check_entry_clean(col):
    from barycon.schema import check_entry
    ids = [e.id for e in col]
    for e in col:
        others = [i for i in ids if i != e.id]
        assert check_entry(e, other_ids=others) == [], e.id


def test_templates_validate():
    """CI also runs `barycon validate templates/*`: the templates must pass every check."""
    from pathlib import Path
    from barycon.schema import check_entry
    templates = sorted((Path(__file__).resolve().parents[1] / "templates").glob("*_template.*"))
    assert templates
    for f in templates:
        e = bc.read_entry(f, validate=True)
        assert check_entry(e) == [], f.name


def test_no_duplicate_bibtex_keys():
    import re
    bib = (bc.data_dir() / "references.bib").read_text()
    keys = re.findall(r"^@\w+\{([^,]+),", bib, flags=re.M)
    dups = sorted({k for k in keys if keys.count(k) > 1})
    assert not dups, f"duplicate BibTeX keys: {dups}"


def test_validator_catches_common_mistakes(col, tmp_path):
    """The mistakes in the first version of PR #1 must all be reported."""
    import copy
    import jsonschema
    from barycon.schema import check_entry

    good = col["Mulroy2019"]
    # unquoted comma in a YAML flow mapping -> stray key in `mass`
    meta = copy.deepcopy(good.meta)
    meta["mass"]["not bias corrected WL"] = None
    with pytest.raises(jsonschema.ValidationError):
        bc.validate_meta(meta)

    meta = copy.deepcopy(good.meta)
    meta["id"] = "Mulroy2019"  # collides with the installed entry
    meta["doi"] = "2019MNRAS.484...60M"  # bibcode in the doi field
    meta["mass"]["column"] = "M_500"  # not a column
    meta["redshift"]["min"] = 0.2  # table starts at z = 0.15
    bad = Dataset(good.table.copy(), meta, path=tmp_path / "Mulroy_2019.ecsv")
    msgs = " | ".join(check_entry(bad, other_ids=["Mulroy2019"]))
    for needle in ["file name", "already used", "doi", "mass.column", "redshift"]:
        assert needle in msgs, (needle, msgs)
