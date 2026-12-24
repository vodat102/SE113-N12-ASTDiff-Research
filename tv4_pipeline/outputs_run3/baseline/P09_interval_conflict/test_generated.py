from target import overlaps


def test_overlaps_typical_overlap():
    # Interval B is entirely inside A
    assert overlaps(1, 5, 2, 4) is True
    # Interval A is entirely inside B
    assert overlaps(2, 4, 1, 5) is True
    # Partial overlap (B starts inside A)
    assert overlaps(1, 4, 3, 6) is True
    # Partial overlap (A starts inside B)
    assert overlaps(3, 6, 1, 4) is True


def test_overlaps_no_overlap():
    # B is completely before A
    assert overlaps(3, 6, 1, 2) is False
    # B is completely after A
    assert overlaps(1, 2, 3, 6) is False


def test_overlaps_touching_boundaries():
    # A ends exactly when B starts (no overlap)
    assert overlaps(1, 3, 3, 5) is False
    # B ends exactly when A starts (no overlap)
    assert overlaps(3, 5, 1, 3) is False


def test_overlaps_identical_intervals():
    # Exact same start and end
    assert overlaps(1, 5, 1, 5) is True


def test_overlaps_subset_exact_endpoints():
    # B shares start with A, ends before A
    assert overlaps(1, 5, 1, 3) is True
    # B shares end with A, starts after A
    assert overlaps(1, 5, 3, 5) is True


def test_overlaps_negative_and_zero_values():
    # Intervals with negative numbers and zero
    assert overlaps(-5, 0, -2, 3) is True
    assert overlaps(-5, -2, -1, 2) is False
