### Intent
The comparison operator for the initial grace period threshold was relaxed from strict less-than (`<`) to less-than-or-equal (`<=`). This ensures that checkouts occurring exactly at the threshold time (12:00 PM) correctly qualify for the lowest tier rate (0%) instead of advancing to the next fee tier.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `hour=12, minute=0` ($t = 720$) | Returns fee from the next tier (30% of nightly rate, as $720 < 720$ was false, falling through to `t <= 15 * 60`) | Returns `0` (free), because $720 \le 720$ satisfies the first condition (`t <= 12 * 60`) |
| `hour=11, minute=59` ($t = 719$) | Returns `0` | Returns `0` |
| `hour=12, minute=1` ($t = 721$) | Returns 30% of nightly rate | Returns 30% of nightly rate |

### Boundary & Edge Cases
- **Critical Threshold Value:** $t = 720$ minutes (12:00 PM / noon). 
  - In the **OLD** implementation, checking out at 12:00 PM failed the `t < 720` check and fell into the `t <= 900` (3:00 PM) bracket, charging a 30% fee.
  - In the **NEW** implementation, checking out at 12:00 PM satisfies `t <= 720`, resulting in a `0` fee.

### Unchanged Behavior
- Checkouts strictly before 12:00 PM ($t < 720$) continue to return `0` fee.
- Checkouts after 12:00 PM ($t > 720$) evaluate against subsequent thresholds (`15 * 60`, `18 * 60`) identically to the old implementation.
- Fee calculations for all other tiers (30%, 50%, 100%) and their respective upper bounds remain completely unchanged.