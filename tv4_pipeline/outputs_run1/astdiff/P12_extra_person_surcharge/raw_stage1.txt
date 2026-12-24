### Intent
The code was modified to correctly distinguish between older children (aged 6 to 11) who incur a surcharge and toddlers (under 6) who are free. This prevents children under 6 from incorrectly triggering the 100,000 per night child surcharge.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `adults=2, child_ages=[3], nights=1` | Returned `100,000` (treated under-6 as a chargeable child) | Returns `0` (under-6 children are free) |
| `adults=2, child_ages=[8], nights=1` | Handled via an implicit fallback or error (depending on exact prior code) | Returns `100,000` (6-11 age bracket incurs child surcharge) |

### Boundary & Edge Cases
- **Age 6 (`age = 6`)**: The boundary shifted from falling into a catch-all block to now being explicitly captured by the `elif age >= 6:` branch, correctly applying the `100,000` surcharge.
- **Age 5 (`age = 5`)**: Falls through both `if` and `elif` checks, correctly bypassing the `children` increment (making them free).

### Unchanged Behavior
- Adults and teenagers aged 12 and above continue to be correctly counted toward `total_adults` (`age >= 12`).
- The base threshold of 2 included adults (`extra_adults = max(0, total_adults - 2)`) and the final multiplication by `nights` remain unchanged.