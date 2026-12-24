### Intent
The change adds a boundary check to ensure that the combination of the starting hour and the requested duration does not exceed the 24-hour limit of the operational day. This prevents scheduling windows from spilling past midnight.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `start_hour=20`, `hours=5` (`start_hour + hours = 25`) | Returns `True` (only checked individual bounds) | Returns `False` (fails the new `> 24` check) |
| `start_hour=20`, `hours=4` (`start_hour + hours = 24`) | Returns `True` | Returns `True` |
| `start_hour=6`, `hours=18` (`start_hour + hours = 24`) | Returns `True` | Returns `True` |

### Boundary & Edge Cases
- **The 24-Hour Threshold (`start_hour + hours == 24`)**: This is the exact limit. Any combination where `start_hour + hours` equals 24 is permitted (returns `True`).
- **The 25-Hour Threshold (`start_hour + hours == 25`)**: This is the strict boundary where the new guard triggers. Any combination resulting in 25 or greater is rejected (returns `False`).

### Unchanged Behavior
- `start_hour` values strictly outside the range of 6 through 22 still return `False` independently of the new check.
- `hours` values strictly outside the range of 1 through 10 still return `False` independently of the new check.
- Valid combinations where `start_hour + hours <= 24` behave identically to the old implementation and return `True`.