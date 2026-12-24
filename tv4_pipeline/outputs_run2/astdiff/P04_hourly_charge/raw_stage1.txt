### Intent
The pricing logic for hourly charges was updated to reduce the rate of increase from 15% to 10% per extra hour after the third hour, and the maximum cap of 100% was removed. This satisfies a revised business pricing structure for extended hours.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `hours = 4`, `nightly_rate = 100000` | Returns 40,000 VND (30% + 15% * 1 = 45%, capped at 40%? Wait: 30 + 15*1 = 45, capped at 100 -> 45%) -> Wait, let's look strictly at the formula: `min(100, 30 + 15 * (4 - 3))` = `min(100, 45)` = 45%. Charge = `45000` | Returns 40,000 VND (`30 + 10 * 1 = 40%`). Charge = `40000` |
| `hours = 10`, `nightly_rate = 100000` | Returns 100,000 VND (`min(100, 30 + 15 * 7)` = `min(100, 135)` = 100%). Charge = `100000` | Returns 100,000 VND (`30 + 10 * 7 = 100%`). Charge = `100000` |
| `hours = 11`, `nightly_rate = 100000` | Returns 100,000 VND (capped at 100%). Charge = `100000` | Returns 110,000 VND (`30 + 10 * 8 = 110%`). Charge = `110000` |

### Boundary & Edge Cases
- For `hours > 10`, the old version clamped the ratio at a maximum of 100%, whereas the new version uncaps the growth and continues increasing by 10% per extra hour (e.g., 11 hours yields 110%).

### Unchanged Behavior
- For `hours <= 3`, the ratio remains unchanged at 30% (`hourly_ratio` returns `30`), resulting in the exact same charge calculation.