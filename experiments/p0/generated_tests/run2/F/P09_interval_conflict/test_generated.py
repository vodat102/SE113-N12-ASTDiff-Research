from target import overlaps

def test_overlaps_boundary_touching_intervals():
    a_start = 0
    a_end = 5
    b_start = 5
    b_end = 10
    
    expected_overlap = False
    
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    
    assert actual_overlap is expected_overlap, "Adjacent intervals touching at a single boundary point should not overlap under strict inequality."

def test_overlaps_stable_disjoint_intervals():
    a_start = 0
    a_end = 5
    b_start = 6
    b_end = 10
    
    expected_overlap = False
    
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    
    assert actual_overlap is expected_overlap, "Disjoint intervals separated by a gap should not overlap."

def test_overlaps_stable_partial_internal_overlap():
    a_start = 0
    a_end = 5
    b_start = 4
    b_end = 10
    
    expected_overlap = True
    
    actual_overlap = overlaps(a_start, a_end, b_start, b_end)
    
    assert actual_overlap is expected_overlap, "Intervals with a partial internal overlap should overlap."
