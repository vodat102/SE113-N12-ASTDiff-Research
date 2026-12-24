### Intent
The change modifies the interval overlap condition from inclusive to exclusive boundaries. This ensures that contiguous intervals (where one interval ends exactly at the start of another) are no longer incorrectly flagged as overlapping.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `a` ends at 5, `b` starts at 5 (`1, 5` and `5, 10`) | `True` (considered overlapping at the boundary point `5`) | `False` (point-touching intervals do not overlap) |
| `a` ends at 4, `b` starts at 5 (`1, 4` and `5, 10`) | `False` (no overlap) | `False` (no overlap) |
| `a` ends at 6, `b` starts at 5 (`1, 6` and `5, 10`) | `True` (proper overlap) | `True` (proper overlap) |

### Boundary & Edge Cases
- **Exact Endpoint Equality (`a_end == b_start` or `b_end == a_start`)**: 
  - Under the OLD version, intervals meeting head-to-tail (e.g., `[1, 5]` and `[5, 10]`) returned `True`.
  - Under the NEW version, the boundary shifts such that meetings at the exact endpoint return `False`. An overlap now strictly requires a non-zero duration of intersection.

### Unchanged Behavior
- Intervals that are completely disjoint (e.g., `[1, 3]` and `[5, 10]`) continue to return `False`.
- Intervals with a strict interior intersection (e.g., `[1, 6]` and `[4, 8]`) continue to return `True`.