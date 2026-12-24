from target import can_transition, transition, IllegalStateTransition, ALLOWED
import pytest


def test_can_transition_valid_transitions():
    # Test all valid transitions defined in ALLOWED
    for src, valid_dsts in ALLOWED.items():
        for dst in valid_dsts:
            assert can_transition(src, dst) is True


def test_can_transition_invalid_transitions():
    # Test some typical invalid transitions
    assert can_transition("AVAILABLE", "CLEANING") is False
    assert can_transition("AVAILABLE", "OUT_OF_SERVICE") is True  # wait, let's check ALLOWED: "AVAILABLE": {"RESERVED", "OCCUPIED", "OUT_OF_SERVICE"} -> True
    assert can_transition("RESERVED", "OUT_OF_SERVICE") is False  # BR-65: RESERVED must be unassigned before maintenance
    assert can_transition("OCCUPIED", "AVAILABLE") is False
    assert can_transition("CLEANING", "OCCUPIED") is False


def test_can_transition_unknown_states():
    # Test edge cases where source or destination states do not exist
    assert can_transition("UNKNOWN", "AVAILABLE") is False
    assert can_transition("AVAILABLE", "UNKNOWN") is False
    assert can_transition("UNKNOWN", "UNKNOWN") is False


def test_can_transition_none_inputs():
    # Test edge cases with None values
    assert can_transition(None, "AVAILABLE") is False
    assert can_transition("AVAILABLE", None) is False
    assert can_transition(None, None) is False


def test_transition_success():
    # Test that valid transitions return the destination state
    assert transition("AVAILABLE", "RESERVED") == "RESERVED"
    assert transition("RESERVED", "OCCUPIED") == "OCCUPIED"


def test_transition_illegal_raises_exception():
    # Test that invalid transitions raise IllegalStateTransition
    with pytest.raises(IllegalStateTransition) as exc_info:
        transition("RESERVED", "OUT_OF_SERVICE")
    assert "RESERVED -> OUT_OF_SERVICE" in str(exc_info.value)
