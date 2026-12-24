from target import can_transition, transition, IllegalStateTransition, ALLOWED
import pytest


def test_can_transition_valid_transitions():
    # Test all valid transitions defined in ALLOWED mapping
    for src, valid_dsts in ALLOWED.items():
        for dst in valid_dsts:
            assert can_transition(src, dst) is True


def test_can_transition_invalid_transitions():
    # Test typical invalid transitions
    assert can_transition("AVAILABLE", "CLEANING") is False
    assert can_transition("AVAILABLE", "OUT_OF_SERVICE") is True  # wait, OUT_OF_SERVICE is valid from AVAILABLE
    assert can_transition("RESERVED", "OUT_OF_SERVICE") is False  # BR-65: RESERVED must be unassigned before maintenance
    assert can_transition("OCCUPIED", "AVAILABLE") is False
    assert can_transition("CLEANING", "RESERVED") is False


def test_can_transition_unknown_states():
    # Test edge cases where source or destination states do not exist in ALLOWED
    assert can_transition("UNKNOWN", "AVAILABLE") is False
    assert can_transition("AVAILABLE", "UNKNOWN") is False
    assert can_transition("UNKNOWN_SRC", "UNKNOWN_DST") is False


def test_can_transition_self_transitions():
    # Test transitioning from a state to itself (generally not allowed unless explicitly defined)
    for state in ALLOWED.keys():
        assert can_transition(state, state) is False


def test_transition_success():
    # Test that transition function returns the destination state on valid transition
    assert transition("AVAILABLE", "RESERVED") == "RESERVED"
    assert transition("OCCUPIED", "CLEANING") == "CLEANING"


def test_transition_illegal():
    # Test that transition function raises IllegalStateTransition on invalid transition
    with pytest.raises(IllegalStateTransition) as exc_info:
        transition("RESERVED", "OUT_OF_SERVICE")
    assert "RESERVED -> OUT_OF_SERVICE" in str(exc_info.value)
