from target import can_transition


def test_can_transition_reserved_to_available():
    current_state = "RESERVED"
    target_state = "AVAILABLE"
    expected_result = True
    
    result = can_transition(current_state, target_state)
    
    assert result == expected_result, "RESERVED state should be able to transition to AVAILABLE as a boundary/stable case"


def test_can_transition_reserved_to_out_of_service():
    current_state = "RESERVED"
    target_state = "OUT_OF_SERVICE"
    expected_result = False
    
    result = can_transition(current_state, target_state)
    
    assert result == expected_result, "RESERVED state must be unassigned before maintenance and cannot transition directly to OUT_OF_SERVICE"


def test_can_transition_available_to_reserved():
    current_state = "AVAILABLE"
    target_state = "RESERVED"
    expected_result = True
    
    result = can_transition(current_state, target_state)
    
    assert result == expected_result, "AVAILABLE state should be able to transition to RESERVED"
