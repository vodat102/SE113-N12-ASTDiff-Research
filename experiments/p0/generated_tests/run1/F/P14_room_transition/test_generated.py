from target import can_transition

def test_can_transition_reserved_to_out_of_service():
    src_state = "RESERVED"
    dst_state = "OUT_OF_SERVICE"
    expected_allowed = False
    
    result = can_transition(src_state, dst_state)
    
    assert result == expected_allowed, "Transition from RESERVED to OUT_OF_SERVICE should be blocked"

def test_can_transition_reserved_to_available():
    src_state = "RESERVED"
    dst_state = "AVAILABLE"
    expected_allowed = True
    
    result = can_transition(src_state, dst_state)
    
    assert result == expected_allowed, "Transition from RESERVED to AVAILABLE should be allowed"

def test_can_transition_reserved_to_occupied():
    src_state = "RESERVED"
    dst_state = "OCCUPIED"
    expected_allowed = True
    
    result = can_transition(src_state, dst_state)
    
    assert result == expected_allowed, "Transition from RESERVED to OCCUPIED should be allowed"
