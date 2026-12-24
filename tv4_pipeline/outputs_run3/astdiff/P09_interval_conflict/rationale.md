### Intent
The interval overlap logic was updated from inclusive `<=` to strict `<` inequality to treat touching intervals (where one ends exactly when the other starts) as non-overlapping. This satisfies requirements where adjacent time slots or bookings are allowed to be contiguous without triggering a conflict.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `overlaps(1, 5, 5, 10)` (Meeting ends right as next begins) | `True` (considered an overlap) | `False` (treated as non-overlapping) |
| `overlaps(1, 5, 4, 10)` (Intervals partially overlap) | `True` | `True` |

### Boundary & Edge Cases
- When `a_end == b_start` (e.g., `overlaps(1, 2, 2, 3)`), the old version returned `True`, but the new version correctly returns `False` for strictly adjacent intervals.

### Unchanged Behavior
- Intervals that share an interior intersection (where `a_start < b_end` and `b_start < a_end` strictly holds) continue to return `True`.
- Completely disjoint intervals (e.g., `overlaps(1, 2, 3, 4)`) continue to return `False`.