import pytest
from target import can_transition


def test_can_transition_reserved_to_out_of_service_disallowed():
    """
    Verify that a room cannot transition directly from RESERVED to OUT_OF_SERVICE.
    This test ensures the new business rule is enforced (returns False).
    """
    source_state = "RESERVED"
    destination_state = "OUT_OF_SERVICE"
    
    is_allowed = can_transition(source_state, destination_state)
    
    assert is_allowed is False, (
        f"Transition from {source_state} to {destination_state} should be disallowed "
        "under the updated state transition rules."
    )


@pytest.mark.parametrize(
    "source_state,destination_state",
    [
        ("RESERVED", "AVAILABLE"),
        ("RESERVED", "OCCUPIED"),
    ],
)
def test_can_transition_reserved_valid_transitions(source_state, destination_state):
    """
    Verify that valid transitions originating from the RESERVED state 
    (such as to AVAILABLE or OCCUPIED) remain permitted.
    """
    is_allowed = can_transition(source_state, destination_state)
    
    assert is_allowed is True, (
        f"Transition from {source_state} to {destination_state} should remain "
        "permitted under unchanged business rules."
    )


def test_can_transition_unaffected_state_transitions():
    """
    Verify that transitions originating from states other than RESERVED 
    (e.g., AVAILABLE) remain entirely unaffected by the new rule.
    """
    source_state = "AVAILABLE"
    destination_state = "OUT_OF_SERVICE"
    
    is_allowed = can_transition(source_state, destination_state)
    
    assert is_allowed is True, (
        f"Transition from {source_state} to {destination_state} should remain "
        "unaffected by the RESERVED state rule change."
    )
