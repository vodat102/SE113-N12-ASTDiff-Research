### Intent
The change refines the early check-in surcharge tiers to introduce a more granular fee structure for early morning arrivals, satisfying requirement BR-10 by adding a 50% surcharge tier for arrivals between 6:00 AM and noon.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Check-in at 05:59 (`t = 359`) | Returned `50`% surcharge (fell through to `else`) | Returns `100`% surcharge (hits the new `else` branch) |
| Check-in at 06:00 (`t = 360`) | Returned `50`% surcharge (fell through to `else`) | Returns `50`% surcharge (hits the new `elif t >= 6 * 60` branch) |
| Check-in at 11:59 (`t = 719`) | Returned `50`% surcharge (fell through to `else`) | Returns `50`% surcharge (hits the new `elif t >= 6 * 60` branch) |

### Boundary & Edge Cases
- **`t = 360` (06:00 AM):** This is the newly introduced boundary. Inputs at or above 6:00 AM (`t >= 360`) now correctly trigger the 50% surcharge tier instead of falling through to the maximum 100% penalty.
- **`t = 359` (05:59 AM):** This remains the critical cutoff where arrivals before 6:00 AM incur the full 100% night rate surcharge.

### Unchecked / Unchanged Behavior
- Check-in times at or after 12:00 PM (`t >= 720`) continue to return the 30% surcharge or 0% surcharge as previously defined.
- The calculation logic within `early_checkin_fee` (`nightly_rate * early_checkin_rate(...) // 100`) remains structurally unchanged, scaling correctly with the updated rate percentages.