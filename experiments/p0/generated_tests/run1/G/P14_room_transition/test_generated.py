from target import can_transition

def test_can_transition_reserved_to_out_of_service():
    assert can_transition("RESERVED", "OUT_OF_SERVICE") is False

def test_can_transition_reserved_to_available():
    assert can_transition("RESERVED", "AVAILABLE") is True

def test_can_transition_reserved_to_occupied():
    assert can_transition("RESERVED", "OCCUPIED") is True
