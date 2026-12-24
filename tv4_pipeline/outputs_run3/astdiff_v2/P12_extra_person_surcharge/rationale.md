### Intent
The logic was changed to explicitly categorize children aged 6 to 11 into a paid tier (costing 100,000/night) while ensuring children under 6 remain free, replacing a previous catch-all `else` branch that treated all non-adults (under 12) uniformly as paid children.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `adults=2, child_ages=[5], nights=1` | `children` incremented to `1`, returned `100,000` | `children` remains `0` (falls through `elif age >= 6`), returned `0` |
| `adults=2, child_ages=[6], nights=1` | `children` incremented to `1`, returned `100,000` | `children` incremented to `1`, returned `100,000` |
| `adults=2, child_ages=[11], nights=1` | `children` incremented to `1`, returned `100,000` | `children` incremented to `1`, returned `100,000` |

### Boundary & Edge Cases
- **Age 6 (`age == 6`)**: This is the newly introduced lower boundary for the paid child tier. In the old version, any age below 12 fell into the `else` block (paid child). In the new version, `age == 6` explicitly hits the `elif age >= 6` guard and increments `children`.
- **Age 5 (`age == 5`)**: The critical boundary shift occurs here. Under 6 (`age < 6`), children now bypass the `elif age >= 6` branch entirely, resulting in `0` surcharge instead of being counted as paid children.

### Unchanged Behavior
- Child ages strictly greater than or equal to 12 (`age >= 12`) continue to be counted as adults (`total_adults += 1`).
- Child ages between 6 and 11 inclusive (`6 <= age <= 11`) continue to be counted as paid children (`children += 1`) with the same surcharge rate and multiplier logic.
- The final calculation formula `(extra_adults * 200000 + children * 100000) * nights` remains structurally and mathematically identical.