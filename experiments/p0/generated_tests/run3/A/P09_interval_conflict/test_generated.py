from target import overlaps


def test_overlaps_boundary_case():
    a_start = 1
    a_end = 5
    b_start = 5
    b_end = 10
    expected_overlap = False

    result = overlaps(a_start, a_end, b_start, b_end)

    assert result == expected_overlap, "Adjacent intervals sharing an endpoint should not be considered overlapping"


def test_overlaps_stable_case():
    a_start = 1
    a_end = 5
    b_start = 6
    b_end = 10
    expected_overlap = False

    result = overlaps(a_start, a_end, b_start, b_end)

    assert result == expected_overlap, "Completely disjoint intervals should not be considered overlapping"


def test_overlaps_overlapping_case():
    a_start = 1
    a_end = 6
    b_start = 4
    b_end = 10
    expected_overlap = True

    result = overlaps(a_start, a_end, b_start, b_end)

    assert result == expected_overlap, "Intervals that partially share a range should be considered overlapping"
