from target import overlaps
import pytest


def test_overlaps_boundary_touching():
    assert overlaps(0, 5, 5, 10) is False


def test_overlaps_stable_overlap():
    assert overlaps(0, 5, 4, 10) is True


def test_overlaps_stable_disjoint():
    assert overlaps(0, 5, 6, 10) is False
