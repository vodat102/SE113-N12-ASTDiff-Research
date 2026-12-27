from target import overlaps


def test_overlaps_strictly_overlapping():
    # Test the current behavior when one interval partially overlaps another
    a_start = 1
    a_end = 5
    b_start = 3
    b_end = 7
    expected_overlap = True

    result = overlaps(a_start, a_end, b_start, b_end)

    assert result == expected_overlap, "Intervals that partially overlap should return True"


def test_overlaps_boundary_touching():
    # Test a boundary case where intervals touch at a single point without overlapping
    a_start = 1
    a_end = 5
    b_start = 5
    b_end = 8
    expected_overlap = False

    result = overlaps(a_start, a_end, b_start, b_end)

    assert result == expected_overlap, "Intervals touching only at endpoints should not overlap"


def test_overlaps_stable_disjoint():
    # Test a stable case where intervals are completely disjoint
    a_start = 1
    a_end = 3
    b_start = 5
    b_end = 7
    expected_overlap = False

    result = overlaps(a_start, a_end, b_start, b_end)

    assert result == expected_overlap, "Completely disjoint intervals should not overlap"
