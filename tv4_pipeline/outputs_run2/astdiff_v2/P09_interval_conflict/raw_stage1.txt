### Intent
The change modifies the interval overlap logic from an inclusive boundary check to an exclusive boundary check. This ensures that adjacent intervals meeting strictly at their endpoints (e.g., `[1, 2]` and `[2, 3]`) are no longer considered overlapping.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `a = [1, 2], b = [2, 3]` (touching endpoints) | `True` (considered an overlap because `1 <= 2` and `2 <= 2`) | `False` (strictly non-overlapping because `1 < 2` but `2 < 2` is false) |
| `a = [1, 3], b = [2, 4]` (partial overlap) | `True` (`1 < 4` and `2 < 3`) | `True` (`1 < 4` and `2 < 3`) |
| `a = [1, 5], b = [2, 3]` (nested intervals) | `True` (`1 < 3` and `2 < 5`) | `True` (`1 < 3` and `2 < 5`) |

### Boundary & Edge Cases
- **Exact Endpoint Equality (`a_end == b_start` or `b_end == a_start`)**: 
  - Under the OLD version, if interval `A` ends precisely where interval `B` begins (e.g., `a_end = 5, b_start = 5`), `5 <= 5` evaluated to `True`, triggering an overlap.
  - Under the NEW version, `5 < 5` evaluates to `False`, correctly treating zero-width intersection at endpoints as non-overlapping (useful for scheduling contiguous time slots like 9:00–10:00 and 10:00–11:00).

### Unchanged Behavior
- Intervals that share any positive duration of time (e.g., `a = [1, 3], b = [2, 4]`) continue to return `True`.
- Completely disjoint intervals separated by a gap (e.g., `a = [1, 2], b = [3, 4]`) continue to return `False`.