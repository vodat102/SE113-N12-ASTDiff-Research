from target import overlaps

def test_overlaps_boundary_case():
    a_start = 0
    a_end = 5
    b_start = 5
    b_end = 10
    
    expected_overlap = False
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    
    assert actual_overlap is expected_overlap, "Intervals touching at the exact boundary point should not be considered overlapping under exclusive behavior."

def test_overlaps_proper_overlap_stable_case():
    a_start = 0
    a_end = 5
    b_start = 4
    b_end = 10
    
    expected_overlap = True
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    
    assert actual_overlap is expected_overlap, "Intervals with a proper intersection greater than a single point should continue to overlap."

def test_overlaps_disjoint_stable_case():
    a_start = 0
    a_end = 5
    b_start = 6
    b_end = 10
    
    expected_overlap = False
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    
    assert actual_overlap is expected_overlap, "Completely separated intervals should not overlap."
