### Intent
The pricing logic for hourly charges was adjusted to reduce the rate of increase for hours beyond the initial 3-hour threshold and to remove the previous 100% cap. Specifically, the increment per extra hour dropped from 15% to 10%, altering the scaling curve for longer durations.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `hours = 4` | Returns `45%` of the nightly rate (via `min(100, 30 + 15 * 1)`) | Returns `40%` of the nightly rate (`30 + 10 * 1`) |
| `hours = 8` | Caps at `100%` of the nightly rate (`min(100, 30 + 15 * 5)` = 105 capped to 100) | Returns `80%` of the nightly rate (`30 + 10 * 5` = 80) |
| `hours = 10` | Caps at `100%` of the nightly rate (`min(100, 30 + 15 * 7)` = 135 capped to 100) | Returns `100%` of the nightly rate (`30 + 10 * 7` = 100) |
| `hours = 12` | Caps at `100%` of the nightly rate (`min(100, 30 + 15 * 9)` = 165 capped to 100) | Returns `120%` of the nightly rate (`30 + 10 * 9` = 120) |

### Boundary & Edge Cases
- **Cap Removal (High Hours):** In the old implementation, any input of `hours >= 8` resulted in a capped ratio of `100`. In the new version, the ratio scales indefinitely beyond 100% for `hours > 10` (e.g., `hours = 11` yields `110%`).
- **Crossing the Threshold:** At `hours = 4`, the old version stepped up by 15% (to 45%), whereas the new version steps up by 10% (to 40%).

### Unchanged Behavior
- Inputs where `hours <= 3` continue to return `30%` of the nightly rate.
- The base rounding logic (`round_vnd`) and use of `Decimal` for financial calculations remain identical.