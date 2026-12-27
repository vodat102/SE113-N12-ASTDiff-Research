from target import overlaps

def test_overlaps_strict_inequality_boundary():
    a_start = 0
    a_end = 5
    b_start = 5
    b_end = 10
    expected_overlap = False
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    assert actual_overlap == expected_overlap, "Adjacent intervals sharing an endpoint should not overlap with strict inequality"

def test_overlaps_strict_inequality_stable():
    a_start = 0
    a_end = 6
    b_start = 4
    b_end = 10
    expected_overlap = True
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    assert actual_overlap == expected_overlap, "Partially overlapping intervals should still overlap with strict inequality"

def test_overlaps_non_overlapping():
    a_start = 0
    a_end = 2
    b_start = 4
    b_end = 6
    expected_overlap = False
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    assert actual_overlap == expected_overlap, "Completely disjoint intervals should not overlap"
