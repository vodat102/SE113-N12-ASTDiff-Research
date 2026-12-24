### Intent
The change fixes a date-boundary bug in `age_at` by factoring in the exact month and day of birth relative to the check-in date, ensuring that guests who have not yet had their birthday in the check-in year are correctly assigned one year younger.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `dob="2018-06-15"`, `check_in="2024-06-10"` (Birthday has not occurred yet in the check-in year) | Returns `6` (`ADULT` via `classify`), calculating only `2024 - 2018` | Returns `5` (`CHILD`), correctly subtracting 1 because June 10 is before June 15 |
| `dob="2018-06-15"`, `check_in="2024-06-15"` (Exact birthday on check-in date) | Returns `6` (`ADULT`) | Returns `6` (`ADULT`), month/day tuple comparison `(6, 15) < (6, 15)` is False |
| `dob="2018-06-15"`, `check_in="2024-06-20"` (Birthday has already occurred in the check-in year) | Returns `6` (`ADULT`) | Returns `6` (`ADULT`), month/day tuple comparison `(6, 20) < (6, 15)` is False |

### Boundary & Edge Cases
- **The Birthday Boundary (Month/Day Comparison)**: The exact threshold is evaluated when `(c.month, c.day) < (b.month, b.day)`. If the check-in month/day strictly precedes the birth month/day, `age` is decremented by 1. If it matches or is later, `age` remains the raw year difference.

### Unchanged Behavior
- Inputs where the check-in date falls on or after the birth month and day produce the exact same age calculation as the old version (`c.year - b.year`).
- The classification thresholds in `classify` (`< 6` for `INFANT`, `< 12` for `CHILD`, otherwise `ADULT`) remain structurally unchanged.