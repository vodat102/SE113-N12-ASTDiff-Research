from datetime import date
import pytest

from target import guest_category, age_at, classify


def test_guest_category_infant_typical():
    # Age 3 (well below 6)
    assert guest_category("2020-05-15", "2023-08-20") == "INFANT"


def test_guest_category_infant_boundary():
    # Age 5, birthday hasn't occurred yet in the check-in year
    assert guest_category("2018-12-10", "2024-06-01") == "INFANT"
    # Age exactly 5, birthday has occurred
    assert guest_category("2018-05-15", "2023-05-15") == "INFANT"
    # Age 5, day before 6th birthday
    assert guest_category("2018-05-15", "2024-05-14") == "INFANT"


def test_guest_category_child_boundary():
    # Age exactly 6 on check-in day
    assert guest_category("2018-05-15", "2024-05-15") == "CHILD"
    # Age 6, a few months past birthday
    assert guest_category("2017-01-01", "2023-08-01") == "CHILD"
    # Age 11, day before 12th birthday
    assert guest_category("2012-05-15", "2024-05-14") == "CHILD"


def test_guest_category_adult_boundary():
    # Age exactly 12 on check-in day
    assert guest_category("2012-05-15", "2024-05-15") == "ADULT"
    # Age 12, past birthday
    assert guest_category("2010-01-01", "2023-06-01") == "ADULT"


def test_guest_category_adult_typical():
    # Typical adult age
    assert guest_category("1990-07-20", "2023-01-01") == "ADULT"


def test_guest_category_leap_year_birthday():
    # Born on leap day (Feb 29), checking in on a non-leap year (Feb 28 vs Mar 1)
    # 2020-02-29 to 2024-02-28 (Age 3, almost 4)
    assert guest_category("2020-02-29", "2024-02-28") == "INFANT"
    # 2020-02-29 to 2024-02-29 (Age 4)
    assert guest_category("2020-02-29", "2024-02-29") == "INFANT"


def test_age_at_helper():
    assert age_at("2000-01-01", "2020-01-01") == 20
    assert age_at("2000-06-15", "2020-06-14") == 19
    assert age_at("2000-06-15", "2020-06-15") == 20


def test_classify_helper():
    assert classify(0) == "INFANT"
    assert classify(5) == "INFANT"
    assert classify(6) == "CHILD"
    assert classify(11) == "CHILD"
    assert classify(12) == "ADULT"
    assert classify(100) == "ADULT"


def test_invalid_date_format():
    with pytest.raises(ValueError):
        guest_category("2020/05/15", "2023-08-20")
    with pytest.raises(ValueError):
        guest_category("2020-05-15", "invalid-date")
