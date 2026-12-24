### Intent
The logic in `age_at` was updated to accurately calculate a person's age by accounting for whether their birthday has occurred yet in the check-in year, rather than relying solely on subtracting the birth year from the check-in year. This satisfies the business requirement for precise age-based guest classification.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `dob="2018-06-15"`, `check_in="2024-06-01"` | Returns `6` (ADULT, based solely on `2024 - 2018`), incorrectly classifying a 5-year-old before their birthday. | Returns `5` (INFANT), correctly recognizing they have not yet had their birthday in the check-in year. |
| `dob="2018-06-15"`, `check_in="2024-06-15"` | Returns `6` (ADULT). | Returns `6` (ADULT), correctly recognizing the birthday has arrived. |

### Boundary & Edge Cases
- **Birthday not yet reached in check-in year:** When `(check_in.month, check_in.day) < (dob.month, dob.day)`, the calculated age is correctly decremented by 1 compared to the old subtraction-only method.
- **Leap years and exact anniversaries:** Handled robustly through tuple comparison of months and days combined with ISO date parsing.

### Unchanged Behavior
- Inputs where the check-in month and day fall strictly on or after the birth month and day (e.g., check-in on or after June 15 for a June 15 birthday) yield the exact same age calculation as before (`c.year - b.year`).
- The classification thresholds in `classify` (< 6 for "INFANT", < 12 for "CHILD", otherwise "ADULT") remain syntactically and logically unchanged.