"""Locate a Chrome/Chromium binary for the headless check scripts.

macOS keeps the original path; Linux boxes/CI fall back to google-chrome or
chromium; CHROME_PATH overrides both."""
import os
import shutil


def find_chrome():
    for cand in (os.environ.get("CHROME_PATH"),
                 "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                 shutil.which("google-chrome"), shutil.which("chromium"),
                 shutil.which("chromium-browser")):
        if cand and os.path.exists(cand):
            return cand
    raise SystemExit("No Chrome/Chromium found; set CHROME_PATH")


CHROME_PATH = find_chrome()
