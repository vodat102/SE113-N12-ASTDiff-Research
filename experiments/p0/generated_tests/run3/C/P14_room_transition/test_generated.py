from target import can_transition


def test_can_transition_reserved_to_out_of_service_boundary_disallowed():
    source_state = "RESERVED"
    destination_state = "OUT_OF_SERVICE"
    expected_allowed = False
    
    actual_allowed = can_transition(source_state, destination_state)
    
    assert actual_allowed == expected_allowed, f"Transition from {source_state} to {destination_state} should be disallowed per BR-65."


def test_can_transition_reserved_to_available_stable_allowed():
    source_state = "RESERVED"
    destination_state = "AVAILABLE"
    expected_allowed = True
    
    actual_allowed = can_transition(source_state, destination_state)
    
    assert actual_allowed == expected_allowed, f"Transition from {source_state} to {destination_state} should be allowed."


def test_can_transition_reserved_to_occupied_stable_allowed():
    source_state = "RESERVED"
    destination_state = "OCCUPIED"
    expected_allowed = True
    
    actual_allowed = can_transition(source_state, destination_state)
    
    assert actual_allowed == expected_allowed, f"Transition from {source_state} to {destination_state} should be allowed."
