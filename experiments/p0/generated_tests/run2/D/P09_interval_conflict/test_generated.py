from target import overlaps

def test_overlaps_strict_inequality_boundary():
    a_start = 1
    a_end = 5
    b_start = 5
    b_end = 10
    expected_overlap = False
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    assert actual_overlap is expected_overlap, "Touch-point boundaries should not overlap under strict inequality"

def test_overlaps_stable_case_disjoint():
    a_start = 1
    a_end = 3
    b_start = 4
    b_end = 6
    expected_overlap = False
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    assert actual_overlap is expected_overlap, "Disjoint intervals should not overlap"

def test_overlaps_stable_case_overlapping():
    a_start = 1
    a_end = 5
    b_start = 3
    b_end = 7
    expected_overlap = True
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    assert actual_overlap is expected_overlap, "Partially intersecting intervals should overlap"
