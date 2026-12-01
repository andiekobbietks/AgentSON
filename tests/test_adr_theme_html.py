"""Structural tests for the current static ADR navigation page and legacy theme fragment."""
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).parent.parent
THEME_PATH = REPO_ROOT / ".github" / "workflows" / "adr-viewer-theme.html"
INDEX_PATH = REPO_ROOT / "docs" / "standards" / "adr-index.html"


class _HTMLCheck(HTMLParser):
    pass


def _parse(html):
    parser = _HTMLCheck(convert_charrefs=True)
    parser.feed(html)
    parser.close()


@pytest.fixture(scope="module")
def theme_text():
    return THEME_PATH.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def index_text():
    return INDEX_PATH.read_text(encoding="utf-8")


class TestLegacyThemeFragment:
    def test_file_exists(self):
        assert THEME_PATH.is_file()

    def test_has_single_head_closing_tag(self, theme_text):
        assert theme_text.count("</head>") == 1

    def test_keeps_amber_design_tokens(self, theme_text):
        assert "--accent: #ffb000;" in theme_text
        assert "--text-muted:" in theme_text
        assert ".adr-superseded > .panel-title > a" in theme_text


class TestCurrentADRIndex:
    def test_file_exists(self):
        assert INDEX_PATH.is_file()

    def test_is_valid_html_document(self, index_text):
        assert index_text.strip().lower().startswith("<!doctype html>")
        assert "<html" in index_text
        assert "</html>" in index_text
        _parse(index_text)

    def test_has_one_head_section(self, index_text):
        assert index_text.count("<head>") == 1
        assert index_text.count("</head>") == 1

    def test_describes_markdown_as_authoritative(self, index_text):
        assert "Markdown files are authoritative" in index_text

    def test_lists_every_operating_adr(self, index_text):
        adr_dir = REPO_ROOT / "docs" / "standards" / "adrs"
        adr_files = sorted(adr_dir.glob("adr-*.md"))
        assert adr_files
        for adr_file in adr_files:
            assert adr_file.name in index_text, f"missing ADR link: {adr_file.name}"

    def test_links_specification_decisions(self, index_text):
        for name in (
            "ADR-015-canonical-schema.md",
            "ADR-016-ontology-enum-reconciliation.md",
            "ADR-017-core-vs-streaming.md",
            "ADR-023-production-readiness-and-knowledge-catalog-architecture.md",
            "ADR-024-canonical-session-archive-and-interoperability.md",
            "ADR-025-cross-harness-context-continuation.md",
        ):
            assert name in index_text

    def test_does_not_depend_on_legacy_bootstrap_accordion(self, index_text):
        assert "bootstrap.min.css" not in index_text
        assert "bootstrap.min.js" not in index_text
        assert 'class="panel panel-default"' not in index_text

    def test_uses_project_accent(self, index_text):
        assert "--accent: #ffb000" in index_text
