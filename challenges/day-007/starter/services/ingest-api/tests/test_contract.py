"""Day 007 · A-fix: the published contract describes the answers the service gives.

A contract test: it reads docs/contracts/openapi.yaml, not the code. The tests in
test_events_api.py prove what the service answers; these prove the contract says the same.
"""

from pathlib import Path
from typing import Any

import pytest
import yaml

CONTRACT = Path(__file__).parents[3] / "docs" / "contracts" / "openapi.yaml"


@pytest.mark.parametrize(
    ("status", "media_type", "schema"),
    [
        ("202", "application/json", "EventAccepted"),
        ("422", "application/problem+json", "ValidationProblem"),
    ],
)
def test_the_contract_names_the_schema_of_each_post_events_answer(
    status: str, media_type: str, schema: str
) -> None:
    contract: dict[str, Any] = yaml.safe_load(CONTRACT.read_text(encoding="utf-8"))
    answer = contract["paths"]["/events"]["post"]["responses"][status]

    assert answer.get("content") == {
        media_type: {"schema": {"$ref": f"#/components/schemas/{schema}"}}
    }
