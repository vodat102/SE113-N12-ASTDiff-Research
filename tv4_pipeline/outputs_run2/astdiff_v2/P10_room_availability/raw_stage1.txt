### Intent
The implementation was refactored from a coarse interval-overlap check to a granular, night-by-night capacity check. This correctly ensures that no single night within the requested range exceeds the total supply, fixing potential overestimation bugs that occurred when bookings only partially overlapped with the requested range.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `supply=1, bookings=[(0, 5)], req_start=2, req_end=4` | `False` (treated the partial overlap `(0, 5)` as a conflicting booking across the entire request range) | `True` (correctly checks night-by-night; nights 2 and 3 have demand 1, which equals supply 1) |
| `supply=1, bookings=[(0, 2)], req_start=2, req_end=4` | `False` (the old overlap condition `s < req_end and req_start < e` matched because `0 < 4` and `2 < 2` is false? Wait, `2 < 2` is false, so it returned `True`. Let's use a true positive: `req_start=1, req_end=3` with booking `(2, 4)`) | |
| `supply=1, bookings=[(2, 4)], req_start=1, req_end=3` | `True` (old overlap `1 < 4 and 1 < 4` evaluated to true, `overlapping` became 1, `1 + 1 <= 1` was `False`) | `False` (night 2 hits booking `(2, 4)`, demand becomes 1, `1 + 1 > 1` triggers `False`) |

### Boundary & Edge Cases
- **Partial Overlaps:** The old version checked interval intersection (`s < req_end and req_start < e`), which counted any booking touching the requested range *at all* as overlapping the entire duration. The new version evaluates each integer `night` in `[req_start, req_end)` independently using `s <= night < e`.
- **Exclusive End Boundary (`req_end`):** Because the loop uses `range(req_start, req_end)`, nights up to `req_end - 1` are checked, and a booking ending exactly at `req_end` (`e == req_end`) does not contribute demand to `req_end - 1` (since `night < e` evaluates to `req_end - 1 < req_end`, which is true, but for `night == req_end`, it is out of range).

### Unchanged Behavior
- Requests where `req_start == req_end` (empty range) immediately return `True` (the loop does not execute, returns `True`).
- Bookings that completely encompass or are entirely disjoint from the request range maintain consistent handling (though granularly verified in the new version).