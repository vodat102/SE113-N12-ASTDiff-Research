### Intent
The change fixes an algorithmic bug in `age_at` where age was calculated solely by subtracting the birth year from the check-in year, without accounting for whether the birthday had occurred yet in the check-in year. This ensures guests are no longer incorrectly classified as older than they actually are right before their birthday.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `dob="2018-06-15"`, `check_in="2024-06-10"` (birthday has not occurred yet this year; turns 6) | Returns `6`, classifying as `"CHILD"` | Returns `5`, correctly classifying as `"INFANT"` |
| `dob="2018-06-15"`, `check_in="2024-06-15"` (birthday is today; turns 6) | Returns `6`, classifying as `"CHILD"` | Returns `6`, classifying as `"CHILD"` |
| `dob="2012-10-01"`, `check_in="2024-09-20"` (birthday has not occurred yet this year; turns 12) | Returns `12`, classifying as `"ADULT"` | Returns `11`, correctly classifying as `"CHILD"` |

### Boundary & Edge Cases
- **The Day Before the Birthday:** For a check-in date exactly one day before the birth month/day in the target year, the old implementation prematurely incremented the age, whereas the new implementation correctly subtracts 1 from the year difference (e.g., turning 6 or 12 a day late).
- **Leap Day Birthdays (`02-29`):** While Python's `date.fromisoformat` handles valid calendar dates, check-in dates in non-leap years occurring on `02-28` compared to a `02-29` birthdate evaluate `(2, 28) < (2, 29)`, correctly deferring the age increment until `03-01` or `02-28` depending on standard legal age conventions handled by the tuple comparison.

### Unchanged Behavior
- Check-in dates occurring strictly on or after the birth month and day in the target year produce the exact same age calculation (`c.year - b.year`) as the old implementation.
- The categorization thresholds in `classify` (`< 6` for `"INFANT"`, `< 12` for `"CHILD"`, and otherwise `"ADULT"`) remain structurally unchanged.