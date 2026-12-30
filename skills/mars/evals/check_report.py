"""Check the offline report with synthetic traces, without calling a model."""

import json
import tempfile
from pathlib import Path

from behavior import HERE, replay, report
from playwright.sync_api import expect, sync_playwright


def main():
    traces = json.loads((HERE / "traces.json").read_text())
    baseline = replay(dict(traces, quick=["standard"]))
    current = replay(dict(traces, cancel=["retry"]))
    page_html = report("Synthetic controls", baseline, current)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as playwright:
        path = Path(tmp) / "index.html"
        path.write_text(page_html)
        browser = playwright.chromium.launch(channel="chrome")
        for width in (375, 1024):
            page = browser.new_page(
                viewport={"width": width, "height": 800}, offline=True
            )
            page.goto(path.as_uri())
            visible = page.locator("tbody tr:visible")
            expect(visible).to_have_count(len(traces))
            for change, name in [("Improved", "quick"), ("Regression", "cancel")]:
                page.locator("select").select_option(change)
                expect(visible).to_have_count(1)
                expect(visible.locator("summary")).to_have_text(name)
                visible.locator("summary").click()
                expect(visible.locator("details")).to_have_js_property("open", True)
            assert page.evaluate("document.documentElement.scrollWidth") <= width
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
