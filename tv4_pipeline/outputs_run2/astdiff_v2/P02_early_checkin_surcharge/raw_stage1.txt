### Intent
The change refines the early check-in surcharge policy (BR-10) by introducing a more granular tiered fee structure for check-ins occurring between 06:00 and 12:00, splitting what was previously a single catch-all tier into two distinct rates (50% and 100%).

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Check-in at 06:00 (`t = 360`) | Returned `100`% surcharge (via final `else`) | Returns `50`% surcharge (hits new `elif t >= 6 * 60` branch) |
| Check-in at 05:59 (`t = 359`) | Returned `100`% surcharge | Returns `100`% surcharge (falls through to `else`) |
| Check-in at 09:00 (`t = 540`) | Returned `100`% surcharge (via final `else`) | Returns `50`% surcharge (hits new `elif t >= 6 * 60` branch) |

### Boundary & Edge Cases
- **New Threshold (`t == 360` / 06:00):** This is the newly introduced boundary. Check-ins at exactly 06:00 now yield a 50% surcharge instead of falling through to the 100% surcharge tier.
- **Strictly Earlier Than 06:00 (`t < 360`):** Any check-in time before 06:00 (e.g., 05:59 or earlier) continues to hit the fallback `else` branch, maintaining the maximum 100% surcharge.

### Unchanged Behavior
- Check-ins at or after 14:00 (`t >= 840`) continue to return `0`% surcharge.
- Check-ins between 12:00 and 13:59 (`720 <= t < 840`) continue to return a `30`% surcharge.
- Check-ins between 06:00 and 11:59 (`360 <= t < 720`) now correctly map to the `50`% surcharge tier introduced by the new branch.