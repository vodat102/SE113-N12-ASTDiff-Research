### Intent
The logic was updated to prevent scheduling that extends past the 24-hour daily limit, ensuring shifts do not roll over past midnight. This satisfies a business rule restricting total daily operational hours.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `start_hour=20`, `hours=5` | Returns `True` (since `20 >= 6`, `20 <= 22`, and `5` is within `1..10`) | Returns `False` (because `20 + 5 = 25`, which exceeds 24) |
| `start_hour=22`, `hours=2` | Returns `True` (since `22` is the max start hour and `hours` is within range) | Returns `False` (because `22 + 2 = 24`, wait — `start_hour + hours > 24` means `24 > 24` is `False`, so it returns `True`. Let's use `start_hour=22`, `hours=3`) |
| `start_hour=22`, `hours=3` | Returns `True` | Returns `False` (because `22 + 3 = 25 > 24`) |

### Boundary & Edge Cases
- `start_hour=20, hours=4`: Returns `True` exactly at the boundary (`20 + 4 = 24`).
- `start_hour=20, hours=5`: Triggers the new guard and returns `False` (`20 + 5 = 25 > 24`).

### Unchanged Behavior
- Inputs where `start_hour` is strictly outside the `[6, 22]` range continue to return `False` immediately via the first check.
- Inputs where `hours` is outside the `[1, 10]` range continue to return `False` immediately via the second check.
- Valid configurations where `start_hour + hours <= 24` still return `True`.