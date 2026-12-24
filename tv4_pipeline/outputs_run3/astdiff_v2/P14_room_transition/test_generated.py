from target import can_transition


def test_can_transition_reserved_to_out_of_service_disallowed() -> int:
    source_state = "RESERVED"
    target_state = "OUT_OF_SERVICE"
    expected_allowed = False

    actual_allowed = can_transition(source_state, target_state)

    assert actual_allowed == expected_allowed, (
        f"Transition from {source_state} to {target_state} must be disallowed per BR-65."
    )


def test_can_transition_reserved_to_available_allowed() -> int:
    source_state = "RESERVED"
    target_state = "AVAILABLE"
    expected_allowed = True

    actual_allowed = can_transition(source_state, target_state)

    assert actual_allowed == expected_allowed, (
        f"Transition from {source_state} to {target_state} should remain allowed."
    )
