from target import can_transition


def test_can_transition_reserved_to_out_of_service_boundary_disallowed():
    source_state = "RESERVED"
    destination_state = "OUT_OF_SERVICE"
    expected_allowed = False

    result = can_transition(source_state, destination_state)

    assert (
        result == expected_allowed
    ), f"Transition from {source_state} to {destination_state} should be disallowed due to BR-65 boundary change."


def test_can_transition_reserved_to_available_stable_allowed():
    source_state = "RESERVED"
    destination_state = "AVAILABLE"
    expected_allowed = True

    result = can_transition(source_state, destination_state)

    assert (
        result == expected_allowed
    ), f"Transition from {source_state} to {destination_state} should remain allowed."


def test_can_transition_available_to_out_of_service_stable_allowed():
    source_state = "AVAILABLE"
    destination_state = "OUT_OF_SERVICE"
    expected_allowed = True

    result = can_transition(source_state, destination_state)

    assert (
        result == expected_allowed
    ), f"Transition from {source_state} to {destination_state} should remain allowed."
