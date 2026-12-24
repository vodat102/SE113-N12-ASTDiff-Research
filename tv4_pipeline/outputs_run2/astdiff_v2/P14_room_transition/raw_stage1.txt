### Intent
The change enforces business rule BR-65, which dictates that a room in the `RESERVED` state must first be unassigned (`AVAILABLE`) before it can be placed into maintenance (`OUT_OF_SERVICE`). Consequently, direct transitions from `RESERVED` to `OUT_OF_SERVICE` are disallowed.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `transition("RESERVED", "OUT_OF_SERVICE")` | Returns `"OUT_OF_SERVICE"` (allowed) | Raises `IllegalStateTransition` (forbidden) |
| `transition("RESERVED", "AVAILABLE")` | Returns `"AVAILABLE"` (allowed) | Returns `"AVAILABLE"` (allowed) |

### Boundary & Edge Cases
- **Transition from `RESERVED` to `OUT_OF_SERVICE`**: This is the exact boundary that shifted. In the old version, `can_transition("RESERVED", "OUT_OF_SERVICE")` evaluated to `True`; in the new version, it evaluates to `False`, triggering the `IllegalStateTransition` exception.

### Unchanged Behavior
- All transitions other than `RESERVED -> OUT_OF_SERVICE` behave identically. For instance, `RESERVED -> AVAILABLE` and `RESERVED -> OCCUPIED` remain valid, and transitions for all other states (`AVAILABLE`, `OCCUPIED`, `CLEANING`, `OUT_OF_SERVICE`) are unaffected.