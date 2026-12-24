### Intent
The logic was updated to prevent scheduling that extends past midnight (hour 24), ensuring that shifts or durations strictly fit within the allowed daily operational window. This satisfies the requirement that hourly allocations cannot cross the 24-hour boundary.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `start_hour=20`, `hours=5` | Returns `True` (only checked `start_hour <= 22` and `hours <= 10`) | Returns `False` (fails `20 + 5 > 24` check) |
| `start_hour=22`, `hours=2` | Returns `True` | Returns `False` (fails `22 + 2 > 24` check) |
| `start_hour=10`, `hours=10` | Returns `True` | Returns `True` (`10 + 10 = 20`, which is $\le 24$) |

### Boundary & Edge Cases
- `start_hour=14`, `hours=10`: Exactly hits the boundary where `14 + 10 = 24`, returning `True`.
- `start_hour=15`, `hours=10`: Crosses the boundary where `15 + 10 = 25`, triggering the new guard to return `False`.

### Unchanged Behavior
- Validations for `start_hour` being strictly less than 6 or greater than 22 continue to return `False`.
- Validations for `hours` being less than 1 or greater than 10 continue to return `False`.