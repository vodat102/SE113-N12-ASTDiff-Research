from target import overlaps


def test_overlaps_touching_endpoints():
    assert overlaps(0, 5, 5, 10) is False


def test_overlaps_partial_overlap():
    assert overlaps(0, 6, 4, 10) is True


def test_overlaps_disjoint():
    assert overlaps(0, 4, 5, 10) is False
