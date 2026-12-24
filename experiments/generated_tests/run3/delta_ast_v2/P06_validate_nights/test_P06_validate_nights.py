from target import validate_nightly


def test_validate_nightly_boundary_thirty_nights():
    """Verify that a 30-night stay is accepted under the new BR-03 requirement."""
    check_in = "2023-10-01"
    check_out = "2023-10-31"
    expected_validity = True

    actual_validity = validate_nightly(check_in, check_out)

    assert actual_validity == expected_validity, (
        "A 30-night stay should be accepted as valid per updated BR-03 rules."
    )


def test_validate_nightly_unchanged_behavior_standard_stay():
    """Verify that a standard 7-night stay continues to be accepted."""
    check_in = "2023-10-01"
    check_out = "2023-10-08"
    expected_validity = True

    actual_validity = validate_nightly(check_in, check_out)

    assert actual_validity == expected_validity, (
        "A standard 7-night stay must remain valid."
    )
