from target import overlaps


def test_overlaps_touching_endpoints_returns_false():
    a_start = 1
    a_end = 2
    b_start = 2
    b_end = 3
    expected_overlap = False

    actual_overlap = overlaps(a_start, a_end, b_start, b_end)

    assert actual_overlap == expected_overlap, (
        f"Expected touching intervals [{a_start}, {a_end}] and [{b_start}, {b_end}] "
        "to be non-overlapping (exclusive boundary check)."
    )


def test_overlaps_partial_overlap_returns_true():
    a_start = 1
    a_end = 3
    b_start = 2
    b_end = 4
    expected_overlap = True

    actual_overlap = overlaps(a_start, a_end, b_start, b_end)

    assert actual_overlap == expected_overlap, (
        f"Expected partially overlapping intervals [{a_start}, {a_end}] and [{b_start}, {b_end}] "
        "to be recognized as overlapping."
    )
