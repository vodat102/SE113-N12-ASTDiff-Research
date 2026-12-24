### Intent
The maximum allowable stay limit for nightly bookings was extended from 28 to 30 nights to satisfy updated business rule requirements (BR-03).

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| 29-night stay (`check_in` to `check_out` resulting in 29 days) | Returns `False` (rejected as exceeding the old 28-night limit) | Returns `True` (accepted within the new 30-night limit) |
| 30-night stay (`check_in` to `check_out` resulting in 30 days) | Returns `False` (rejected as exceeding the old 28-night limit) | Returns `True` (accepted as the new maximum limit) |
| 31-night stay (`check_in` to `check_out` resulting in 31 days) | Returns `False` | Returns `False` |

### Boundary & Edge Cases
- Stays of exactly 29 and 30 nights now fall within the valid range instead of triggering the upper-bound validation failure.

### Unchanged Behavior
- Stays under 1 night (e.g., 0 or negative days) continue to return `False`.
- Stays exceeding 30 nights continue to return `False`.
- Valid stays between 1 and 28 nights continue to return `True`.