def is_available(supply, bookings, req_start, req_end):
    """True if every night in [req_start, req_end) still has a free unit."""
    for night in range(req_start, req_end):
        demand = 0
        for (s, e) in bookings:
            if s <= night < e:
                demand += 1
        if demand + 1 > supply:
            return False
    return True
