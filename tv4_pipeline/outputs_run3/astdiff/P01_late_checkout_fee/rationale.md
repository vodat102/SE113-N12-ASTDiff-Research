### Intent
The logic was updated to include the exact 12:00 PM (noon) threshold within the initial zero-fee tier instead of strictly requiring times to be prior to noon. This ensures that a checkout exactly at 12:00 PM incurs no late checkout fee, aligning the boundary condition with inclusive business rules.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Checkout at `12:00` (`hour=12, minute=0`) | Returns `nightly_rate * 30 // 100` (falls into the `> 12:00` bracket) | Returns `0` (`12 * 60` satisfies `t <= 12 * 60`) |
| Checkout at `11:59` (`hour=11, minute=59`) | Returns `0` | Returns `0` |

### Boundary & Edge Cases
- **`12:00` (`t = 720`)**: The boundary shifted from strict inequality (`t < 720`, where 12:00 was treated as late) to inclusive inequality (`t <= 720`, where 12:00 is free).

### Unchanged Behavior
- Checkouts strictly after 12:00 (e.g., `12:01` and beyond) continue to map correctly to their respective fee tiers (30%, 50%, or 100%).
- Calculations for all times falling into the 15:00 and 18:00 thresholds remain entirely unaffected.