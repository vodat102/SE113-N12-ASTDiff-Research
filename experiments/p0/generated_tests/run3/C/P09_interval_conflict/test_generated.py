from target import overlaps


def test_overlaps_boundary_touching():
    a_start = 0
    a_end = 5
    b_start = 5
    b_end = 10
    expected_overlap = False

    result = overlaps(a_start, a_end, b_start, b_end)

    assert result == expected_overlap, "Touching intervals at a single point should not overlap under current behavior"


def test_overlaps_stable_disjoint():
    a_start = 0
    a_end = 2
    b_start = 3
    b_end = 5
    expected_overlap = False

    result = overlaps(a_start, a_end, b_start, b_end)

    assert result == expected_overlap, "Completely separate intervals should not overlap"


def test_overlaps_stable_overlapping():
    a_start = 0
    a_end = 5
    b_start = 3
    b_end = 8
    expected_overlap = True

    result = overlaps(a_start, a_end, b_start, b_end)

    assert result == expected_overlap, "Partially overlapping intervals should overlap"
