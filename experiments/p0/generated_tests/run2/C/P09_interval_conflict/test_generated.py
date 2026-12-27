from target import overlaps


def test_overlaps_boundary_touching_endpoints():
    a_start_val = 1
    a_end_val = 5
    b_start_val = 5
    b_end_val = 9
    expected_overlap = False

    result = overlaps(a_start_val, a_end_val, b_start_val, b_end_val)

    assert (
        result == expected_overlap
    ), "Touching endpoints should not overlap under current behavior"


def test_overlaps_stable_strict_interior_overlap():
    a_start_val = 1
    a_end_val = 5
    b_start_val = 2
    b_end_val = 4
    expected_overlap = True

    result = overlaps(a_start_val, a_end_val, b_start_val, b_end_val)

    assert (
        result == expected_overlap
    ), "Strictly nested intervals should overlap under current behavior"


def test_overlaps_stable_disjoint():
    a_start_val = 1
    a_end_val = 3
    b_start_val = 4
    b_end_val = 6
    expected_overlap = False

    result = overlaps(a_start_val, a_end_val, b_start_val, b_end_val)

    assert (
        result == expected_overlap
    ), "Disjoint intervals should not overlap under current behavior"
