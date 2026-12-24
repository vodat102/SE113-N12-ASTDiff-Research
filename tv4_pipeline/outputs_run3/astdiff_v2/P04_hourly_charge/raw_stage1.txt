### Intent
The pricing formula for hours beyond the initial 3-hour window was adjusted to lower the rate increase from 15% to 10% per extra hour and removed the 100% maximum cap.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `hours = 4` | Returns 45% of nightly rate (`30 + 15 * 1`) | Returns 40% of nightly rate (`30 + 10 * 1`) |
| `hours = 8` | Capped at 100% of nightly rate (`min(100, 30 + 15 * 5)` = 100) | Returns 80% of nightly rate (`30 + 10 * 5` = 80) |
| `hours = 10` | Capped at 100% of nightly rate (`min(100, 30 + 15 * 7)` = 100) | Returns 100% of nightly rate (`30 + 10 * 7` = 100) |
| `hours = 11` | Capped at 100% of nightly rate (`min(100, 30 + 15 * 8)` = 100) | Returns 110% of nightly rate (`30 + 10 * 8` = 110) |

### Boundary & Edge Cases
- **Removal of Upper Bound (`min(100, ...)`):** The threshold where the ratio hits 100% moved from `hours = 10` (where old capped it at 100) to `hours = 10` (which mathematically yields 100 under the new formula). However, for any `hours > 10`, the old version permanently clamped the ratio at `100`, whereas the new version continues to scale infinitely upwards (e.g., `hours = 11` yields `110`).

### Unchanged Behavior
- Inputs where `hours <= 3` remain completely unchanged and return `30`.
- The rounding logic (`round_vnd` using `ROUND_HALF_UP`) and monetary conversion for all computed ratios remain identical.