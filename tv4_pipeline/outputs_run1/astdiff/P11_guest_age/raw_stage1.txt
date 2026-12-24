### Intent
The logic was changed to account for whether the individual has had their birthday yet in the check-in year, ensuring precise age calculation rather than relying solely on the difference in years. This satisfies the requirement for accurate chronological age determination rather than a rough year-subtraction approximation.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `dob="2018-06-15"`, `check_in="2024-05-10"` (birthday not yet reached in check-in year) | Returns `6` (YEAR difference: `2024 - 2018`), classified as `"CHILD"` | Returns `5` (adjusted down because May 10 < June 15), classified as `"INFANT"` |
| `dob="2018-06-15"`, `check_in="2024-06-15"` (exact birthday on check-in) | Returns `6`, classified as `"CHILD"` | Returns `6`, classified as `"CHILD"` |

### Boundary & Edge Cases
- **Birthday threshold on check-in year**: If the `check_in` month/day occurs strictly before the `dob` month/day, the new implementation correctly decrements the age by 1, whereas the old implementation ignored the month/day and over-reported the age by 1.

### Unchanged Behavior
- Inputs where the check-in month and day fall on or after the birth month and day result in the same year-subtraction outcome (`c.year - b.year`).
- The classification thresholds for `"INFANT"` (< 6), `"CHILD"` (< 12), and `"ADULT"` (>= 12) function identically once the correct age integer is computed.