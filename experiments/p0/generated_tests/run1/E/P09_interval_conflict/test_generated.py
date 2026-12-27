from target import overlaps


def test_overlaps_touching_endpoints():
    a_start, a_end, b_start, b_end = 0, 5, 5, 10
    expected_overlap = False
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    assert actual_overlap == expected_overlap, f"Expected touching intervals to not overlap under strict inequality, got {actual_overlap}"


def test_overlaps_partial_overlap():
    a_start, a_end, b_start, b_end = 0, 6, 4, 10
    expected_overlap = True
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    assert actual_overlap == expected_overlap, f"Expected partially overlapping intervals to overlap, got {actual_overlap}"


def test_overlaps_disjoint():
    a_start, a_end, b_start, b_end = 0, 4, 5, 10
    expected_overlap = False
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    assert actual_overlap == expected_overlap, f"Expected disjoint intervals to not overlap, got {actual_overlap}"
