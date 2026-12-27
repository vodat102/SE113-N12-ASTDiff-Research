from target import can_transition


def test_can_transition_reserved_to_out_of_service_is_forbidden():
    src_state = "RESERVED"
    dst_state = "OUT_OF_SERVICE"
    expected_allowed = False

    result = can_transition(src_state, dst_state)

    assert result == expected_allowed, f"Transition from {src_state} to {dst_state} should be forbidden"


def test_can_transition_reserved_to_available_is_allowed():
    src_state = "RESERVED"
    dst_state = "AVAILABLE"
    expected_allowed = True

    result = can_transition(src_state, dst_state)

    assert result == expected_allowed, f"Transition from {src_state} to {dst_state} should be stable and allowed"


def test_can_transition_unknown_state_is_forbidden():
    src_state = "UNKNOWN"
    dst_state = "AVAILABLE"
    expected_allowed = False

    result = can_transition(src_state, dst_state)

    assert result == expected_allowed, f"Transition involving unknown state {src_state} should be boundary case returning {expected_allowed}"
