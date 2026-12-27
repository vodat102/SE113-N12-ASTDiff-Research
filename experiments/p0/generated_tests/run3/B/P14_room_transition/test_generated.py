from target import can_transition


def test_can_transition_reserved_to_out_of_service_boundary():
    source_state = "RESERVED"
    destination_state = "OUT_OF_SERVICE"
    actual_result = can_transition(source_state, destination_state)
    expected_result = False
    assert actual_result is expected_result, "Transition from RESERVED to OUT_OF_SERVICE should be disallowed per BR-65."


def test_can_transition_reserved_to_available_stable():
    source_state = "RESERVED"
    destination_state = "AVAILABLE"
    actual_result = can_transition(source_state, destination_state)
    expected_result = True
    assert actual_result is expected_result, "Transition from RESERVED to AVAILABLE should remain allowed."


def test_can_transition_reserved_to_occupied_stable():
    source_state = "RESERVED"
    destination_state = "OCCUPIED"
    actual_result = can_transition(source_state, destination_state)
    expected_result = True
    assert actual_result is expected_result, "Transition from RESERVED to OCCUPIED should remain allowed."
