"""Run a test app in a subprocess and open it with Playwright."""

import socket
import subprocess
import sys
import time
from collections.abc import Generator
from pathlib import Path

import pytest
from playwright.sync_api import Page

APPS_DIR = Path(__file__).parent / "apps"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


@pytest.fixture
def tile_grid_app(page: Page) -> Generator[Page, None, None]:
    port = _free_port()
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "shiny",
            "run",
            str(APPS_DIR / "app_tile_grid.py"),
            "--port",
            str(port),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=str(APPS_DIR),
    )
    try:
        url = f"http://localhost:{port}"
        for _ in range(30):
            try:
                page.goto(url, timeout=1000)
                page.wait_for_selector("svg[role='img']", timeout=5000)
                break
            except Exception:
                time.sleep(1)
        else:
            raise TimeoutError(f"Shiny app at {url} did not start in time")
        yield page
    finally:
        process.terminate()
        process.wait(timeout=5)
