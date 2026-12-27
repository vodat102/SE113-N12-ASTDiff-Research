from target import can_transition

def test_can_transition_reserved_to_out_of_service():
    src_state = "RESERVED"
    dst_state = "OUT_OF_SERVICE"
    expected_allowed = False
    
    actual_allowed = can_transition(src_state, dst_state)
    
    assert actual_allowed == expected_allowed, f"Transition from {src_state} to {dst_state} should be disallowed after the policy change."

def test_can_transition_reserved_to_available_boundary():
    src_state = "RESERVED"
    dst_state = "AVAILABLE"
    expected_allowed = True
    
    actual_allowed = can_transition(src_state, dst_state)
    
    assert actual_allowed == expected_allowed, f"Transition from {src_state} to {dst_state} should remain allowed as a valid alternative path."

def test_can_transition_reserved_to_reserved_stable():
    src_state = "RESERVED"
    dst_state = "RESERVED"
    expected_allowed = False
    
    actual_allowed = can_transition(src_state, dst_state)
    
    assert actual_allowed == expected_allowed, f"Self-transition from {src_state} to {dst_state} should remain disallowed."
