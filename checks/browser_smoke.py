"""Optional end-to-end test against a real, ephemeral local Flask server."""
import json
from threading import Thread

from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from startrail.web import create_app


def exercise(browser, url, width, height):
    page = browser.new_page(viewport={"width": width, "height": height})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url)
    expect(page.locator("#title")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator("#generate").click()
    expect(page.locator("#source")).to_have_text("Procedural")
    expect(page.locator("#story")).to_contain_text("defeat the dragon")
    expect(page.locator("#steps li")).to_have_count(3)
    page.locator("#save").click()
    expect(page.locator("#count")).to_have_text("1")
    page.reload()
    expect(page.locator("#count")).to_have_text("1")
    page.locator(".tile").get_by_text("Mystery").click()
    page.locator(".levels label").get_by_text("5").click()
    page.locator("#generate").click()
    expect(page.locator("#steps li")).to_have_count(5)
    with page.expect_download() as event:
        page.locator("#download").click()
    exported = json.loads(event.value.path().read_text())
    assert exported["theme"] == "mystery" and exported["difficulty"] == 5
    page.locator("#library").click()
    page.locator("#bookmarks button").click()
    expect(page.locator("#theme")).to_have_text("adventure")
    page.locator("#explore").click()
    for index, status in [(0, 200), (1, 200), (2, 400), (3, 400), (4, 200)]:
        page.locator("#preset").select_option(index=index)
        page.locator("#request button").click()
        expect(page.locator("#status")).to_have_text(f"HTTP {status}")
    page.keyboard.press("Escape")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()


def main():
    app = create_app()
    app.config["OLLAMA_MODEL"] = ""
    with make_server("127.0.0.1", 0, app) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as runner:
                browser = runner.chromium.launch()
                for width, height in [(1440, 900), (390, 844)]:
                    exercise(browser, f"http://127.0.0.1:{server.server_port}", width, height)
                browser.close()
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
