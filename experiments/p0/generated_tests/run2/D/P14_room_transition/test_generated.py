from target import can_transition


def test_can_transition_reserved_to_out_of_service_boundary():
    source_state = "RESERVED"
    destination_state = "OUT_OF_SERVICE"
    expected_allowed = False
    
    actual_result = can_transition(source_state, destination_state)
    
    assert actual_result == expected_allowed, "Transition from RESERVED to OUT_OF_SERVICE should no longer be allowed under BR-65"


def test_can_transition_reserved_to_available_stable():
    source_state = "RESERVED"
    destination_state = "AVAILABLE"
    expected_allowed = True
    
    actual_result = can_transition(source_state, destination_state)
    
    assert actual_result == expected_allowed, "Transition from RESERVED to AVAILABLE should remain allowed"


def test_can_transition_reserved_to_occupied_stable():
    source_state = "RESERVED"
    destination_state = "OCCUPIED"
    expected_allowed = True
    
    actual_result = can_transition(source_state, destination_state)
    
    assert actual_result == expected_allowed, "Transition from RESERVED to OCCUPIED should remain allowed"
