"""Checks that the files the app depends on agree with each other."""

import json
import re

import pytest
from conftest import ROOT

SW = (ROOT / "sw.js").read_text(encoding="utf-8")
CACHED = {p[2:] for p in re.findall(r"'(\./[^']+)'", SW.split("self.addEventListener")[0]) if len(p) > 2}


def test_every_cached_file_exists():
    assert [p for p in sorted(CACHED) if not (ROOT / p).is_file()] == []


def test_every_page_and_script_works_offline():
    needed = {p.relative_to(ROOT).as_posix() for folder, kind in (("pages", "*.html"), ("js", "*.js"), ("css", "*.css")) for p in (ROOT / folder).rglob(kind)}
    assert sorted(needed - CACHED) == []


def test_versions_match():
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
    assert re.search(r"VERSION = 'v([\d.]+)'", SW).group(1) == package


def test_disease_data_is_complete():
    diseases = json.loads((ROOT / "universal_diseases.json").read_text(encoding="utf-8"))
    assert len(diseases) > 150
    broken = [k for k, d in diseases.items() if not all(d.get(f) for f in ("id", "kingdom", "crop", "name", "symptoms"))]
    assert broken == []


def keys(lang):
    text = (ROOT / "js/data/locale" / f"{lang}.js").read_text(encoding="utf-8")
    return re.findall(r"^\s*'([a-zA-Z]+\.[\w.-]+)':", text, re.M)


@pytest.mark.parametrize("lang", sorted(p.stem for p in (ROOT / "js/data/locale").glob("*.js")))
def test_language_files_have_no_repeated_text(lang):
    found = keys(lang)
    assert len(found) == len(set(found))


def test_every_demo_notice_has_its_text():
    used = {k for p in (ROOT / "pages").glob("*.html") for k in re.findall(r'data-demo="(\w+)"', p.read_text(encoding="utf-8"))}
    assert used
    for lang in ("hi", "en"):
        assert {f"demo.{k}" for k in used} <= set(keys(lang))


def test_no_personal_phone_numbers_in_the_app():
    """A made-up number can belong to a real person. Only public helplines are allowed."""
    found = []
    for path in [*(ROOT / "pages").glob("*.html"), *(ROOT / "js").rglob("*.js")]:
        text = path.read_text(encoding="utf-8")
        found += [f"{path.name}: {m}" for m in re.findall(r"(?:tel:|wa\.me/|\+91[ -]?)\+?(?:91)?[ -]?([6-9]\d{4}[ -]?\d{5})", text)]
    assert found == []


def test_the_android_app_is_locked_down():
    config = json.loads((ROOT / "capacitor.config.json").read_text(encoding="utf-8"))
    assert config["server"]["androidScheme"] == "https"
    assert config["server"]["cleartext"] is False
    assert config["android"]["allowMixedContent"] is False
    assert config["android"]["webContentsDebuggingEnabled"] is False


def test_nothing_in_the_app_loads_over_plain_http():
    """The one exception is a page opened as a file, which talks to a server on the same computer."""
    found = []
    for path in [ROOT / "index.html", ROOT / "styles.css", ROOT / "manifest.json", *(ROOT / "pages").glob("*.html"),
                 *(ROOT / "js").rglob("*.js"), *(ROOT / "css").glob("*.css")]:
        text = path.read_text(encoding="utf-8")
        found += [f"{path.name}: {m}" for m in re.findall(r"""http://(?!127\.0\.0\.1:8080|www\.w3\.org/|['"])[^\s'"`)]*""", text)]
    assert found == []
