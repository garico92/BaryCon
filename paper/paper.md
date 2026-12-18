---
title: 'BaryCon: an open, community-maintained collection of gas and stellar fractions in galaxy groups and clusters'
tags:
  - Python
  - astronomy
  - cosmology
  - galaxy clusters
  - baryonic feedback
authors:
  - name: Giovanni Aricò
    orcid: 0000-0002-2802-2928
    equal-contrib: true
    affiliation: "1"
  - name: Marian Douspis
    orcid: 0000-0003-4203-3954
    equal-contrib: true
    affiliation: "2, 3"
affiliations:
 - name: Istituto Nazionale di Fisica Nucleare, Sezione di Bologna, viale Berti-Pichat 6/2, 40127 Bologna, Italy
   index: 1
   ror: 00hx57361
 - name: Université Paris-Saclay, CNRS, Institut d'Astrophysique Spatiale, 91405 Orsay, France
   index: 2
 - name: Observatoire de Paris, PSL Research University, Sorbonne Université, CNRS, LUX, 75014 Paris, France
   index: 3
date: 6 November 2026
software_repository_url: https://github.com/garico92/BaryCon
bibliography: paper.bib
---

# Summary

Galaxy groups and clusters are made of dark matter, gas and stars. As the
largest virialised objects, they were long thought to retain the universal baryon fraction,
$\Omega_{\rm b}/\Omega_{\rm m}$. Observations and simulations instead show that the gas and
stellar fractions vary with halo mass and redshift. In massive galaxy clusters, the main cause is feedback
from active galactic nuclei, which pushes gas to the outskirts of haloes and beyond. In small galaxy groups, feedback from
supernovae might play an important role. New sensitive, multi-wavelength surveys now measure these fractions for large statistical samples and
constrain how they scale with mass and redshift.

[`BaryCon`](https://github.com/garico92/BaryCon) (*Baryon Constraints*) is a Python package and a curated, versioned collection of
published gas, stellar, central-galaxy and total baryon fractions, together with the fits
published for some samples. Each measurement is stored as published, with a
machine-readable record of the assumptions needed to interpret it. The package can select,
homogenise, plot and fit individual or combined datasets as a function of mass and
redshift (\autoref{fig:gas} and \autoref{fig:stars}). New measurements can be easily added by their authors without
writing any code.

![Gas fractions within $r_{500c}$ of the entries measured in that aperture, homogenised to the Planck 2018 cosmology [@Planck2020]. The individual HSC-XXL systems of @Akino2022, whose weak-lensing mass errors are comparable to the masses themselves, are not shown; their published fit is. Colours identify the publication and symbols how the total mass was obtained. Lines and bands show published fits (median and 68% interval). Short segments show the local slope of the fits compiled by @Grandis2024, evaluated at their pivot masses.\label{fig:gas}](gas_fractions_500c.png){ width=100% }

# Statement of need

Stage IV cosmological surveys such as *Euclid* [@Euclid2025] and the Rubin Observatory LSST [@Ivezic2019] will enable the exploitation of weak and strong gravitational lensing with unprecedented precision, over a new regime of scales and redshifts. This holds the promise of gaining physical insights on the nature of dark matter and dark energy, which still remain elusive. Our theoretical predictions for the cosmic matter distribution are heavily affected by poorly understood baryonic processes, such as feedback from active galactic nuclei and supernova-driven outflows. These are among the dominant systematics in lensing analyses.
The amplitude and shape of these effects are tightly linked to the baryon fractions in haloes [@vanDaalen2020; @Salcido:2023; @vanDaalen2026].
To correctly predict the baryonic impact on lensing, our models, such as hydrodynamical cosmological simulations [e.g. Magneticum, @Dolag2016; BAHAMAS, @McCarthy2017; FLAMINGO, @Schaye2023], and baryonification [@Schneider2015; @Arico2021; @Arico:2024; @Schneider2025], need to be calibrated to observations. The gas and stellar fractions of groups and clusters are among the most powerful ways to calibrate the baryonic feedback [@Kugel2023; @Grandis2024].

Published measurements are often difficult to compare at face value, as they differ in the assumed cosmology, the overdensity and aperture ($r_{2500c}$, $r_{500c}$, $r_{200c}$, or shells), the cluster selection, the total mass estimation (hydrostatic X-ray masses, weak lensing, Sunyaev–Zel'dovich
  or X-ray scaling relations, galaxy dynamics), the stellar initial mass function (IMF). Homogenising and correctly interpreting such different datasets is delicate and prone to errors.
A shared, reviewable and versioned library is therefore, in our opinion, a valuable resource for the community.

# State of the field

Gas and stellar fractions of groups and clusters are published sample by sample, each with its own selection, mass calibration and conventions, and only some studies fit them as a function of mass and redshift. Several works have assembled these measurements to calibrate hydrodynamical simulations or to infer the baryonic suppression of the matter power spectrum [@Eckert2021; @Kugel2023; @Grandis2024; @Kovac2025; @SalcidoMcCarthy2025; @Siegel2026]. These compilations, however, are frozen as figures or tables, already converted to a single cosmology and set of conventions, and cannot easily be inspected, extended or reused under different assumptions.

We are aware of public resources which serve related but different purposes. The observational comparison data of the SWIFT `velociraptor` package store each dataset with its citation, cosmology and free-text notes, but do not encode the conventions needed to homogenise them [@VelociraptorObsData]. The CoMaLit LC² catalogues homogenise the weak-lensing masses of clusters, but not their baryon content [@Sereno2015]. Our work is inspired by `CoReCon` [@Garaldi2023], a community-maintained collection of reionisation constraints, and by git-based community catalogues such as the Open Supernova Catalog [@Guillochon2017].

# Software design

`BaryCon` is built around the principle that each measurement should be coupled with the assumptions needed to interpret it. The package has three layers. First, each dataset is stored, exactly as published, in its own human-readable file, together with a structured description of how it was obtained. Second, three classes load these files and offer explicit transformations of cosmology, aperture, IMF and mass calibration. Third, two interfaces let users select, plot and fit the data. The package is written in pure Python and built on `numpy`, `scipy`, `astropy` [@Astropy2022], `colossus` [@Diemer2018] and `matplotlib`.

**Data storage and contributions.** Tabulated measurements are stored as ECSV files (columns with physical units and a YAML header in a single file), and published fits as YAML files with best-fit parameters, uncertainties and validity range. A JSON schema, checked in continuous integration, requires every entry to record the fiducial cosmology, overdensity and aperture, mass estimator, IMF, whether the intracluster light is included, redshift range, selection, table provenance, overlaps with other entries, caveats and a curation status. Masses are stored in $\mathrm{M}_\odot$ for the published cosmology, and uncertainties as positive 68% deltas. To add a measurement, a contributor fills in a template, checks it with `barycon validate` and opens a pull request on the public repository (<https://github.com/garico92/BaryCon>), which the maintainers compare with the original paper.

**Classes and transformations.** A `Dataset` holds a table of systems, a `Relation` a published fit, evaluated with Monte Carlo uncertainty bands, and a `Collection` any set of entries. `Dataset` and `Relation` share four transformations: `to_cosmology`, `to_delta`, `to_imf` and `apply_hse_bias`. Each returns a new object and appends a human-readable line to its history.

Cosmology rescaling is derived at fixed observables. Inside a fixed angle, the total mass
scales as $d_A$, the gas mass as $d_A^{5/2}$ and the stellar mass as $d_L^2$. The
overdensity radius is then re-solved for the new reference density (critical, mean or
virial), with the local slope of a Navarro–Frenk–White profile. The distance exponents of the
total and gas masses are part of each entry's metadata, because they depend on the method
(e.g. hydrostatic masses from SZ pressure scale as $d_A^{1/2}$). For masses linear in distance
and a change of $h$ alone this reduces exactly to $M\propto h^{-1}$,
$f_{\rm gas}\propto h^{-3/2}$ and $f_\star\propto h^{-1}$, and it remains accurate when
$\Omega_{\rm m}$ changes at high redshift.

Total masses are converted between overdensities assuming a Navarro–Frenk–White profile [@Navarro1997] with a
redshift-dependent concentration–mass relation [@Duffy2008, or any relation available in `colossus`]. Fractions are moved between apertures only
with a model the user states explicitly: a power law $f_{\rm gas}(<r)\propto r^{\eta}$ for
gas, and a central galaxy plus satellites tracing the dark matter for stars. Stellar masses are converted between IMFs with constant factors [@MadauDickinson2014], and the hydrostatic-bias correction rescales both the mass and the aperture.

**Interfaces.** A `Collection` can be filtered (by quantity, aperture, mass estimator, redshift or status), homogenised, plotted against mass or redshift, exported as one long table, and its sources returned as BibTeX. The `BaryonFractions` class exposes the same homogenised data as dictionaries of arrays, with plotting and fitting methods, for quick-look use.

**Fitting.** Selected samples can be fitted with three analytical forms:

$$f(M)=A\,x^{\beta},$$
$$f(M)=\frac{\Omega_{\rm b}}{\Omega_{\rm m}}\,\frac{x^{\beta}}{1+x^{\beta}},$$
$$f(M,z)=\frac{\epsilon}{2}\left(x^{\alpha}+x^{\beta}\right)\left[\frac{E(z)}{E(z_{\rm ref})}\right]^{\gamma},$$

with $x=M/M_{\rm p}$ and $z_{\rm ref}=0.3$. In the single power law the pivot mass $M_{\rm p}$ is fixed, because it is fully degenerate with the amplitude $A$. The fit uses weighted least squares or, optionally, a likelihood with a free fractional intrinsic
scatter and the propagated mass errors. Combined samples almost always need the scatter
term, otherwise the reduced $\chi^2$ is far above 1. The fit refuses to combine different
apertures and warns when mass estimators or cosmologies are mixed. The fit accounts for homogenization but does not include other effects, such as selection functions or redshift uncertainties, that may have been considered in the original publications. 

# Available data

The first release contains 26 entries from 20 publications [@Vikhlinin2006; @Arnaud2007; @Giodini2009; @Sun2009; @Ettori2010; @Zhang2011; @Reyes2012; @Gonzalez:2013; @Landry2013; @Sanderson2013; @Chiu2018; @Kravtsov2018; @Mulroy2019; @Akino2022; @Mantz2022; @Wicker:2023; @Bulbul2024; @Grandis2024; @Popesso2024; @Khalil2026]:

- 24 gas-fraction and 8 stellar-fraction entries (some hold both; \autoref{fig:stars});
- 3 entries that store a published scaling relation instead of individual systems: the best-fit parameters and uncertainties of @Akino2022 and of @Popesso2024, the latter at both $r_{500c}$ and $r_{200c}$;
- about 11,000 systems, spanning $10^{11}$–$10^{15.5}\,\mathrm{M}_\odot$ and $0<z<1.3$.

The compilation of @Grandis2024 is stored as one point per survey at the pivot mass of each fit, with its local slope.

![Stellar fractions within $r_{500c}$, homogenised to the Planck 2018 cosmology and to a Chabrier IMF [@Chabrier2003]. Colours and symbols as in \autoref{fig:gas}. The galaxy–galaxy lensing measurements of @Reyes2012, published at $r_{200c}$, are moved to $r_{500c}$ assuming that all stars are in the central galaxy.\label{fig:stars}](stellar_fractions_500c.png){ width=100% }

Many gas fractions rely on hydrostatic masses, which are biased low. This biases the
fractions measured within the corresponding $r_{500c}$: @Gonzalez:2013 estimated an 8% (3%)
decrease of the gas (stellar) fraction for a 15% mass bias. The data are stored uncorrected,
and `apply_hse_bias` applies such a correction with stated profile assumptions.

# Research impact statement

Baryon fractions are a key ingredient for understanding galaxy groups and clusters and their evolution. As some evidence accumulates for strong feedback that redistributes the gas in groups and clusters [@Schneider2022; @Hadzhiyska2025; @Kovac2025; @Bigwood2025; @Bucko2026; @Siegel2026], observational constraints on how the baryon fractions evolve with mass and redshift become increasingly important. They allow a calibration of our models and thus a correct marginalisation over baryonic effects, paramount to obtain unbiased parameter posteriors in cosmological analyses. In particular, the suppression of the small-scale matter power spectrum is tightly linked to the baryon content of haloes [@vanDaalen2020; @Debackere2020; @vanDaalen2026]. Several models of this suppression, essential for the analysis of upcoming weak-lensing surveys, take the baryon fractions as input or are calibrated on them [@Mead2021; @Arico2021; @Salcido:2023;  @Grandis2024; @Schaye2023]. The same quantities affect the halo mass function used in cluster-count cosmology [@Castro2021], and the thermal Sunyaev–Zel'dovich power spectrum through the gas pressure profiles [@Arico:2024; @Douspis:2026]. Studies of the hydrostatic mass bias and of gas depletion [@Bora:2021; @Wicker:2023; @Kim:2026] rely on the same kind of measurements.

With `BaryCon`, we aim to provide a versatile tool for all these analyses: an easy-to-use and flexible database that is continuously updated as new data become available. Each data release is versioned, so that analyses can cite the exact data they used, and each entry is marked `complete` once checked against its paper with nothing missing, or `incomplete`, with the open questions listed; authors are invited to check their own entries.  A pre-release of `BaryCon` has already been used to compare new constraints on baryonic feedback with the literature [@Bucko2026].

# AI usage disclosure

Generative AI tools (Claude by Anthropic) were used to assist in generating and testing parts of the software, as well as in editing the language of the manuscript. All AI-assisted contributions were reviewed and verified by the authors, who take full responsibility for the content of the manuscript and the software.

# Acknowledgements

We thank the authors of the original measurements for making their data public, and we
encourage future authors to add their values to the collection. We thank Adélie Gorce and
Laura Salvati for testing the package and for their support, and E. Garaldi for `CoReCon`,
which inspired its design. MD acknowledges the support of the French Agence Nationale de la
Recherche (ANR), under grant ANR-22-CE31-0010 (project BATMAN).

# References
