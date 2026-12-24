### Intent
The pricing logic for hourly charges has been updated to decrease the rate of increase for extra hours beyond 3 hours (from 15% to 10% per hour) and to remove the 100% maximum cap. This satisfies a business rule change making extended hourly charges more gradual and potentially exceeding the nightly rate for very long durations.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `hours = 4`, `nightly_rate = 100000` | Returns `45000` (`30 + 15*(1) = 45%`) | Returns `40000` (`30 + 10*(1) = 40%`) |
| `hours = 10`, `nightly_rate = 100000` | Returns `100000` (capped at `100%`) | Returns `100000` (`30 + 10*(7) = 100%`) |
| `hours = 11`, `nightly_rate = 100000` | Returns `100000` (capped at `100%`) | Returns `110000` (`30 + 10*(8) = 110%`) |

### Boundary & Edge Cases
- **Cap Removal (Hours > 10):** In the old version, any duration of 10 hours or more was hard-capped at 100% via `min(100, ...)`. In the new version, the ratio scales linearly past 10 hours without limit (e.g., 11 hours yields 110%).
- **Rate of Increase:** The slope changed from +15% per hour to +10% per hour for every hour strictly greater than 3.

### Unchanged Behavior
- Durations of 3 hours or fewer (`hours <= 3`) continue to return the baseline 30% ratio.
- The rounding mechanism (`round_vnd` using `ROUND_HALF_UP`) and decimal arithmetic applied to `nightly_rate` remain unaffected.