from playwright.sync_api import sync_playwright
import re
import os
import time

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        page.on("console", lambda msg: print(f"PAGE LOG: {msg.text}"))

        file_path = os.path.abspath("index.html")
        page.goto(f"file://{file_path}")

        # Wait for library to load
        # We can wait for QRCodeStyling to be defined
        try:
            page.wait_for_function("() => window.QRCodeStyling !== undefined")
            print("QRCodeStyling is available.")
        except:
            print("QRCodeStyling failed to load.")
            page.screenshot(path="verification/failed_load.png")
            browser.close()
            return

        # Override prototype download method
        # This works even if instance is already created, provided 'download' is on prototype
        page.evaluate("""
            window.lastDownloadName = null;
            if (window.QRCodeStyling && window.QRCodeStyling.prototype) {
                window.QRCodeStyling.prototype.download = function(options) {
                    window.lastDownloadName = options.name;
                    console.log('Prototype Download called with name:', options.name);
                };
                console.log("Prototype Mock injected successfully");
            } else {
                console.error("QRCodeStyling prototype not found");
            }
        """)

        # Fill input to enable button
        page.fill("#urlInput", "https://test.com")

        # Wait for update
        page.wait_for_timeout(500)

        # Click button
        page.click("#downloadButton")

        # Get captured name
        last_name = page.evaluate("window.lastDownloadName")
        print(f"Captured download name: {last_name}")

        screenshot_path = os.path.abspath("verification/verification.png")
        page.screenshot(path=screenshot_path)
        print(f"Screenshot saved to {screenshot_path}")

        if last_name and re.match(r"^qr-code-material-\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}$", last_name):
            print("SUCCESS: Filename format is correct.")
        else:
            print("FAILURE: Filename format is incorrect.")

        browser.close()

if __name__ == "__main__":
    run()
