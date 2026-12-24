from target import overlaps


def test_overlaps_touching_endpoints_returns_false():
    a_start = 1
    a_end = 5
    b_start = 5
    b_end = 10
    expected_overlap = False

    actual_overlap = overlaps(a_start, a_end, b_start, b_end)

    assert (
        actual_overlap == expected_overlap
    ), "Intervals sharing a precise endpoint must not register as overlapping under strictly exclusive boundaries."


def test_overlaps_strictly_overlapping_intervals_returns_true():
    a_start = 1
    a_end = 5
    b_start = 4
    b_end = 8
    expected_overlap = True

    actual_overlap = overlaps(a_start, a_end, b_start, b_end)

    assert (
        actual_overlap == expected_overlap
    ), "Intervals with a strict positive overlap must continue to register as overlapping."
