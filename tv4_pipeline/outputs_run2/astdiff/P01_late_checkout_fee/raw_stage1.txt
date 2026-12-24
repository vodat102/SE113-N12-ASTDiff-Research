### Intent
The change modifies the boundary condition for the base tier of late checkout fees to ensure that a checkout at exactly 12:00 PM incurs no fee rather than falling into a higher pricing bracket. This satisfies inclusive boundary requirements for standard check-out times.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Checkout at exactly 12:00 (`hour=12, minute=0`) | Returned `30` percent of the nightly rate (triggered the first tier since `t < 720` was false) | Returns `0` (now included in the free `<= 12 * 60` tier) |
| Checkout at 11:59 (`hour=11, minute=59`) | Returns `0` | Returns `0` |
| Checkout at 12:01 (`hour=12, minute=1`) | Returns `30` percent of the nightly rate | Returns `30` percent of the nightly rate |

### Boundary & Edge Cases
- `t = 720` (12:00 PM): The transition point shifted. Previously, any time strictly less than 12:00 was free, meaning 12:00 precisely was billed at the 30-rate. Now, 12:00 is inclusive and results in a fee of `0`.

### Unchanged Behavior
- Checkouts occurring strictly before 12:00 PM still result in a `0` fee.
- Checkouts occurring after 12:00 PM up to 3:00 PM (`15 * 60`), 6:00 PM (`18 * 60`), and beyond remain mapped to 30, 50, and 100 percent rates respectively.
- The arithmetic in `late_checkout_fee` that scales the percentage against the `nightly_rate` functions identically.