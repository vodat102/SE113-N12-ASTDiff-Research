from target import can_transition


def test_can_transition_reserved_to_maintenance_boundary():
    current_state = "RESERVED"
    target_state = "OUT_OF_SERVICE"
    expected_allowed = False
    
    result = can_transition(current_state, target_state)
    
    assert result == expected_allowed, "RESERVED cannot transition directly to OUT_OF_SERVICE per BR-65"


def test_can_transition_available_to_reserved_stable():
    current_state = "AVAILABLE"
    target_state = "RESERVED"
    expected_allowed = True
    
    result = can_transition(current_state, target_state)
    
    assert result == expected_allowed, "AVAILABLE should be able to transition to RESERVED"


def test_can_transition_occupied_to_cleaning_stable():
    current_state = "OCCUPIED"
    target_state = "CLEANING"
    expected_allowed = True
    
    result = can_transition(current_state, target_state)
    
    assert result == expected_allowed, "OCCUPIED should be able to transition to CLEANING"
