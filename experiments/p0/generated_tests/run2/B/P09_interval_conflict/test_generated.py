from target import overlaps


def test_overlaps_boundary_touching_endpoints():
    a_start = 1
    a_end = 5
    b_start = 5
    b_end = 10
    expected_overlap = False

    result = overlaps(a_start, a_end, b_start, b_end)

    assert result == expected_overlap, f"Expected touching intervals to not overlap under the new behavior, but got {result}"


def test_overlaps_stable_strictly_disjoint():
    a_start = 1
    a_end = 3
    b_start = 5
    b_end = 7
    expected_overlap = False

    result = overlaps(a_start, a_end, b_start, b_end)

    assert result == expected_overlap, f"Expected strictly disjoint intervals to not overlap, but got {result}"


def test_overlaps_stable_fully_overlapping():
    a_start = 1
    a_end = 10
    b_start = 3
    b_end = 7
    expected_overlap = True

    result = overlaps(a_start, a_end, b_start, b_end)

    assert result == expected_overlap, f"Expected fully overlapping intervals to overlap, but got {result}"
