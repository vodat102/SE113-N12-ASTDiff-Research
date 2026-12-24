### Intent
The change adds a boundary check to ensure that the scheduled operating window (defined by `start_hour` plus the duration `hours`) does not exceed the 24-hour limit of a single day, preventing overnight overflows.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `start_hour = 20, hours = 5` (`start_hour + hours = 25`) | Returns `True` (only checked individual bounds) | Returns `False` (violates the 24-hour max limit) |
| `start_hour = 20, hours = 4` (`start_hour + hours = 24`) | Returns `True` | Returns `True` (allowed since it hits exactly 24) |

### Boundary & Edge Cases
- **Threshold Boundary (`start_hour + hours == 24`)**: This is the exact cutoff. Any combination where the sum equals 24 passes the new check (`True`), whereas any sum of 25 or greater triggers the new guard and returns `False`.

### Unchanged Behavior
- `start_hour` values strictly outside the `[6, 22]` range continue to return `False` independently of the `hours` parameter.
- `hours` values strictly outside the `[1, 10]` range continue to return `False`.
- Valid ranges where `start_hour + hours <= 24` produce identical results (`True`) across both versions.