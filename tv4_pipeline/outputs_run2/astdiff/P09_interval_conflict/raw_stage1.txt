### Intent
The interval overlap condition was updated from inclusive to exclusive boundaries (`<=` to `<`) to ensure that back-to-back bookings (where one interval ends exactly when another starts) are no longer incorrectly flagged as conflicts.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `(1, 5)` and `(5, 10)` | `True` (considered an overlap at point `5`) | `False` (touching intervals do not overlap) |
| `(1, 5)` and `(4, 10)` | `True` (partial overlap) | `True` (partial overlap remains valid) |

### Boundary & Edge Cases
- **Exact Endpoint Touching:** Intervals where `a_end == b_start` or `b_end == a_start` now return `False` (previously returned `True`).

### Unchanged Behavior
- Intervals that share any positive duration of time (e.g., `(1, 5)` and `(3, 7)`) continue to correctly return `True`.
- Completely disjoint intervals (e.g., `(1, 2)` and `(3, 4)`) continue to correctly return `False`.