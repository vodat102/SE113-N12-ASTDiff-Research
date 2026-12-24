### Intent
The maximum allowed duration for a `NIGHTLY` stay has been extended from 28 to 30 nights to satisfy updated business requirements (BR-03).

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Stay of 29 nights (e.g., `check_in="2023-10-01"`, `check_out="2023-10-30"`) | Returns `False` (rejected as exceeding 28 nights) | Returns `True` (accepted as valid) |
| Stay of 30 nights (e.g., `check_in="2023-10-01"`, `check_out="2023-10-31"`) | Returns `False` (rejected as exceeding 28 nights) | Returns `True` (accepted as valid) |
| Stay of 31 nights (e.g., `check_in="2023-10-01"`, `check_out="2023-11-01"`) | Returns `False` | Returns `False` |

### Boundary & Edge Cases
- **Upper Boundary Shift**: The upper limit boundary shifted from `nights == 28` to `nights == 30`. 
  - For `nights == 29` and `nights == 30`, the validation outcome transitioned from `False` to `True`.
- **Invalid inputs**: Stays of `<= 0` nights or `>= 31` nights continue to evaluate to `False`.

### Unchanged Behavior
- Minimum stay validation (`nights < 1`) remains entirely unchanged; stays under 1 night (0 or negative) still evaluate to `False`.
- Stays between 1 and 28 nights inclusive continue to return `True`.