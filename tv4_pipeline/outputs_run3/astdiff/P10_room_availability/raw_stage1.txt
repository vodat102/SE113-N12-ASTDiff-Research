### Intent
The implementation was changed from checking for a global overlap to simulating availability night-by-night across the requested range. This ensures that the requested booking does not exceed the total supply on *any single night*, rather than just checking if the total count of overlapping bookings exceeds capacity overall.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `supply=1`, `bookings=[(0, 10)]`, `req_start=5`, `req_end=15` | Returns `False` (overlapping count 1 + 1 > 1) | Returns `False` (overlaps on nights 5-9) |
| `supply=1`, `bookings=[(0, 5), (5, 10)]`, `req_start=2`, `req_end=8` | Returns `False` (overlapping count 2 + 1 > 1) | Returns `False` (exceeds supply on nights 2-4 and 5-7 independently) |
| `supply=1`, `bookings=[(0, 5), (5, 10)]`, `req_start=4`, `req_end=6` | Returns `False` (overlapping count 2 + 1 > 1) | Returns `False` (demand reaches 2 on night 4 and night 5) |

### Boundary & Edge Cases
- **Staggered Peak Demand:** A request that overlaps with multiple bookings whose peaks occur on *different* nights might have been incorrectly rejected by the old version (which counted total distinct overlapping bookings), but is correctly evaluated night-by-night in the new version.
- **Zero-length stays (`req_start == req_end`):** The new version immediately skips the loop and returns `True`, whereas the old version performed an overlap check that might have yielded different results if intervals were inclusive/exclusive.

### Unchanged Behavior
- Requests that completely fall outside of any existing bookings (`demand = 0` for all nights) continue to return `True` provided `supply >= 1`.
- Requests that strictly exceed available supply on every single overlapping night continue to return `False`.