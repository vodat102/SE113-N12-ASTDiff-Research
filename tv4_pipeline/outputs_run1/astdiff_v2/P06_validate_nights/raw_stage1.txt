### Intent
The maximum allowed length for a `NIGHTLY` stay is increased from 28 nights to 30 nights to comply with updated business rules (BR-03), expanding the valid range of stay durations.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Stay of exactly 29 nights (`nights == 29`) | Returns `False` (rejected as exceeding 28 nights) | Returns `True` (accepted as valid) |
| Stay of exactly 30 nights (`nights == 30`) | Returns `False` (rejected as exceeding 28 nights) | Returns `True` (accepted as valid) |
| Stay of exactly 31 nights (`nights == 31`) | Returns `False` (rejected) | Returns `False` (rejected) |

### Boundary & Edge Cases
- **Upper Bound Shift**: The threshold constant changed from `28` to `30`. The boundary condition is now at `nights == 30`. 
  - `nights = 30`: Returns `True` under the new implementation, whereas the old implementation returned `False`.
  - `nights = 31`: Triggers the upper bound guard (`nights > 30`) and returns `False` in both implementations.

### Unchanged Behavior
- Stays shorter than 1 night (`nights < 1`, e.g., 0 or negative nights) continue to return `False`.
- Stays between 1 and 28 nights inclusive continue to return `True`.