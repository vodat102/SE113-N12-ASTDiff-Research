### Intent
The maximum allowed duration for a `NIGHTLY` stay has been extended from 28 to 30 nights to satisfy updated business rules (BR-03), accommodating standard month-long bookings.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Stay of exactly 29 nights (e.g., `check_in="2023-02-01"`, `check_out="2023-03-02"`) | Returns `False` (rejected as exceeding 28 nights) | Returns `True` (accepted within the new 30-night limit) |
| Stay of exactly 30 nights (e.g., `check_in="2023-04-01"`, `check_out="2023-05-01"`) | Returns `False` (rejected as exceeding 28 nights) | Returns `True` (accepted at the upper boundary) |
| Stay of 31 nights (e.g., `check_in="2023-01-01"`, `check_out="2023-02-01"`) | Returns `False` | Returns `False` |

### Boundary & Edge Cases
- **Upper Boundary Shift**: The upper limit moved from `nights == 28` to `nights == 30`. Stays with `nights = 29` and `nights = 30` transitioned from invalid (`False`) to valid (`True`).
- **Strict Upper Bound**: Stays of `31` or more nights remain invalid, as the check `nights > 30` now governs the rejection boundary.

### Unchanged Behavior
- Stays shorter than 1 night (`nights < 1`, such as zero or negative durations) continue to return `False`.
- Stays within the previous valid range (1 through 28 nights) continue to return `True`.
- ISO format parsing and date subtraction behavior via `nights_between` remain completely unaffected.