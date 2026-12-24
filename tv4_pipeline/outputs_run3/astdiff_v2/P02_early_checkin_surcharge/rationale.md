### Intent
The change refines the early check-in surcharge tiers by adding a new intermediate time bracket (between 6:00 AM and 12:00 PM), ensuring that check-ins earlier in the morning incur a progressively higher percentage fee rather than jumping straight to the maximum rate.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Check-in at 05:59 (`t = 359`) | Returned `100`% (falls into the catch-all `else` branch) | Returns `100`% (hits the new `else` branch for `t < 6 * 60`) |
| Check-in at 06:00 (`t = 360`) | Returned `50`% (previously fell under `t >= 6 * 60`) | Returns `50`% (explicitly hits the new `elif t >= 6 * 60` branch) |
| Check-in at 11:59 (`t = 719`) | Returned `50`% | Returns `50`% (falls within the new `6 * 60 <= t < 12 * 60` window) |

### Boundary & Edge Cases
- **06:00 AM (`t = 360`)**: The new `elif t >= 6 * 60:` guard introduces an explicit boundary where check-ins at or after 06:00 AM return a `50`% surcharge, whereas times strictly before 06:00 AM fall through to the `else` branch returning `100`%.

### Unchanged Behavior
- Check-ins at or after 14:00 (`t >= 840`) continue to return `0`%.
- Check-ins between 12:00 PM and 13:59 (`720 <= t < 840`) continue to return `30`%.
- The fee calculation logic in `early_checkin_fee` (`nightly_rate * early_checkin_rate(...) // 100`) remains structurally identical, only receiving the refined rate percentage from the updated `early_checkin_rate` function.