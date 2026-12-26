"""Exercise the installed offline plan template with Chrome."""

from pathlib import Path

from playwright.sync_api import expect, sync_playwright

TEMPLATE = (
    Path(__file__).resolve().parents[2] / "principle-plan-before-act/assets/plan.html"
)


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        for width in (375, 1024):
            page = browser.new_page(
                viewport={"width": width, "height": 800}, offline=True
            )
            page.goto(TEMPLATE.as_uri())
            stream, queue = page.locator("#stream"), page.locator("#queue")
            expect(stream).to_be_visible()
            expect(queue).to_be_hidden()
            for panel in (stream, queue):
                assert page.evaluate("document.documentElement.scrollWidth") <= width
                check = panel.locator("details").last
                check.locator("summary").click()
                expect(check).to_have_js_property("open", True)
                if panel is stream:
                    page.locator("label[for=b]").click()
                    expect(queue).to_be_visible()
                    expect(stream).to_be_hidden()
            page.locator("#b").focus()
            page.keyboard.press("ArrowLeft")
            expect(stream).to_be_visible()
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
