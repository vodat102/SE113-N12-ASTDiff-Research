from target import can_transition

def test_can_transition_boundary_reserved_to_out_of_service():
    assert can_transition("RESERVED", "OUT_OF_SERVICE") is False

def test_can_transition_stable_reserved_to_available():
    assert can_transition("RESERVED", "AVAILABLE") is True

def test_can_transition_stable_available_to_out_of_service():
    assert can_transition("AVAILABLE", "OUT_OF_SERVICE") is True
