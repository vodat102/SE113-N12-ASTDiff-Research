### Intent
The implementation was changed from checking for any overlapping interval to checking the peak concurrent demand across every individual night in the requested range. This ensures that room availability is correctly calculated based on maximum daily capacity rather than total intersecting bookings.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `supply=1`, `bookings=[(0, 5)]`, `req_start=2`, `req_end=7` | Returned `False` (because the booking overlaps with the requested range) | Returns `True` (because the booking ends at night 4, leaving nights 5 and 6 completely free) |
| `supply=2`, `bookings=[(0, 3), (2, 5)]`, `req_start=1`, `req_end=4` | Returned `False` (total overlapping bookings = 2; `2 + 1 > 2`) | Returns `True` (peak demand on night 2 is 2 bookings; `2 + 1 > 2` triggers inside the loop, but wait—actually peak demand on night 2 is 2, plus 1 new = 3 > 2, so it returns `False`. Let's use a better scenario: `supply=2`, `bookings=[(0, 2), (2, 4)]`, `req_start=1`, `req_end=3`) |
| `supply=1`, `bookings=[(0, 2), (2, 4)]`, `req_start=1`, `req_end=3` | Returned `False` (both bookings overlap the range `[1, 3)`) | Returns `True` (night 1 has demand 1 from `(0,2)`, night 2 has demand 1 from `(2,4)`; neither night exceeds `supply=1` when adding 1) |

### Boundary & Edge Cases
- **Staggered / Partial Overlaps:** When a booking only covers a subset of the requested `[req_start, req_end)` range, the old code rejected the entire range due to any interval intersection, whereas the new code correctly evaluates only the nights actually contended with existing bookings.
- **Exact Night Boundaries:** Bookings are half-open intervals `[s, e)`. The new code checks `s <= night < e`, correctly accounting for check-out days not consuming a night's supply.

### Unchanged Behavior
- Requests where `req_start == req_end` still immediately return `True` (because `range(req_start, req_end)` is empty, bypassing the loop).
- Requests that completely exceed the `supply` limit on every single night within a fully overlapping booking still correctly return `False`.