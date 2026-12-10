"""Executable Gherkin steps for the v1.2 schema contract."""
import json
from pathlib import Path

from behave import given, then, when
from jsonschema import Draft202012Validator


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SPEC_DIR = REPOSITORY_ROOT / "spec"
FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures"


@given("the canonical v1.2 schemas are loaded")
def load_canonical_schemas(context):
    with (SPEC_DIR / "v1.2.json").open(encoding="utf-8") as handle:
        document_schema = json.load(handle)
    with (SPEC_DIR / "v1.2-entries.json").open(encoding="utf-8") as handle:
        entry_schema = json.load(handle)

    context.document_validator = Draft202012Validator(document_schema)
    context.entry_validator = Draft202012Validator(entry_schema)


@given('the fixture "{fixture_name}"')
def select_fixture(context, fixture_name):
    context.fixture_path = FIXTURE_DIR / fixture_name
    assert context.fixture_path.is_file(), f"Missing synthetic fixture: {fixture_name}"


@when("I validate the fixture")
def validate_fixture(context):
    content = context.fixture_path.read_text(encoding="utf-8")
    context.validation_errors = []

    if context.fixture_path.suffix == ".jsonl":
        lines = [line for line in content.splitlines() if line.strip()]
        if not lines:
            context.validation_errors.append("JSONL fixture is empty")
            return

        for line_number, line in enumerate(lines, start=1):
            try:
                entry = json.loads(line)
            except json.JSONDecodeError as error:
                context.validation_errors.append(
                    f"line {line_number}: invalid JSON: {error}"
                )
                continue

            for error in context.entry_validator.iter_errors(entry):
                context.validation_errors.append(
                    f"line {line_number}: {error.message}"
                )
    else:
        try:
            document = json.loads(content)
        except json.JSONDecodeError as error:
            context.validation_errors.append(f"invalid JSON: {error}")
            return

        context.validation_errors.extend(
            error.message
            for error in context.document_validator.iter_errors(document)
        )


@then("validation should be accepted")
def validation_is_accepted(context):
    assert not context.validation_errors, "\n".join(context.validation_errors)


@then("validation should be rejected")
def validation_is_rejected(context):
    assert context.validation_errors, "Expected the schema validator to reject this fixture"
