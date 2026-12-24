### Intent
The state transition rules were updated to disallow direct transitions of a room from the `RESERVED` state to `OUT_OF_SERVICE` (maintenance), enforcing the business rule that a reserved room must first be unassigned (`AVAILABLE`) before undergoing maintenance.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `transition("RESERVED", "OUT_OF_SERVICE")` | Returns `"OUT_OF_SERVICE"` (allowed) | Raises `IllegalStateTransition` (disallowed) |
| `transition("RESERVED", "AVAILABLE")` | Returns `"AVAILABLE"` (allowed) | Returns `"AVAILABLE"` (allowed) |

### Boundary & Edge Cases
- `can_transition("RESERVED", "OUT_OF_SERVICE")` shifts its return value from `True` in the old version to `False` in the new version.

### Unchanged Behavior
- All valid transitions from `RESERVED` to `AVAILABLE` or `OCCUPIED` remain permitted.
- Transitions originating from states other than `RESERVED` (e.g., `AVAILABLE`, `OCCUPIED`, `CLEANING`, `OUT_OF_SERVICE`) remain entirely unaffected by this specific rule modification.