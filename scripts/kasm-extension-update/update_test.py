import json

from update import APP_ID, apply_update, update

MANIFEST = f"""<?xml version="1.0" encoding="UTF-8"?>
<gupdate xmlns="http://www.google.com/update2/response" protocol="2.0">
  <app appid="{APP_ID}">
    <updatecheck version="1.2.3" src="https://example.test/dwmp.crx"/>
  </app>
</gupdate>""".encode()


def test_update_downloads_each_version_once(tmp_path):
    fetched = []

    def fetch(url: str) -> bytes:
        fetched.append(url)
        return b"crx" if url.endswith(".crx") else MANIFEST

    assert update(fetch, tmp_path / "crx", tmp_path / "json") == "1.2.3"
    assert update(fetch, tmp_path / "crx", tmp_path / "json") is None

    preference = json.loads((tmp_path / "json" / f"{APP_ID}.json").read_text())
    assert preference["external_version"] == "1.2.3"
    assert open(preference["external_crx"], "rb").read() == b"crx"
    assert fetched.count("https://example.test/dwmp.crx") == 1


def test_apply_update_restarts_only_after_a_new_version(tmp_path):
    restarts = []

    def fetch(url: str) -> bytes:
        return b"crx" if url.endswith(".crx") else MANIFEST

    for _ in range(2):
        apply_update(
            fetch, tmp_path / "crx", tmp_path / "json",
            restart=lambda: restarts.append("restart"),
        )

    assert restarts == ["restart"]
