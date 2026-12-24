### Intent
The comparison operator for the first tier was updated from strict-less-than (`<`) to less-than-or-equal-to (`<=`) at the 12:00 threshold. This ensures that checkouts occurring precisely at 12:00 are correctly classified as incurring no late checkout fee rather than falling into the subsequent fee bracket.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `hour=12, minute=0` (`t=720`) | Returned `30 * nightly_rate // 100` (hit the `else` / next bracket) | Returns `0` (free late checkout) |
| `hour=11, minute=59` (`t=719`) | Returns `0` | Returns `0` |
| `hour=12, minute=1` (`t=721`) | Returns `30 * nightly_rate // 100` | Returns `30 * nightly_rate // 100` |

### Boundary & Edge Cases
- **Threshold shift at $t = 720$ (12:00 PM):** Exactly at 12:00, the condition `t <= 12 * 60` now evaluates to `True` (NEW), whereas `t < 12 * 60` evaluated to `False` (OLD). This shifts the boundary so that 12:00 inclusive receives a 0% rate.

### Unchanged Behavior
- Checkouts strictly before 12:00 ($t < 720$) continue to return `0`.
- Checkouts strictly after 12:00 ($t > 720$) continue to be evaluated against the higher tiers (30, 50, or 100).
- All subsequent thresholds (15:00 and 18:00) and the calculation logic in `late_checkout_fee` remain entirely unchanged.