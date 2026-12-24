from target import can_transition

def test_can_transition_reserved_to_out_of_service_disallowed():
    is_allowed = can_transition("RESERVED", "OUT_OF_SERVICE")
    expected_result = False
    assert is_allowed == expected_result, "Direct transition from RESERVED to OUT_OF_SERVICE must be disallowed by BR-65."

def test_can_transition_reserved_to_available_allowed():
    is_allowed = can_transition("RESERVED", "AVAILABLE")
    expected_result = True
    assert is_allowed == expected_result, "Transition from RESERVED to AVAILABLE must remain allowed."
