### Intent
The logic was changed from checking for any overlapping intervals to checking capacity on a per-night basis. This correctly satisfies hotel/room booking requirements where availability must be validated across every individual night of a multi-night stay rather than just counting total intersecting bookings.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `supply=1`, `bookings=[(0, 5)]`, `req_start=2`, `req_end=4` | Returns `False` (because `(0, 5)` overlaps with `[2, 4)`, making total demand `1 + 1 > 1`) | Returns `True` if the supply recovers or if staggered, but here returns `False` (wait, overlapping night-by-night yields the same if fully covered. Let's use a staggered case:) |
| `supply=1`, `bookings=[(0, 2), (3, 5)]`, `req_start=1`, `req_end=4` | Returns `False` (counts **2** total overlapping bookings: `(0,2)` and `(3,5)` both intersect `[1,4)`), exceeding supply. | Returns `True` (Night 1 has demand 1, Night 2 has demand 0, Night 3 has demand 1. No single night exceeds supply of 1). |

### Boundary & Edge Cases
- **Staggered Multi-Night Bookings**: A request spanning a gap between existing bookings (`req_start` to `req_end` overlaps with multiple bookings that do not overlap with *each other*) will now be correctly permitted if individual nights do not exceed capacity, whereas the old version incorrectly rejected it due to a global overlap count.
- **Zero-length Request (`req_start == req_end`)**: The new version immediately returns `True` as the range is empty; the old version would similarly return `True` because overlapping count would be 0.

### Unchanged Behavior
- Requests that completely overlap with existing bookings on every single requested night and exceed supply continue to be correctly rejected (`False`).
- Requests well within available supply limits continue to return `True`.