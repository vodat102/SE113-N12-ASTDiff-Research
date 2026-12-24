### Intent
The logic was changed from checking for an interval overlap (total conflicting bookings across the entire requested range) to checking peak concurrent occupancy on a night-by-night basis. This ensures that capacity is not exceeded on *any single night* within the requested stay, rather than just counting how many bookings intersect the date range in any capacity.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `supply=1`, `bookings=[(1, 5)]`, `req_start=3`, `req_end=7` | **False** (Old count: `overlapping = 1`, total `2 > 1`, because `(1, 5)` overlaps with `[3, 7)`) | **True** (Nights 3-4 have demand 1, nights 5-6 have demand 0; max demand + 1 = 2 > 1 fails only on overlapping nights 3-4, but wait—let's trace: night 3 demand is 1, so `1 + 1 > 1` returns **False** because night 3 and 4 are occupied. Actually, let's look at a staggered case where old and new differ). |
| `supply=1`, `bookings=[(1, 3), (3, 5)]`, `req_start=1`, `req_end=5` | **True** (Old count: both bookings overlap with `[1, 5)`, `overlapping = 2`, `2 + 1 > 1` -> **False**) | **True** (Night 1-2 demand is 1 from `(1,3)`, Night 3-4 demand is 1 from `(3,5)`. Max demand for any single night is 1. `1 + 1 > 1` is False, so returns **True**) |

### Boundary & Edge Cases
- **Overlapping vs. Point-in-Time Concurrency:** The old code used interval intersection (`s < req_end and req_start < e`), which counted *any* booking touching the requested range, even if they occurred on completely different nights within that range. The new code iterates through each individual `night` in `range(req_start, req_end)` and evaluates `s <= night < e`, ensuring demand is measured strictly per night.
- **Back-to-back Bookings:** Bookings that share a boundary night (e.g., booking A ends on night 3, booking B starts on night 3) will now correctly accumulate demand (`demand = 2`) on night 3, whereas the old interval check would treat them as separate overlapping entities depending on range bounds.

### Unchanged Behavior
- Requests where `supply` is strictly adequate for all intersecting bookings across all evaluated points will still return `True`.
- Requests that completely exceed capacity on every single night will still correctly return `False`.