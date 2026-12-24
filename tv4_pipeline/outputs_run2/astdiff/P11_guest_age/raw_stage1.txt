### Intent
The code was modified to calculate a person's precise age by accounting for whether their birthday has occurred yet in the check-in year, rather than relying solely on the difference in calendar years. This ensures accurate age-based guest classification for individuals who have not yet reached their birthday in the current year.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `dob="2015-10-10"`, `check_in="2021-05-01"` (Birthday not yet reached in check-in year) | Returns `6` (classified as `"CHILD"`) | Returns `5` (classified as `"INFANT"`) |
| `dob="2015-05-01"`, `check_in="2021-05-01"` (Birthday exactly on check-in date) | Returns `6` (classified as `"CHILD"`) | Returns `6` (classified as `"CHILD"`) |

### Boundary & Edge Cases
- **Pre-birthday check-ins within the same calendar year offset:** When `check_in` occurs earlier in the year than `dob` (e.g., month/day of `check_in` < month/day of `dob`), the calculated age is now correctly decremented by 1 compared to the raw year subtraction.

### Unchanged Behavior
- Inputs where the check-in date falls on or after the birthday in the check-in year continue to yield the exact same age and category as the old implementation (`c.year - b.year`).
- ISO format string parsing and classification thresholds (< 6 for "INFANT", < 12 for "CHILD", otherwise "ADULT") remain unchanged.