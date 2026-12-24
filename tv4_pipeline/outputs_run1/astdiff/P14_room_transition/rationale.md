### Intent
The state transition rules were updated to prevent a room in the `RESERVED` state from directly transitioning into `OUT_OF_SERVICE` (maintenance), satisfying the business rule requirement that a reserved room must be unassigned/made available first.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `transition("RESERVED", "OUT_OF_SERVICE")` | Returns `"OUT_OF_SERVICE"` (allowed) | Raises `IllegalStateTransition` (blocked) |

### Boundary & Edge Cases
- `("RESERVED", "OUT_OF_SERVICE")`: This transition is now explicitly restricted, shifting the boundary so that `RESERVED` can no longer bypass intermediate states like `AVAILABLE`.

### Unchanged Behavior
- Valid transitions from `RESERVED` to `AVAILABLE` and `OCCUPIED` remain unaffected and continue to succeed.
- Transitions originating from all other states (`AVAILABLE`, `OCCUPIED`, `CLEANING`, `OUT_OF_SERVICE`) retain their exact previous routing rules.