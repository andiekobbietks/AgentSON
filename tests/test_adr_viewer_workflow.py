"""Tests for the checked-in ADR navigation validation workflow."""
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).parent.parent
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "adr-viewer.yml"


@pytest.fixture(scope="module")
def workflow_text():
    return WORKFLOW_PATH.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def workflow(workflow_text):
    return yaml.safe_load(workflow_text)


def _on_config(value):
    # PyYAML's YAML 1.1 resolver maps the bare GitHub Actions key 'on' to True.
    return value.get("on", value.get(True))


def test_workflow_file_exists():
    assert WORKFLOW_PATH.is_file()


def test_workflow_is_valid_yaml(workflow):
    assert isinstance(workflow, dict)


def test_workflow_name(workflow):
    assert workflow["name"] == "Validate ADR navigation index"


def test_workflow_runs_on_master_and_manual_dispatch(workflow):
    config = _on_config(workflow)
    assert config["push"]["branches"] == ["master"]
    assert config["workflow_dispatch"] == {}


def test_workflow_tracks_markdown_and_navigation_inputs(workflow):
    paths = _on_config(workflow)["push"]["paths"]
    assert "docs/standards/adrs/**" in paths
    assert "docs/standards/adr-index.html" in paths
    assert "spec/ADR-*.md" in paths


def test_workflow_uses_read_only_repository_permissions(workflow):
    assert workflow["permissions"] == {"contents": "read"}


def test_workflow_defines_navigation_validation_job(workflow):
    assert "validate-adr-index" in workflow["jobs"]
    assert workflow["jobs"]["validate-adr-index"]["runs-on"] == "ubuntu-latest"


def test_validation_job_checks_out_and_sets_up_python(workflow):
    steps = workflow["jobs"]["validate-adr-index"]["steps"]
    assert steps[0]["uses"] == "actions/checkout@v4"
    assert steps[1]["uses"] == "actions/setup-python@v5"
    assert steps[1]["with"]["python-version"] == "3.11"


def test_validation_job_checks_navigation_contract(workflow):
    steps = workflow["jobs"]["validate-adr-index"]["steps"]
    step = next(s for s in steps if s.get("name") == "Validate ADR links and static page contract")
    assert "docs/standards/adr-index.html" in step["run"]
    assert "docs/standards/adrs" in step["run"]
    assert "specification_adrs" in step["run"]
    assert "missing" in step["run"].lower()


def test_validation_workflow_does_not_write_or_open_pull_requests(workflow):
    assert workflow["permissions"] == {"contents": "read"}
    steps = workflow["jobs"]["validate-adr-index"]["steps"]
    assert not any("peter-evans/create-pull-request" in step.get("uses", "") for step in steps)
    assert not any("git push" in step.get("run", "") for step in steps)
