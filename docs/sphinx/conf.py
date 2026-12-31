"""Sphinx configuration for scitex-logging documentation."""

import re
import shutil
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "src"))

# -- Project information -----------------------------------------------------

project = "SciTeX Logging"
copyright = "2024-2026, Yusuke Watanabe"
author = "Yusuke Watanabe"

with (root / "pyproject.toml").open("rb") as f:
    release = tomllib.load(f)["project"]["version"]

# -- General configuration ---------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx.ext.coverage",
    "sphinx_rtd_theme",
    "myst_parser",
    "sphinx_copybutton",
    "sphinx_autodoc_typehints",
]

autodoc_default_options = {
    "members": True,
    "member-order": "bysource",
    "special-members": "__init__",
    "undoc-members": True,
    "exclude-members": "__weakref__",
}

autodoc_mock_imports = []

autosummary_generate = True

napoleon_google_docstring = True
napoleon_numpy_docstring = True
napoleon_include_init_with_doc = True
napoleon_include_private_with_doc = True
napoleon_include_special_with_doc = True
napoleon_use_admonition_for_examples = True
napoleon_use_admonition_for_notes = True
napoleon_use_admonition_for_references = True
napoleon_use_param = True
napoleon_use_rtype = True
napoleon_attr_annotations = True

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "to_claude/**"]

source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

# -- Options for HTML output -------------------------------------------------

html_theme = "sphinx_rtd_theme"

html_theme_options = {
    "navigation_depth": 4,
    "collapse_navigation": False,
    "sticky_navigation": True,
    "includehidden": True,
    "titles_only": False,
    "prev_next_buttons_location": "bottom",
}

html_copy_source = False
html_title = f"{project} v{release}"
html_short_title = project

html_context = {
    "display_github": True,
    "github_user": "scitex-ai",
    "github_repo": "scitex-logging",
    "github_version": "develop",
    "conf_py_path": "/docs/sphinx/",
}

myst_enable_extensions = [
    "dollarmath",
    "colon_fence",
    "deflist",
    "html_admonition",
    "html_image",
    "replacements",
    "smartquotes",
    "substitution",
    "tasklist",
]

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}


def _remove_theme_fonts(app, exception):
    """Keep theme font files and their CSS declarations out of the HTML bundle."""
    if exception is not None or app.builder.format != "html":
        return

    static_dir = Path(app.outdir) / "_static"
    css_dir = static_dir / "css"
    for stylesheet in css_dir.glob("*.css"):
        css = stylesheet.read_text(encoding="utf-8")
        system_font_css = re.sub(r"@font-face\s*\{[^}]*\}", "", css)
        if system_font_css != css:
            stylesheet.write_text(system_font_css, encoding="utf-8")

    for font_dir in (css_dir / "fonts", static_dir / "fonts"):
        if font_dir.is_dir():
            shutil.rmtree(font_dir)


def setup(app):
    app.connect("build-finished", _remove_theme_fonts)
