import pytest
from target import can_transition


def test_can_transition_reserved_to_out_of_service_disallowed() -> "None":
    """Verify that transitioning directly from RESERVED to OUT_OF_SERVICE is not allowed (BR-65)."""
    source_state = "RESERVED"
    target_state = "OUT_OF_SERVICE"
    is_allowed = False

    result = can_transition(source_state, target_state)

    assert result == is_allowed, "Direct transition from RESERVED to OUT_OF_SERVICE must be prohibited per BR-65."


def test_can_transition_reserved_to_available_allowed() -> "None":
    """Verify that transitioning from RESERVED to AVAILABLE remains fully allowed."""
    source_state = "RESERVED"
    target_state = "AVAILABLE"
    is_allowed = True

    result = can_transition(source_state, target_state)

    assert result == is_allowed, "Transition from RESERVED to AVAILABLE must remain permitted."
