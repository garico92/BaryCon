"""Sphinx configuration for the BaryCon documentation.

Build:  cd docs && make html      (or: sphinx-build -b html docs docs/_build/html)
Open:   docs/_build/html/index.html
"""

import os
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent
ROOT = DOCS.parent
sys.path.insert(0, str(ROOT / "src"))  # document the working tree, not an installed copy
sys.path.insert(0, str(DOCS / "_ext"))

import barycon  # noqa: E402

project = "BaryCon"
author = "G. Aricò, M. Douspis and contributors"
copyright = f"2026, {author}"
release = barycon.__version__
version = release

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.mathjax",
    "sphinx.ext.intersphinx",
    "myst_parser",
    "sphinx_copybutton",
    "sphinx_design",
    "barycon_docgen",  # generates the data catalogue and schema tables (docs/_ext)
]

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "figures", "logo"]
templates_path = ["_templates"]

# -- autodoc / napoleon ---------------------------------------------------------------------
autodoc_default_options = {
    "members": True,
    "undoc-members": True,
    "show-inheritance": True,
    "member-order": "bysource",
}
autodoc_typehints = "description"
autodoc_typehints_description_target = "documented_params"
autodoc_preserve_defaults = True
autosummary_generate = False
napoleon_numpy_docstring = True
napoleon_google_docstring = False
napoleon_use_rtype = False
napoleon_use_ivar = True

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable", None),
    "astropy": ("https://docs.astropy.org/en/stable", None),
    "matplotlib": ("https://matplotlib.org/stable", None),
    "scipy": ("https://docs.scipy.org/doc/scipy", None),
}
intersphinx_timeout = 10
if os.environ.get("BARYCON_DOCS_OFFLINE"):  # no network: skip the external inventories
    intersphinx_mapping = {}

myst_enable_extensions = ["dollarmath", "colon_fence", "deflist"]
myst_heading_anchors = 3

copybutton_prompt_text = r">>> |\.\.\. |\$ "
copybutton_prompt_is_regexp = True

# -- HTML -----------------------------------------------------------------------------------
html_theme = "furo"
html_title = f"BaryCon {release}"
html_static_path = ["_static", "logo"]
html_css_files = ["custom.css"]
html_favicon = "logo/barycon_icon.svg"
html_theme_options = {
    "light_logo": "barycon_logo.svg",
    "dark_logo": "barycon_logo_dark.svg",
    "sidebar_hide_name": True,
    "source_repository": "https://github.com/garico92/BaryCon/",
    "source_branch": "main",
    "source_directory": "docs/",
    "light_css_variables": {"color-brand-primary": "#1f5fa8", "color-brand-content": "#1f5fa8"},
    "dark_css_variables": {"color-brand-primary": "#7fb2ee", "color-brand-content": "#7fb2ee"},
}
html_last_updated_fmt = "%Y-%m-%d"
html_baseurl = "https://garico92.github.io/BaryCon/"

# set to True for a fast build without the overview figures
barycon_skip_figures = False
