### Intent
The pricing logic for hourly charges was adjusted to decrease the rate of increase for hours beyond the initial 3-hour threshold. Specifically, the multiplier dropped from +15% per extra hour (with a cap at 100%) to a linear +10% per extra hour without an explicit upper cap in the formula.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `hours = 4` | `min(100, 30 + 15 * 1)` = **45%** | `30 + 10 * 1` = **40%** |
| `hours = 7` | `min(100, 30 + 15 * 4)` = `min(100, 90)` = **90%** | `30 + 10 * 4` = **70%** |
| `hours = 8` (hitting the old cap) | `min(100, 30 + 15 * 5)` = `min(100, 105)` = **100%** | `30 + 10 * 5` = **80%** |
| `hours = 10` | `min(100, 30 + 15 * 7)` = **100%** (capped) | `30 + 10 * 7` = **100%** |
| `hours = 11` | `min(100, 30 + 15 * 8)` = **100%** (capped) | `30 + 10 * 8` = **110%** (uncapped) |

### Boundary & Edge Cases
- **Threshold at `hours = 8`**: In the old version, any `hours >= 8` hit the hard cap of `100%`. In the new version, the ratio scales linearly past 100% (e.g., `hours = 11` yields `110%`).
- **Slope Shift at `hours > 3`**: For any input where `hours > 3`, the incremental rate drops from `15` percentage points per extra hour down to `10` percentage points per extra hour.

### Unchanged Behavior
- Inputs where `hours <= 3` remain completely unaffected; they still return the base `30%` ratio.
- The rounding logic (`round_vnd` using `ROUND_HALF_UP`) and reliance on `Decimal` precision operate identically across both versions.