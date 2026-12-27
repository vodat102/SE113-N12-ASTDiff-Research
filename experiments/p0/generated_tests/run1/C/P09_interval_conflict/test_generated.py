from target import overlaps


def test_overlaps_boundary_touching_endpoints():
    a_start = 0
    a_end = 5
    b_start = 5
    b_end = 10
    expected_overlap = True
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result == expected_overlap, "Overlapping at the exact touching boundary should return True under current behavior"


def test_overlaps_stable_clearly_overlapping():
    a_start = 0
    a_end = 6
    b_start = 4
    b_end = 8
    expected_overlap = True
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result == expected_overlap, "Intervals with a clear interior intersection should return True"


def test_overlaps_stable_disjoint():
    a_start = 0
    a_end = 4
    b_start = 5
    b_end = 8
    expected_overlap = False
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result == expected_overlap, "Completely disjoint intervals should return False"
