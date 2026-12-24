import pytest
from target import can_transition


@pytest.mark.parametrize(
    "source_state, destination_state",
    [
        ("RESERVED", "OUT_OF_SERVICE"),
    ],
)
def test_disallowed_transition_reserved_to_out_of_service(source_state, destination_state):
    """Verify that transitioning a room directly from RESERVED to OUT_OF_SERVICE is not allowed under the new business rules."""
    is_allowed = can_transition(source_state, destination_state)
    assert is_allowed is False, f"Transition from {source_state} to {destination_state} should be disallowed."


@pytest.mark.parametrize(
    "source_state, destination_state",
    [
        ("RESERVED", "AVAILABLE"),
    ],
)
def test_allowed_transition_reserved_to_available(source_state, destination_state):
    """Verify that transitioning a room from RESERVED to AVAILABLE remains permitted."""
    is_allowed = can_transition(source_state, destination_state)
    assert is_allowed is True, f"Transition from {source_state} to {destination_state} should be allowed."


@pytest.mark.parametrize(
    "source_state, destination_state",
    [
        ("AVAILABLE", "RESERVED"),
        ("OCCUPIED", "CLEANING"),
    ],
)
def test_unchanged_state_transitions(source_state, destination_state):
    """Verify that standard existing state transitions continue to function correctly."""
    is_allowed = can_transition(source_state, destination_state)
    assert is_allowed is True, f"Unchanged transition from {source_state} to {destination_state} should remain allowed."
