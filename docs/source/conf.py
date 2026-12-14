"""LightWave2D documentation configuration."""

import runpy
import sys
from pathlib import Path
from matplotlib import rcParams
from matplotlib import rcdefaults
from martinpdes_docs import configure


ROOT = Path(__file__).resolve().parents[2]
# Documentation is built from the installed wheel. Remove the checkout from
# import resolution so its pure-Python package cannot shadow compiled modules
# installed by the documentation workflow.
source_paths = {ROOT.resolve(), (ROOT / "LightWave2D").resolve()}
sys.path[:] = [
    entry for entry in sys.path if entry and Path(entry).resolve() not in source_paths
]

project = "LightWave2D"
package = "LightWave2D"
repository = "MartinPdeS/LightWave2D"


def reset_mpl(gallery_conf, fname):
    """Apply the project plotting style before each gallery example."""
    rcdefaults()
    # cmr10 uses legacy glyph positions for the micro sign and vertical bar.
    rcParams["font.serif"] = ["DejaVu Serif"]


examples_files = ["detector", "scattering", "extra", "validation"]

globals().update(
    configure(
        project=project,
        package=package,
        version="auto",
        repository=repository,
        logo="../images/logo-light.svg",
        favicon="_static/favicon.ico",
        gallery_default_thumb=str(ROOT / "docs/source/_static/icon.png"),
        prefer_installed_package=True,
        gallery_sections=examples_files,
        gallery_options={
            "reset_modules": reset_mpl,
            "abort_on_example_error": True,
        },
        logo_text="",
        html_css_files=["layout.css"],
    )
)

html_theme_options["logo"]["image_dark"] = "../images/logo-dark.svg"


def render_validation(app, docname, source):
    """Fill the validation page from the installed solver during the Sphinx build."""
    if docname == "validation":
        script = ROOT / "tools/validation_report.py"
        app.env.note_dependency(str(script))
        app.env.note_dependency(str(ROOT / "tests/physics/test_physics_accuracy.py"))
        table = runpy.run_path(str(script))["validation_table"]()
        source[0] = source[0].replace(".. numerical-results", table)


def setup(app):
    """Register the Sphinx source callback for release validation."""
    app.connect("source-read", render_validation)
