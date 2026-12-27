"""Tests that verify example apps can be imported without errors.

These tests ensure that the example apps are valid Python modules
and that all their imports resolve correctly.
"""

import re
import sys
from pathlib import Path

import pytest

# Add examples directory to path for imports
EXAMPLES_DIR = Path(__file__).parent.parent / "examples"


@pytest.fixture(scope="module", autouse=True)
def setup_examples_path():
    """Add examples directory to sys.path for the test module."""
    examples_path = str(EXAMPLES_DIR)
    sys.path.insert(0, examples_path)
    yield
    sys.path.remove(examples_path)


@pytest.mark.unit
def test_import_shared():
    """Test that shared.py can be imported."""
    import shared

    assert shared is not None


@pytest.mark.unit
def test_import_app_basic():
    """Test that app_basic.py can be imported."""
    import app_basic

    assert hasattr(app_basic, "app")


@pytest.mark.unit
def test_import_app_hover():
    """Test that app_hover.py can be imported."""
    import app_hover

    assert hasattr(app_hover, "app")


@pytest.mark.unit
def test_import_app_input_modes():
    """Test that app_input_modes.py can be imported."""
    import app_input_modes

    assert hasattr(app_input_modes, "app")


@pytest.mark.unit
def test_import_app_output():
    """Test that app_output.py can be imported."""
    import app_output

    assert hasattr(app_output, "app")


@pytest.mark.unit
def test_import_app_switch_outline():
    """Test that app_switch_outline.py can be imported."""
    import app_switch_outline

    assert hasattr(app_switch_outline, "app")


@pytest.mark.unit
def test_import_app_stilllife():
    """Test that app_stilllife.py can be imported."""
    import app_stilllife

    assert hasattr(app_stilllife, "app")


@pytest.mark.unit
def test_import_app_patterns():
    """Test that app_patterns.py can be imported."""
    import app_patterns

    assert hasattr(app_patterns, "app")


@pytest.mark.unit
def test_import_app_active_vs_selected():
    """Test that app_active_vs_selected.py can be imported."""
    import app_active_vs_selected

    assert hasattr(app_active_vs_selected, "app")


@pytest.mark.unit
def test_import_app_aes_select():
    """Test that app_aes_select.py can be imported."""
    import app_aes_select

    assert hasattr(app_aes_select, "app")


@pytest.mark.unit
def test_import_app_relative():
    """Test that app_relative.py can be imported."""
    import app_relative

    assert hasattr(app_relative, "app")


@pytest.mark.unit
def test_import_app_colored_selection():
    """Test that app_colored_selection.py can be imported."""
    import app_colored_selection

    assert hasattr(app_colored_selection, "app")


@pytest.mark.unit
def test_import_app_japan():
    """Test that app_japan.py can be imported."""
    import app_japan

    assert hasattr(app_japan, "app")


@pytest.mark.unit
def test_import_app_palettes():
    """Test that app_palettes.py can be imported."""
    import app_palettes

    assert hasattr(app_palettes, "app")


@pytest.mark.unit
def test_import_main_app():
    """Test that the main app.py can be imported."""
    import app

    assert hasattr(app, "app")


GALLERY_APPS = sorted((EXAMPLES_DIR / "gallery").glob("*/app.py"))


@pytest.mark.unit
def test_gallery_has_apps():
    """The glob below finds the gallery apps (a wrong glob would test nothing)."""
    assert GALLERY_APPS


@pytest.mark.unit
@pytest.mark.parametrize("path", GALLERY_APPS, ids=lambda p: p.parent.name)
def test_gallery_app_loads(path, monkeypatch):
    """Each gallery app is a directory that runs on its own: app.py + requirements.txt."""
    import runpy

    monkeypatch.chdir(path.parent)
    assert "app" in runpy.run_path(str(path))
    requirements = (path.parent / "requirements.txt").read_text().split()
    assert "shinymap" in requirements


# Apps with a module-level `app` (app_layer_chooser.py builds its App only under __main__)
EXAMPLE_APPS = sorted(
    p.name for p in EXAMPLES_DIR.glob("app*.py") if re.search(r"^app = App\(", p.read_text(), re.M)
)


@pytest.mark.integration
@pytest.mark.parametrize("shiny_app", EXAMPLE_APPS, indirect=True)
def test_example_app_renders_without_errors(shiny_app):
    """Every example app renders its outputs without an error, not only imports."""
    from playwright.sync_api import expect

    errors: list[str] = []
    shiny_app.on(
        "console",
        lambda msg: errors.append(msg.text)
        if msg.type == "error" and "favicon" not in msg.location.get("url", "")
        else None,
    )
    shiny_app.reload()
    shiny_app.wait_for_selector("svg[role='img']")
    shiny_app.wait_for_timeout(1500)
    expect(shiny_app.locator(".shiny-output-error")).to_have_count(0)
    assert errors == []
