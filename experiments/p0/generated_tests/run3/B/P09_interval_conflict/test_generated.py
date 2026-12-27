from target import overlaps


def test_overlaps_boundary_case():
    a_start = 1
    a_end = 5
    b_start = 5
    b_end = 10
    expected_overlap = False
    
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    
    assert actual_overlap == expected_overlap, "Intervals touching at endpoint should not overlap in the current behavior"


def test_overlaps_stable_case():
    a_start = 1
    a_end = 5
    b_start = 6
    b_end = 10
    expected_overlap = False
    
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    
    assert actual_overlap == expected_overlap, "Disjoint intervals should not overlap"


def test_overlaps_active_overlap():
    a_start = 1
    a_end = 5
    b_start = 3
    b_end = 6
    expected_overlap = True
    
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    
    assert actual_overlap == expected_overlap, "Partially intersecting intervals should overlap"
