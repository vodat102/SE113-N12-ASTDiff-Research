def is_available(supply, bookings, req_start, req_end):
    overlapping = 0
    for (s, e) in bookings:
        if s < req_end and req_start < e:
            overlapping += 1
    return overlapping + 1 <= supply
