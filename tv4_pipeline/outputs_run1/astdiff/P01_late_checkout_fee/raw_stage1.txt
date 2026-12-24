### Intent
The change updates the boundary condition for the base threshold from strict inequality to inclusive, ensuring that checkouts occurring at exactly 12:00 PM incur no late fee rather than incorrectly triggering the first fee tier. This satisfies standard hotel checkout policy where grace periods typically include the exact strike hour.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Checkout at exactly 12:00 (`hour=12`, `minute=0`) | Returned fee for the lowest tier (`nightly_rate * 30 // 100`) due to `t < 720` evaluating to False | Returns `0` (no fee) because `t <= 720` evaluates to True |
| Checkout before 12:00 (`hour=11`, `minute=59`) | Returns `0` | Returns `0` |
| Checkout after 12:00 (`hour=12`, `minute=1`) | Returns fee for the 12:00–15:00 tier (`nightly_rate * 30 // 100`) | Returns fee for the 12:00–15:00 tier (`nightly_rate * 30 // 100`) |

### Boundary & Edge Cases
- `hour=12, minute=0` (`t = 720`): Shifts from triggering the 30% fee tier in the old version to incurring 0% (no fee) in the new version.

### Unchanged Behavior
- Checkouts strictly before 12:00 PM continue to incur no fee (`0`).
- Checkouts occurring after 12:00 PM (e.g., 12:01 PM and beyond) follow the exact same tiered fee structure (30%, 50%, 100%) as before.