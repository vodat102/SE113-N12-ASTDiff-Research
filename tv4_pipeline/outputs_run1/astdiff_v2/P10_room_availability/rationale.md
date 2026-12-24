### Intent
The function was refactored from checking global interval overlap to checking capacity on a per-night basis. This ensures that the requested booking does not exceed the available supply on *any single night* within the date range, rather than simply counting the total number of overlapping bookings.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| A booking overlaps with the requested range, but they occur on completely different, non-overlapping subsets of nights within that range (such that max concurrent bookings never exceed supply). | Returns `False` because it counted any booking intersecting the broader `[req_start, req_end)` interval. | Returns `True` because peak concurrent demand on any individual night is within `supply`. |
| A single night within the range exceeds capacity, even though the total count of intersecting bookings over the whole range is low. | Returns `True` (if total overlapping bookings + 1 <= supply). | Returns `False` because it detects the specific peak conflict on that individual night. |

### Boundary & Edge Cases
- **Interval Overlap vs. Point-in-Time Density:** The old code used interval intersection (`s < req_end and req_start < e`), which triggers for any booking touching the range. The new code evaluates discrete nights (`range(req_start, req_end)` with `s <= night < e`), shifting the boundary from an interval-based overlap count to a maximum concurrent point-in-time density check.

### Unchanged Behavior
- If `supply` is 0 or negative, or if the requested range is empty (`req_start == req_end`), the outcome remains consistent (empty range correctly loops zero times and returns `True`).