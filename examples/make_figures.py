"""Reproduce the figures of the README and of the JOSS paper.

    python examples/make_figures.py [OUTDIR]

The two paper figures (gas and stellar fractions at r500c) are written once, to
``paper/``, and the README shows those same files. The other figures go to OUTDIR
(default ``docs/figures``).
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import barycon as bc  # noqa: E402

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/figures")
OUT.mkdir(parents=True, exist_ok=True)
PAPER = Path(__file__).resolve().parents[1] / "paper"
plt.rcParams.update({"font.size": 11, "axes.labelsize": 12, "xtick.top": True, "ytick.right": True})

from astropy.cosmology import Planck18  # noqa: E402
FB = Planck18.Ob0 / (Planck18.Om0 - Planck18.Onu0)  # baryons / cold matter

col = bc.load()

# Paper figures: full text width of the JOSS template (~13.6 cm) and 10 pt text, so that
# labels, ticks and legends print at the size of the body text.
TEXTWIDTH = 5.36  # inches
# Plain matplotlib look (style "default", so a local matplotlibrc does not leak in), axis labels a
# bit larger than the rest, and ticks on all four sides.
PAPER_RC = {"font.size": 10, "axes.labelsize": 12, "xtick.labelsize": 10, "ytick.labelsize": 10,
            "legend.fontsize": 10, "legend.title_fontsize": 10, "mathtext.fontset": "dejavusans",
            "font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans"], "text.usetex": False,
            "xtick.top": True, "ytick.right": True}


def save_paper(fig, name):
    """Figures of the JOSS paper: one copy, in paper/, also shown in the README."""
    PAPER.mkdir(exist_ok=True)
    fig.savefig(PAPER / name, dpi=300)


# Entries left out of the f_gas figures: individual WL masses with errors comparable to the masses
# swamp the plot; the fitted relation of the same paper (Akino2022_relation) is shown instead.
NOT_PLOTTED = ["Akino2022_clusters"]

# ------------------------------------------------------------------ gas, r500c
gas = col.filter(quantity="f_gas", delta="500c", region="sphere").homogenize("Planck18")
gas = bc.Collection([e for e in gas if e.id not in NOT_PLOTTED])
with plt.style.context("default"), plt.rc_context(PAPER_RC):
    fig, ax = plt.subplots(figsize=(TEXTWIDTH, 5.6), layout="constrained")
    gas.plot("f_gas", ax=ax, universal=FB, legend_ncol=4)
    ax.set_xlim(10**12.5, 3e15)
    ax.set_ylim(0, 0.25)
    save_paper(fig, "gas_fractions_500c.png")

# --------------------------------------------------------------- stars, r500c
stars = col.filter(quantity="f_star").homogenize("Planck18", imf="chabrier")
st500 = []
for e in stars:
    if e.aperture["delta"] == "500c":
        st500.append(e)
    else:  # Reyes2012: isolated central galaxies -> essentially all stars in the central galaxy
        st500.append(e.to_delta("500c", f_bcg=lambda M: 0.99 * np.ones_like(M)))
st500 = bc.Collection(st500)
with plt.style.context("default"), plt.rc_context(PAPER_RC):
    fig, ax = plt.subplots(figsize=(TEXTWIDTH, 4.6), layout="constrained")
    st500.plot("f_star", ax=ax, proxy_legend_loc="lower center", legend_ncol=4)
    ax.set_yscale("log")
    ax.set_xlim(5e10, 3e15)
    ax.set_ylim(2e-3, 0.1)
    save_paper(fig, "stellar_fractions_500c.png")

# ------------------------------------------------------------ gas versus z
fig, ax = plt.subplots(figsize=(10, 7.5), constrained_layout=True)
gas.filter(data_type="points").plot("f_gas", ax=ax, x="z", universal=FB)
ax.set_ylim(0, 0.25)
fig.savefig(OUT / "gas_fractions_z.png", dpi=160)

# ----------------------------------------------------------- fitting example
hse = gas.filter(ids=["Vikhlinin2006", "Arnaud2007", "Sun2009", "Wicker2023", "Ettori2010"])
fit_ls = hse.fit("saturating")
fit_sc = hse.fit("saturating", scatter=True)
print(fit_ls.summary(), fit_sc.summary(), sep="\n")
fig, ax = plt.subplots(figsize=(10, 7.5), constrained_layout=True)
hse.plot("f_gas", ax=ax, universal=FB)
fit_ls.plot(ax=ax, color="#52514e", ls="--", label="saturating, least squares")
fit_sc.plot(ax=ax, color="#0b0b0b", label=rf"saturating + {100 * fit_sc.scatter:.0f}% intrinsic scatter")
ax.legend(fontsize=7, ncol=2, frameon=False, loc="lower right")
ax.set_xlim(10 ** 12.8, 3e15)
ax.set_ylim(0, 0.25)
ax.set_title("Fitting hydrostatic samples (Planck18): with and without intrinsic scatter", fontsize=11)
fig.savefig(OUT / "fit_example.png", dpi=160)

# --------------------------------------------- explicit aperture choice: r200c
fig, ax = plt.subplots(figsize=(10, 7.5), constrained_layout=True)
g200 = gas.filter(data_type="points").to_delta("200c", eta_gas=0.3)
g200 = bc.Collection(list(g200) + [col["Popesso2024_200c"].to_cosmology("Planck18"),
                                   col["Khalil2026_200c"].to_cosmology("Planck18")])
g200.plot("f_gas", ax=ax, universal=FB)
ax.set_xlim(10**12.5, 4e15)
ax.set_ylim(0, 0.25)
ax.set_title(r"Gas fractions moved to $r_{200c}$ assuming $f_{\rm gas}(<r)\propto r^{0.3}$ "
             "(a user choice, not a default)", fontsize=11)
fig.savefig(OUT / "gas_fractions_200c_eta0.3.png", dpi=160)

print("figures written to", OUT)
