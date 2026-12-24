### Intent
The maximum allowed stay length for a nightly booking was expanded from 28 to 30 nights to comply with updated business rules (BR-03).

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Check-in `2023-10-01`, Check-out `2023-10-29` (28 nights) | `True` | `True` |
| Check-in `2023-10-01`, Check-out `2023-10-30` (29 nights) | `False` | `True` |
| Check-in `2023-10-01`, Check-out `2023-10-31` (30 nights) | `False` | `True` |
| Check-in `2023-10-01`, Check-out `2023-11-01` (31 nights) | `False` | `False` |

### Boundary & Edge Cases
- **Upper Bound Shift:** Stays of exactly 29 and 30 nights are now accepted (`True`), whereas they were previously rejected (`False`). 
- **New Upper Boundary:** The strict rejection boundary has moved from >28 nights to >30 nights.

### Unchanged Behavior
- Stays shorter than 1 night (e.g., 0 or negative night spans) continue to return `False`.
- Stays within the standard 1 to 28-night range continue to return `True`.
- Stays exceeding 30 nights (e.g., 31+ nights) continue to return `False`.