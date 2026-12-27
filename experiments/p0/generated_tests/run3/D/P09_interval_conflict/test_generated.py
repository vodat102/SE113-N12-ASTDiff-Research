from target import overlaps

def test_overlaps_strict_inequality_boundary():
    a_start = 0
    a_end = 5
    b_start = 5
    b_end = 10
    expected_overlap = False
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    assert actual_overlap == expected_overlap, "Touch at endpoints should not overlap under strict inequality"

def test_overlaps_strict_inequality_stable():
    a_start = 0
    a_end = 5
    b_start = 4
    b_end = 10
    expected_overlap = True
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    assert actual_overlap == expected_overlap, "Ranges with internal overlap should still overlap under strict inequality"

def test_overlaps_disjoint():
    a_start = 0
    a_end = 2
    b_start = 3
    b_end = 5
    expected_overlap = False
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    assert actual_overlap == expected_overlap, "Completely separated ranges should not overlap"
