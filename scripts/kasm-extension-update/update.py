#!/usr/bin/env python3
"""Offer the latest released DWMP extension to Chromium.

ungoogled-chromium does not update extensions by itself. This script downloads
the newest CRX and registers it as an external extension, which Chromium
installs over the old version when it starts. Same extension ID, so the stored
settings stay.
"""

import json
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ElementTree
from collections.abc import Callable
from pathlib import Path

APP_ID = "nlpaleefekmldlpaemafdnpildddanng"
MANIFEST_URL = "https://stevendejongnl.github.io/dude-wheres-my-package/updates.xml"
CRX_DIRECTORY = Path("/var/lib/dwmp-extension")
PREFERENCE_DIRECTORY = Path("/usr/share/chromium/extensions")
NAMESPACE = "{http://www.google.com/update2/response}"


def download(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=20) as response:
        return response.read()


def update(
    fetch: Callable[[str], bytes], crx_directory: Path, preference_directory: Path,
) -> str | None:
    """Return the newly registered version, or ``None`` when already current."""
    check = ElementTree.fromstring(fetch(MANIFEST_URL)).find(
        f"{NAMESPACE}app[@appid='{APP_ID}']/{NAMESPACE}updatecheck"
    )
    version = check.attrib["version"]
    crx = crx_directory / f"dwmp-{version}.crx"
    preference = preference_directory / f"{APP_ID}.json"
    if crx.exists() and preference.exists():
        return None
    content = fetch(check.attrib["src"])
    crx_directory.mkdir(parents=True, exist_ok=True)
    preference_directory.mkdir(parents=True, exist_ok=True)
    crx.write_bytes(content)
    preference.write_text(
        json.dumps({"external_crx": str(crx), "external_version": version})
    )
    for old in crx_directory.glob("dwmp-*.crx"):
        if old != crx:
            old.unlink()
    return version


def apply_update(
    fetch: Callable[[str], bytes],
    crx_directory: Path,
    preference_directory: Path,
    restart: Callable[[], None] | None = None,
) -> str | None:
    """Update, then call ``restart`` when a new version was registered."""
    version = update(fetch, crx_directory, preference_directory)
    if version and restart:
        restart()
    return version


def restart_browser() -> None:
    subprocess.run(["systemctl", "restart", "kasmvnc@chromium"], check=True)


if __name__ == "__main__":
    try:
        version = apply_update(
            download, CRX_DIRECTORY, PREFERENCE_DIRECTORY,
            restart=restart_browser if "--restart" in sys.argv else None,
        )
        print(f"DWMP extension: {version or 'already current'}")
    except Exception as error:  # the browser must start without an update
        print(f"DWMP extension update failed: {error}", file=sys.stderr)
