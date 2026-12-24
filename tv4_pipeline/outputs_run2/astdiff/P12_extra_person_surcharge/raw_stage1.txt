### Intent
The code was updated to explicitly categorize children aged 6 to 11 into a paid surcharge tier rather than treating all children under 12 as entirely free. This satisfies a pricing rule where older children incur a reduced nightly fee compared to adults.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `adults=2, child_ages=[5], nights=1` | Returns `0` (children under 6 are free) | Returns `0` (remains free) |
| `adults=2, child_ages=[8], nights=1` | Returns `0` (previously treated as free `< 12`) | Returns `100000` (charged at the 6-11 child rate) |
| `adults=2, child_ages=[12], nights=1` | Returns `200000` (counted as an extra adult) | Returns `200000` (counted as an extra adult) |

### Boundary & Edge Cases
- **Age 5 to 6 boundary**: An age of `5` hits the `else` block and remains free (`0` cost), whereas an age of `6` now matches the new `elif age >= 6` condition, adding `100,000` per night to the surcharge.
- **Age 11 to 12 boundary**: An age of `11` triggers the `elif age >= 6` branch (`100,000`), while an age of `12` triggers the `if age >= 12` branch, being reclassified as an adult (`200,000`).

### Unchanged Behavior
- The baseline adult threshold (more than 2 adults incur a `200,000` per night surcharge) remains unchanged.
- The multiplication by the number of `nights` for the total aggregated surcharge behaves identically.
- Children strictly under 6 years old (`age < 6`) continue to be excluded from the surcharge entirely.