### Intent
The pricing logic for hourly charges was updated to reduce the rate of increase for hours beyond the initial 3-hour threshold (changing from a 15% increment per extra hour capped at 100% to a 10% increment per extra hour), and the upper cap of 100% was removed.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `hours = 4` | `min(100, 30 + 15 * 1)` = 45% | `30 + 10 * 1` = 40% |
| `hours = 7` | `min(100, 30 + 15 * 4)` = 90% | `30 + 10 * 4` = 70% |
| `hours = 8` | `min(100, 30 + 15 * 5)` = 100% (hit cap) | `30 + 10 * 5` = 80% (no cap) |
| `hours = 10` | `min(100, 30 + 15 * 7)` = 100% (hit cap) | `30 + 10 * 7` = 100% |
| `hours = 11` | `min(100, 30 + 15 * 8)` = 100% (hit cap) | `30 + 10 * 8` = 110% (exceeds 100%) |

### Boundary & Edge Cases
- **Cap Removal (`hours >= 8`)**: In the old implementation, any duration of 8 hours or greater hit the `min(100, ...)` ceiling and capped the ratio at `100`. The new implementation removes this guard, meaning hours $\ge 8$ will now scale unboundedly past 100% (e.g., 11 hours yields 110%).
- **Gradient Shift (`hours > 3`)**: For any input strictly greater than 3, the multiplier per extra hour changed from `15` to `10`, decreasing the steepness of the percentage growth.

### Unchanged Behavior
- Inputs where `hours <= 3` remain completely unaffected and return `30`.
- The rounding logic (`round_vnd`) and the base formula structure using `Decimal` and `nightly_rate` scaling remain identical.