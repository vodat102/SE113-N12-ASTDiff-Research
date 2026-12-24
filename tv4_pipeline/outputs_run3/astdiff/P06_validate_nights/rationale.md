### Intent
The maximum allowed duration for a nightly stay was expanded from 28 to 30 nights to satisfy updated business rules (BR-03) governing short-term accommodations.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Stay of exactly 29 nights (`check_in` to `check_out` = 29 days) | Returns `False` (exceeded the old limit of 28) | Returns `True` (now within the new 30-night limit) |
| Stay of exactly 30 nights (`check_in` to `check_out` = 30 days) | Returns `False` (exceeded the old limit of 28) | Returns `True` (allowed under the updated BR-03 rule) |
| Stay of exactly 31 nights (`check_in` to `check_out` = 31 days) | Returns `False` | Returns `False` (exceeds the new 30-night limit) |

### Boundary & Edge Cases
- **Upper Bound Shift:** The upper validity boundary shifted from `nights <= 28` to `nights <= 30`. Stays of 29 and 30 nights transitioned from invalid (`False`) to valid (`True`).

### Unchanged Behavior
- Stays of less than 1 night (`nights < 1`) continue to return `False`.
- Stays between 1 and 28 nights inclusive continue to return `True`.
- Stays exceeding 30 nights (`nights > 30`) continue to return `False`.
- Malformed date strings continue to raise a `ValueError` during `date.fromisoformat()` parsing.