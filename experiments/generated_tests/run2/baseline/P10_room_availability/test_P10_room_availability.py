from target import is_available


def test_is_available_basic_success():
    """Test when supply is sufficient and there are no bookings."""
    supply = 2
    bookings = []
    # Requesting nights 1 to 3 (night 1, 2)
    assert is_available(supply, bookings, 1, 3) is True


def test_is_available_single_night_success():
    """Test a single night request where demand is well below supply."""
    supply = 5
    bookings = [(1, 5), (2, 4)]
    # Night 2 demand is 2. New booking demand = 3. 3 <= 5.
    assert is_available(supply, bookings, 2, 3) is True


def test_is_available_exact_capacity_success():
    """Test when the new booking exactly reaches the supply limit."""
    supply = 2
    bookings = [(1, 4)]  # Demand for night 2 is 1
    # Adding one more booking on night 2 makes demand 2, which equals supply 2.
    assert is_available(supply, bookings, 2, 3) is True


def test_is_available_exceeds_supply_failure():
    """Test when the new booking exceeds the available supply on at least one night."""
    supply = 2
    bookings = [(1, 5), (2, 6)]  # Demand for night 2 and 3 is 2
    # Adding a booking for [2, 4) will make demand 3 on nights 2 and 3, exceeding supply 2.
    assert is_available(supply, bookings, 2, 4) is False


def test_is_available_partial_overlap_failure():
    """Test failure when supply is exceeded only on one of the requested nights."""
    supply = 1
    bookings = [(3, 6)]  # Night 5 has demand 1
    # Request [4, 7): night 5 has existing demand 1, new demand + 1 = 2 > supply 1.
    assert is_available(supply, bookings, 4, 7) is False


def test_is_available_zero_length_request():
    """Test when the requested time range is empty (req_start == req_end)."""
    supply = 1
    bookings = [(1, 5)]
    # Loop over range(req_start, req_end) won't execute, should return True.
    assert is_available(supply, bookings, 3, 3) is True


def test_is_available_adjacent_bookings():
    """Test bookings that touch boundaries without overlapping (half-open intervals)."""
    supply = 1
    bookings = [(1, 3), (3, 5)]
    # Requesting [3, 4) should not conflict with (1, 3) or (3, 5).
    assert is_available(supply, bookings, 3, 4) is True


def test_is_available_zero_supply_failure():
    """Test when supply is zero and any request is made."""
    supply = 0
    bookings = []
    assert is_available(supply, bookings, 1, 2) is False
