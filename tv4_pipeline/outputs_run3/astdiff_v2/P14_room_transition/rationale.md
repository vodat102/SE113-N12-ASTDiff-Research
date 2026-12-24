### Intent
The change enforces business rule BR-65, which dictates that a room in the `RESERVED` state must be unassigned (transitioning to `AVAILABLE`) before it can be placed into maintenance (`OUT_OF_SERVICE`). Consequently, direct transitions from `RESERVED` to `OUT_OF_SERVICE` are disallowed.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `transition("RESERVED", "OUT_OF_SERVICE")` | Returns `"OUT_OF_SERVICE"` (allowed) | Raises `IllegalStateTransition` (disallowed) |
| `transition("RESERVED", "AVAILABLE")` | Returns `"AVAILABLE"` (allowed) | Returns `"AVAILABLE"` (allowed) |
| `transition("RESERVED", "OCCUPIED")` | Returns `"OCCUPIED"` (allowed) | Returns `"OCCUPIED"` (allowed) |

### Boundary & Edge Cases
- **Transition from `RESERVED` to `OUT_OF_SERVICE`**: The critical boundary is `src="RESERVED"` and `dst="OUT_OF_SERVICE"`. Previously evaluated as `True` by `can_transition`, it now evaluates as `False`, shifting from a valid state change to an exception-raising boundary condition.

### Unchanged Behavior
- All other state transitions (e.g., `AVAILABLE` to `RESERVED`, `OCCUPIED` to `CLEANING`, etc.) remain identical, as the delta strictly targets the `RESERVED` key within the `ALLOWED` dictionary mapping.
- The exception type (`IllegalStateTransition`) and the validation logic flow in `can_transition` and `transition` remain structurally unchanged.