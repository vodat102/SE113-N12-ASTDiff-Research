from target import overlaps


def test_overlaps_point_touching_boundary_returns_false():
    a_start, a_end = 1, 5
    b_start, b_end = 5, 10
    expected_result = False

    actual_result = overlaps(a_start, a_end, b_start, b_end)

    assert actual_result == expected_result, "Point-touching intervals at endpoint 5 should not overlap under exclusive boundary rules"


def test_overlaps_strict_interior_intersection_returns_true():
    a_start, a_end = 1, 6
    b_start, b_end = 4, 8
    expected_result = True

    actual_result = overlaps(a_start, a_end, b_start, b_end)

    assert actual_result == expected_result, "Intervals with strict interior intersection must continue to return True"
