from target import overlaps


def test_overlaps_boundary_touching():
    a_start = 0
    a_end = 5
    b_start = 5
    b_end = 10
    expected_overlap = False
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result == expected_overlap, "Touching intervals should not overlap under the new strict inequality behavior"


def test_overlaps_stable_contained():
    a_start = 1
    a_end = 10
    b_start = 3
    b_end = 7
    expected_overlap = True
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result == expected_overlap, "An interval fully contained within another should overlap"


def test_overlaps_stable_disjoint():
    a_start = 1
    a_end = 3
    b_start = 5
    b_end = 7
    expected_overlap = False
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result == expected_overlap, "Completely disjoint intervals should not overlap"
