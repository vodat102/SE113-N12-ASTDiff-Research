### Intent
The change fixes an inaccurate age calculation in `age_at` by properly accounting for whether the birthday has occurred yet in the current calendar year. This ensures that guests who haven't had their birthday yet by the `check_in` date are correctly assigned a younger age, directly preventing misclassification in downstream functions like `guest_category`.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `dob="2018-06-15"`, `check_in="2024-06-10"` (Birthday hasn't occurred yet this year) | `age_at` returns `6`. `guest_category` classifies the guest as `"CHILD"`. | `age_at` returns `5`. `guest_category` classifies the guest as `"INFANT"`. |
| `dob="2018-06-15"`, `check_in="2024-06-15"` (Birthday is exactly today) | `age_at` returns `6`. `guest_category` classifies the guest as `"CHILD"`. | `age_at` returns `6`. `guest_category` classifies the guest as `"CHILD"`. |
| `dob="2018-06-15"`, `check_in="2024-06-20"` (Birthday has already passed this year) | `age_at` returns `6`. `guest_category` classifies the guest as `"CHILD"`. | `age_at` returns `6`. `guest_category` classifies the guest as `"CHILD"`. |

### Boundary & Edge Cases
- **Leap Day / Month-Day Tuple Comparison**: The boundary condition occurs when `(c.month, c.day) < (b.month, b.day)`. For example, if a guest was born on March 1st (`03-01`) and checks in on February 28th (`02-28`) of the target year, the old logic incorrectly credited them with a full year, while the new logic subtracts `1` because `(2, 28) < (3, 1)` evaluates to `True`.
- **Exact Anniversary**: When `(c.month, c.day) == (b.month, b.day)`, the condition is `False`, meaning the age increments fully on the exact date of birth each year without premature subtraction.

### Unchanged Behavior
- Guests whose `check_in` month and day fall strictly on or after their birth month and day continue to yield the exact same age and category as the old implementation (e.g., checking in after the birthday has already passed).
- The classification thresholds themselves in `classify` (`< 6` for `"INFANT"`, `< 12` for `"CHILD"`, and otherwise `"ADULT"`) remain structurally unchanged.