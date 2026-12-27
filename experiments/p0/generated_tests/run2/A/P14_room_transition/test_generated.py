from target import can_transition


def test_can_transition_reserved_to_maintenance_boundary():
    current_state = "RESERVED"
    target_state = "OUT_OF_SERVICE"
    expected_result = False
    
    result = can_transition(current_state, target_state)
    
    assert result == expected_result, f"Transition from {current_state} to {target_state} should be prohibited by BR-65."


def test_can_transition_reserved_to_available_stable():
    current_state = "RESERVED"
    target_state = "AVAILABLE"
    expected_result = True
    
    result = can_transition(current_state, target_state)
    
    assert result == expected_result, f"Transition from {current_state} to {target_state} should be allowed."


def test_can_transition_available_to_reserved_stable():
    current_state = "AVAILABLE"
    target_state = "RESERVED"
    expected_result = True
    
    result = can_transition(current_state, target_state)
    
    assert result == expected_result, f"Transition from {current_state} to {target_state} should be allowed."
