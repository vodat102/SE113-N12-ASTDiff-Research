### Intent
The code was modified to correctly tier child pricing by age, ensuring children aged 6 to 11 incur a child surcharge while children under 6 remain free. Previously, all children under 12 were incorrectly categorized together under the same surcharge logic.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `adults=2, child_ages=[4], nights=1` | Treated age 4 as a billable child: returned `100,000` | Treats age 4 as under 6 (free): returns `0` |
| `adults=2, child_ages=[8], nights=1` | Treated age 8 as a child (same tier): returned `100,000` | Explicitly matches `age >= 6` for the child surcharge: returns `100,000` |

### Boundary & Edge Cases
- **Age 6 boundary (`age=6`)**: Previously fell through to the under-6 category (free); now correctly caught by the new `elif age >= 6:` branch and assessed a 100,000/night surcharge.
- **Age 5 boundary (`age=5`)**: Falls through to the `else` block and remains free (0 surcharge).

### Unchanged Behavior
- Adults (and children aged 12+) still contribute to the `total_adults` count, which triggers the extra adult surcharge of 200,000/night when exceeding 2 adults.
- The final calculation continues to multiply the combined per-night surcharges correctly by the number of `nights`.