from target import can_transition


def test_can_transition_reserved_to_out_of_service_boundary():
    source_state = "RESERVED"
    destination_state = "OUT_OF_SERVICE"
    expected_result = False
    actual_result = can_transition(source_state, destination_state)
    assert actual_result == expected_result, "Transition from RESERVED to OUT_OF_SERVICE should be disallowed per BR-65."


def test_can_transition_reserved_to_available_stable():
    source_state = "RESERVED"
    destination_state = "AVAILABLE"
    expected_result = True
    actual_result = can_transition(source_state, destination_state)
    assert actual_result == expected_result, "Transition from RESERVED to AVAILABLE should be allowed."


def test_can_transition_reserved_to_occupied_stable():
    source_state = "RESERVED"
    destination_state = "OCCUPIED"
    expected_result = True
    actual_result = can_transition(source_state, destination_state)
    assert actual_result == expected_result, "Transition from RESERVED to OCCUPIED should be allowed."
