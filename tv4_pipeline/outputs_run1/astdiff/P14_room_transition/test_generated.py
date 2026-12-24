import pytest
from target import can_transition


@pytest.mark.parametrize(
    "source_state, destination_state",
    [
        ("RESERVED", "OUT_OF_SERVICE"),
    ],
)
def test_transition_reserved_to_out_of_service_is_blocked(source_state, destination_state):
    """Verify that transitioning directly from RESERVED to OUT_OF_SERVICE is not allowed."""
    allowed = can_transition(source_state, destination_state)
    assert allowed is False, (
        f"Transitioning from '{source_state}' to '{destination_state}' "
        "should be blocked under the updated state transition rules."
    )


@pytest.mark.parametrize(
    "source_state, destination_state",
    [
        ("RESERVED", "AVAILABLE"),
        ("RESERVED", "OCCUPIED"),
    ],
)
def test_valid_transitions_from_reserved_succeed(source_state, destination_state):
    """Verify that valid transitions from RESERVED to AVAILABLE or OCCUPIED remain unaffected."""
    allowed = can_transition(source_state, destination_state)
    assert allowed is True, (
        f"Transitioning from '{source_state}' to '{destination_state}' "
        "should remain allowed as part of unchanged behavior."
    )
