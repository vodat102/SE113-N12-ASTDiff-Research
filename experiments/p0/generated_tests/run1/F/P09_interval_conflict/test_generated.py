from target import overlaps

def test_overlaps_touching_endpoints():
    a_start = 0
    a_end = 5
    b_start = 5
    b_end = 10
    
    expected_result = False
    
    actual_result = overlaps(a_start, a_end, b_start, b_end)
    
    assert actual_result is expected_result, "Touching endpoints should not be considered an overlap under strict inequality."

def test_overlaps_partial_overlap():
    a_start = 0
    a_end = 6
    b_start = 4
    b_end = 10
    
    expected_result = True
    
    actual_result = overlaps(a_start, a_end, b_start, b_end)
    
    assert actual_result is expected_result, "Intervals that genuinely intersect beyond endpoints should be considered an overlap."

def test_overlaps_identical_intervals():
    a_start = 2
    a_end = 5
    b_start = 2
    b_end = 5
    
    expected_result = True
    
    actual_result = overlaps(a_start, a_end, b_start, b_end)
    
    assert actual_result is expected_result, "Identical intervals should be considered an overlap as a boundary case."
