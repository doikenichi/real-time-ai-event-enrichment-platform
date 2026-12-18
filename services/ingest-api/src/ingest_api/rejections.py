from collections.abc import Mapping, Sequence
from typing import Any

UNKNOWN_FIELD = "extra_forbidden"


def refused_field_names(errors: Sequence[Mapping[str, Any]]) -> list[str]:
    """The names of the fields the schema doesn't define, in the order they were sent."""
    return [error["loc"][1] for error in errors if error["type"] == UNKNOWN_FIELD]
