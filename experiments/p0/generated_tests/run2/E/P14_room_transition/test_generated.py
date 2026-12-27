from target import can_transition


def test_can_transition_reserved_to_out_of_service_boundary():
    src_state = "RESERVED"
    dst_state = "OUT_OF_SERVICE"
    expected_allowed = False

    actual_allowed = can_transition(src_state, dst_state)

    assert actual_allowed == expected_allowed, (
        f"Transition from {src_state} to {dst_state} should be disallowed after BR-65."
    )


def test_can_transition_reserved_to_available_stable():
    src_state = "RESERVED"
    dst_state = "AVAILABLE"
    expected_allowed = True

    actual_allowed = can_transition(src_state, dst_state)

    assert actual_allowed == expected_allowed, (
        f"Transition from {src_state} to {dst_state} should remain allowed."
    )


def test_can_transition_reserved_to_occupied_stable():
    src_state = "RESERVED"
    dst_state = "OCCUPIED"
    expected_allowed = True

    actual_allowed = can_transition(src_state, dst_state)

    assert actual_allowed == expected_allowed, (
        f"Transition from {src_state} to {dst_state} should remain allowed."
    )
