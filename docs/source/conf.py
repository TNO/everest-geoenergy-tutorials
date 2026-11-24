# Configuration file for the Sphinx documentation builder.

# -- Project information -----------------------------------------------------

project = "EVEREST Geo-Energy Tutorials"
copyright = "2026, TNO"
author = "TNO"

# -- General configuration ---------------------------------------------------

extensions = [
    "sphinx_mdinclude",
    "sphinx.ext.autodoc",
    "sphinx.ext.intersphinx",
    "sphinx.ext.ifconfig",
    "sphinx.ext.viewcode",
    "sphinx_subfigure",
]

templates_path = ["_templates"]
exclude_patterns = []
numfig = True
numfig_format = {"figure": "Figure %s:"}

# -- Options for HTML output -------------------------------------------------

html_theme = "furo"
html_title = "EVEREST Geo-Energy Tutorials"
html_theme_options = {
    "source_repository": "https://github.com/TNO/everest-geoenergy-tutorials/",
    "source_branch": "main",
    "source_directory": "docs/source/",
}

html_static_path = ["_static"]
html_css_files = ["custom.css"]

intersphinx_mapping = {
    "everest": ("https://everest.readthedocs.io/en/latest/", None),
}
