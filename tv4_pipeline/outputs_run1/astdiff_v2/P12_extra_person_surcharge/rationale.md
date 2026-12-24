### Intent
The logic was changed to explicitly categorize children aged 6 to 11 into a paid tier (`children += 1`), ensuring that children under 6 remain free while older children correctly incur the 100,000/night surcharge.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `child_ages = [5]`, `adults=2`, `nights=1` | Age 5 fell into `else`, incrementing `children += 1` (treating under-6 as paid) | Age 5 falls through `elif age >= 6` without incrementing `children`, resulting in `0` surcharge (free) |
| `child_ages = [8]`, `adults=2`, `nights=1` | Age 8 fell into `else`, incrementing `children += 1` | Age 8 matches `elif age >= 6`, incrementing `children += 1` (correctly paid) |
| `child_ages = [12]`, `adults=2`, `nights=1` | Age 12 triggered `if age >= 12`, treated as an adult (`total_adults += 1`) | Age 12 still triggers `if age >= 12`, treated as an adult (`total_adults += 1`) |

### Boundary & Edge Cases
- **Age 6 boundary (`age == 6`)**: In the NEW version, an age of exactly 6 hits the `elif age >= 6` branch and increments `children`. (In the OLD version, it fell through to the catch-all `else`, which also incremented `children`, so the behavior at the lower bound is functionally identical for this specific branch, but now explicitly guarded).
- **Age 5 boundary (`age == 5`)**: In the NEW version, an age of 5 bypasses both `if` and `elif` checks, correctly resulting in 0 surcharge (free). In the OLD version, it incorrectly hit the catch-all `else` and was charged as a child.
- **Age 12 boundary (`age == 12`)**: Remains the strict threshold where a person transitions from being counted as a child to being counted as an adult.

### Unchanged Behavior
- Adults (and children aged 12 and older) continue to be counted toward `total_adults` and are subject to the 2-adult threshold and 200,000/night surcharge rate.
- The final calculation formula `(extra_adults * 200000 + children * 100000) * nights` remains structurally identical.