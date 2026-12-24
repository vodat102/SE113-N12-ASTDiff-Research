from target import overlaps


def test_overlaps_no_overlap_before():
    # Interval A is strictly before Interval B
    assert overlaps(1, 3, 4, 6) is False


def test_overlaps_no_overlap_after():
    # Interval A is strictly after Interval B
    assert overlaps(4, 6, 1, 3) is False


def test_overlaps_touching_endpoints_a_before_b():
    # Interval A ends exactly where Interval B starts (exclusive boundary)
    assert overlaps(1, 3, 3, 5) is False


def test_overlaps_touching_endpoints_b_before_a():
    # Interval B ends exactly where Interval A starts (exclusive boundary)
    assert overlaps(3, 5, 1, 3) is False


def test_overlaps_partial_overlap_left():
    # Interval A starts before B and ends inside B
    assert overlaps(1, 4, 3, 6) is True


def test_overlaps_partial_overlap_right():
    # Interval A starts inside B and ends after B
    assert overlaps(3, 6, 1, 4) is True


def test_overlaps_contained_within():
    # Interval A is completely inside Interval B
    assert overlaps(2, 4, 1, 5) is True


def test_overlaps_contains_other():
    # Interval A completely contains Interval B
    assert overlaps(1, 5, 2, 4) is True


def test_overlaps_exact_match():
    # Interval A and Interval B are identical
    assert overlaps(2, 5, 2, 5) is True


def test_overlaps_negative_coordinates():
    # Handling negative numbers
    assert overlaps(-5, -2, -3, 0) is True
    assert overlaps(-5, -3, -2, 0) is False


def test_overlaps_zero_length_interval_a():
    # Edge case where interval A has zero length (start == end)
    # 3 < 3 and 3 < 3 -> False
    assert overlaps(3, 3, 1, 5) is False


def test_overlaps_zero_length_interval_b():
    # Edge case where interval B has zero length (start == end)
    # 1 < 3 and 3 < 5 -> True? Wait: overlaps(1, 5, 3, 3) -> 1 < 3 and 3 < 5 -> True
    # Let's verify formula: a_start < b_end (1 < 3 -> T) and b_start < a_end (3 < 5 -> T) -> True
    # Actually, a zero-width interval at 3 overlaps with (1, 5) because 3 is strictly inside (1, 5).
    assert overlaps(1, 5, 3, 3) is True
