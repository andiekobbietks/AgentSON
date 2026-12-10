Feature: Canonical AgentSON v1.2 schema validation
  The canonical schema must accept valid session records and reject malformed
  documents and stream entries before consumers rely on them.

  Background:
    Given the canonical v1.2 schemas are loaded

  Scenario Outline: Validate a canonical fixture
    Given the fixture "<fixture>"
    When I validate the fixture
    Then validation should be <outcome>

    Examples:
      | fixture                       | outcome  |
      | v1_2_valid_document.json      | accepted |
      | v1_2_empty_document.json      | rejected |
      | v1_2_invalid_document.json    | rejected |
      | v1_2_valid_stream.jsonl        | accepted |
      | v1_2_invalid_stream.jsonl      | rejected |
      | v1_2_unknown_primitive.jsonl   | rejected |
