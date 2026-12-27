from target import overlaps


def test_overlaps_adjacent_boundary():
    a_start = 0
    a_end = 5
    b_start = 5
    b_end = 10
    
    result = overlaps(a_start, a_end, b_start, b_end)
    
    expected_overlap = False
    assert result == expected_overlap, "Adjacent intervals touching at a single point should not overlap under exclusive comparison"


def test_overlaps_internal_intersection():
    a_start = 0
    a_end = 5
    b_start = 4
    b_end = 10
    
    result = overlaps(a_start, a_end, b_start, b_end)
    
    expected_overlap = True
    assert result == expected_overlap, "Intervals with a partial internal overlap should overlap"


def test_overlaps_disjoint():
    a_start = 0
    a_end = 5
    b_start = 6
    b_end = 10
    
    result = overlaps(a_start, a_end, b_start, b_end)
    
    expected_overlap = False
    assert result == expected_overlap, "Disjoint intervals separated by a gap should not overlap"
