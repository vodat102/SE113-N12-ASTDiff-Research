### Intent
The interval overlap condition was tightened from inclusive to strict inequalities to ensure that back-to-back bookings (where one interval ends exactly when another starts) are no longer considered conflicting. This correctly handles touching intervals as non-overlapping.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `overlaps(1, 5, 5, 10)` (touching ends) | `True` (considered an overlap) | `False` (no overlap, strictly disjoint) |
| `overlaps(1, 5, 4, 10)` (proper overlap) | `True` | `True` |

### Boundary & Edge Cases
- When an existing booking ends at the exact timestamp a new booking starts (`a_end == b_start`), the old version returned `True`, whereas the new version returns `False`.
- When a new booking ends at the exact timestamp an existing booking starts (`b_end == a_start`), the old version returned `True`, whereas the new version returns `False`.

### Unchanged Behavior
- Intervals that share a true internal intersection (where `a_start < b_end` and `b_start < a_end` strictly holds) continue to return `True`.
- Intervals that are entirely disjoint with a gap between them continue to return `False`.