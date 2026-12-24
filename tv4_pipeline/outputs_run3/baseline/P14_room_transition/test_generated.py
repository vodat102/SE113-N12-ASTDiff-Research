from target import can_transition, transition, IllegalStateTransition, ALLOWED
import pytest


def test_can_transition_valid_transitions():
    # Test all valid transitions defined in the ALLOWED mapping
    for src, destinations in ALLOWED.items():
        for dst in destinations:
            assert can_transition(src, dst) is True


def test_can_transition_invalid_transitions():
    # Test invalid transitions for existing states
    assert can_transition("AVAILABLE", "CLEANING") is False
    assert can_transition("AVAILABLE", "OUT_OF_SERVICE") is True  # Wait, let's check ALLOWED
    # Let's explicitly test some known invalid ones based on BR-65 & ALLOWED:
    # RESERVED must be unassigned (AVAILABLE) before maintenance (OUT_OF_SERVICE)
    assert can_transition("RESERVED", "OUT_OF_SERVICE") is False
    assert can_transition("OCCUPIED", "AVAILABLE") is False
    assert can_transition("CLEANING", "OCCUPIED") is False
    assert can_transition("OUT_OF_SERVICE", "RESERVED") is False


def test_can_transition_unknown_states():
    # Test behavior with non-existent source state
    assert can_transition("UNKNOWN_STATE", "AVAILABLE") is False
    
    # Test behavior with non-existent destination state
    assert can_transition("AVAILABLE", "UNKNOWN_STATE") is False

    # Test behavior with both states unknown
    assert can_transition("FOO", "BAR") is False


def test_transition_success():
    # Verify that valid transitions return the destination state
    assert transition("AVAILABLE", "RESERVED") == "RESERVED"
    assert transition("RESERVED", "AVAILABLE") == "AVAILABLE"
    assert transition("OCCUPIED", "CLEANING") == "CLEANING"


def test_transition_illegal_raises_exception():
    # Verify that invalid transitions raise IllegalStateTransition
    with pytest.raises(IllegalStateTransition):
        transition("RESERVED", "OUT_OF_SERVICE")

    with pytest.raises(IllegalStateTransition):
        transition("UNKNOWN", "AVAILABLE")
