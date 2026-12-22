"""Tests for barycon.fraction_errors (linear error propagation of M_part / M_tot)."""
import numpy as np
import pytest

import barycon as bc


def test_symmetric_matches_quadrature():
    Mg, dMg = np.array([1e13, 3e13]), np.array([1e12, 6e12])
    M, dM = np.array([1e14, 2e14]), np.array([2e13, 2e13])
    f, lo, hi = bc.fraction_errors(Mg, dMg, M, dM)
    expected = (Mg / M) * np.sqrt((dMg / Mg) ** 2 + (dM / M) ** 2)
    assert np.allclose(f, Mg / M)
    assert np.allclose(lo, expected) and np.allclose(hi, expected)


def test_asymmetric_pairing():
    # f falls as M_tot grows: the upper error of M_tot drives the lower error of f
    f, lo, hi = bc.fraction_errors(1e13, 0.0, 1e14, (0.0, 2e13))
    assert lo == pytest.approx(0.1 * 0.2) and hi == 0.0
    # while the errors of M_part keep their side
    f, lo, hi = bc.fraction_errors(1e13, (1e12, 2e12), 1e14, 0.0)
    assert lo == pytest.approx(0.01) and hi == pytest.approx(0.02)


def test_bad_tuple():
    with pytest.raises(ValueError):
        bc.fraction_errors(1.0, (0.1, 0.2, 0.3), 10.0, 1.0)


def test_akino_clusters_reproducible_from_stored_masses():
    t = bc.load()["Akino2022_clusters"].table
    f, lo, hi = bc.fraction_errors(t["M_gas_500c"], (t["M_gas_500c_lo"], t["M_gas_500c_hi"]),
                                   t["M_500c"], (t["M_500c_lo"], t["M_500c_hi"]))
    # stored values are rounded to 6 decimals
    assert np.allclose(t["f_gas"], f, atol=1e-6, rtol=0)
    assert np.allclose(t["f_gas_lo"], lo, atol=1e-6, rtol=0)
    assert np.allclose(t["f_gas_hi"], hi, atol=1e-6, rtol=0)
