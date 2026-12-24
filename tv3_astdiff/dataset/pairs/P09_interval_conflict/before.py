def overlaps(a_start, a_end, b_start, b_end):
    return a_start <= b_end and b_start <= a_end


def count_conflicts(bookings, start, end):
    return sum(1 for (s, e) in bookings if overlaps(s, e, start, end))
