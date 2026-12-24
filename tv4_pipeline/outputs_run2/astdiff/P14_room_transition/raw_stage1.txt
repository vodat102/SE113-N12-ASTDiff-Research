### Intent
The state transition rules were updated to disallow direct transitions of rooms from `RESERVED` to `OUT_OF_SERVICE`, enforcing the business rule that a reserved room must first be unassigned (returned to `AVAILABLE`) before entering maintenance.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `transition("RESERVED", "OUT_OF_SERVICE")` | Returns `"OUT_OF_SERVICE"` (allowed) | Raises `IllegalStateTransition` |
| `transition("RESERVED", "AVAILABLE")` | Returns `"AVAILABLE"` (allowed) | Returns `"AVAILABLE"` (allowed) |

### Boundary & Edge Cases
- Transition from `RESERVED` to `OUT_OF_SERVICE`: Previously permitted, now strictly blocked by the state machine validation.

### Unchanged Behavior
- All other state transitions (e.g., `AVAILABLE` to `RESERVED`, `OCCUPIED` to `CLEANING`) behave identically to the previous version.
- Exception raising behavior for invalid transitions (`IllegalStateTransition`) remains structurally unchanged.