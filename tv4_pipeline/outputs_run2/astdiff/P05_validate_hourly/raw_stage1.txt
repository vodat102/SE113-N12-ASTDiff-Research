### Intent
The logic was updated to prevent scheduling that extends past the 24-hour limit of a single day. This satisfies the requirement that hourly operations cannot exceed midnight.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `start_hour=20, hours=5` | Returns `True` (only checked individual parameter bounds) | Returns `False` (blocks schedules exceeding hour 24) |
| `start_hour=20, hours=4` | Returns `True` | Returns `True` (ends exactly at hour 24) |

### Boundary & Edge Cases
- `start_hour=22, hours=3`: Evaluates `22 + 3 > 24` (`25 > 24`), correctly returning `False` due to the new boundary guard.
- `start_hour=14, hours=10`: Evaluates `14 + 10 > 24` (`24 > 24` is False), allowing the operation to reach the 24-hour limit.

### Unchanged Behavior
- Validations ensuring `start_hour` remains between 6 and 22 remain completely unaffected.
- Validations ensuring `hours` remains between 1 and 10 remain completely unaffected.