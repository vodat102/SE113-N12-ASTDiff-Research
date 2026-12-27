from target import overlaps

def test_overlaps_boundary_touch():
    a_start = 0
    a_end = 5
    b_start = 5
    b_end = 10
    expected_overlap = True
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result == expected_overlap, f"Expected boundary touch to overlap under current behavior, got {result}"

def test_overlaps_stable_proper():
    a_start = 0
    a_end = 5
    b_start = 4
    b_end = 10
    expected_overlap = True
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result == expected_overlap, f"Expected proper overlap to return {expected_overlap}, got {result}"

def test_overlaps_stable_disjoint():
    a_start = 0
    a_end = 5
    b_start = 6
    b_end = 10
    expected_overlap = False
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result == expected_overlap, f"Expected disjoint intervals to return {expected_overlap}, got {result}"
