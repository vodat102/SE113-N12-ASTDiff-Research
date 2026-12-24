### Intent
The logic was changed to enforce Business Rule BR-65, which states that a room in the `RESERVED` state must first be unassigned (`AVAILABLE`) before it can be placed into maintenance (`OUT_OF_SERVICE`). Consequently, direct transitions from `RESERVED` to `OUT_OF_SERVICE` are prohibited.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `transition("RESERVED", "OUT_OF_SERVICE")` | Returns `"OUT_OF_SERVICE"` (transition allowed) | Raises `IllegalStateTransition` ("RESERVED -> OUT_OF_SERVICE") |
| `transition("RESERVED", "AVAILABLE")` | Returns `"AVAILABLE"` (transition allowed) | Returns `"AVAILABLE"` (transition allowed) |
| `transition("RESERVED", "OCCUPIED")` | Returns `"OCCUPIED"` (transition allowed) | Returns `"OCCUPIED"` (transition allowed) |

### Boundary & Edge Cases
- **Transition `RESERVED` $\rightarrow$ `OUT_OF_SERVICE`**: The target state `OUT_OF_SERVICE` has been removed from the allowed destination set for the `RESERVED` source state. This serves as the explicit boundary enforcing BR-65.

### Unchanged Behavior
- All other state transitions (e.g., `AVAILABLE` $\rightarrow$ `RESERVED`, `OCCUPIED` $\rightarrow$ `CLEANING`, etc.) remain fully functional and unchanged.
- The exception-raising mechanism (`IllegalStateTransition`) behaves identically when an unauthorized transition is attempted.