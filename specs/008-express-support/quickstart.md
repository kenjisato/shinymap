# 008 Validation

Prerequisites: `uv sync --all-packages --all-extras`, `uv run playwright install chromium`.

1. Express app: `uv run shiny run packages/shinymap/python/examples/app_express.py`.
   Expect one map output in a 320px box; picking prefectures colors them orange;
   clicking a region shows its ID; the download is an SVG with the same colors.
2. Tests: `make test`. `tests/test_express.py` covers the guard (startup hand-off and
   its negative case), the comparison app, the two-session leak test (`with` and bare
   forms keep their own settings; the `ui.hold()` form still leaks), the module app and
   a bare `@render_map`.
3. Lower bound: `uv run --with "shiny==1.4.0" pytest packages/shinymap/python/tests -m "unit or integration"`.
4. Core unchanged: the existing tests pass without edits (`git diff` on the existing
   test files shows only additions).
5. Docs: `make docs`; `docs/_site/vignettes/express.html` shows the app, and the API
   reference for `output_map`, `render_map` and `StillLife` shows the new forms.
