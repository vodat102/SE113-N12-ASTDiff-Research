from target import overlaps


def test_overlaps_no_overlap_before():
    # Interval A is strictly before Interval B
    assert overlaps(1, 3, 4, 6) is False


def test_overlaps_no_overlap_after():
    # Interval A is strictly after Interval B
    assert overlaps(4, 6, 1, 3) is False


def test_overlaps_touching_at_end_and_start():
    # Interval A ends exactly where Interval B starts (exclusive boundary)
    assert overlaps(1, 3, 3, 5) is False


def test_overlaps_touching_at_start_and_end():
    # Interval A starts exactly where Interval B ends (exclusive boundary)
    assert overlaps(3, 5, 1, 3) is False


def test_overlaps_partial_overlap_left():
    # Interval A overlaps the left side of Interval B
    assert overlaps(1, 4, 3, 6) is True


def test_overlaps_partial_overlap_right():
    # Interval A overlaps the right side of Interval B
    assert overlaps(3, 6, 1, 4) is True


def test_overlaps_fully_contained():
    # Interval A is completely inside Interval B
    assert overlaps(2, 3, 1, 5) is True


def test_overlaps_fully_containing():
    # Interval A completely contains Interval B
    assert overlaps(1, 5, 2, 3) is True


def test_overlaps_exact_match():
    # Interval A and Interval B are identical
    assert overlaps(2, 5, 2, 5) is True


def test_overlaps_zero_length_interval():
    # Zero-length interval at the boundary
    assert overlaps(3, 3, 1, 5) is False


def test_overlaps_negative_coordinates():
    # Intervals with negative numbers
    assert overlaps(-5, -2, -3, 0) is True
    assert overlaps(-5, -4, -3, 0) is False
