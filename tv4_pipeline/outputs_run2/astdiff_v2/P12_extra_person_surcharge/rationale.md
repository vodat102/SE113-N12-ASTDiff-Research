### Intent
The logic was changed to properly segment child ages into distinct billing tiers (ages 6–11 incurring a surcharge and ages under 6 remaining free), replacing a previous catch-all `else` branch that treated all children under 12 uniformly.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `child_ages = [4]` (Age under 6) | Treated as `children += 1`, incurring a 100,000/night surcharge | Hits the `else` block (implied), incorrectly captured by old catch-all (wait, looking at AST, old likely had `children += 1` directly under the `else`, meaning under-6 children were incorrectly charged). Now bypassed by `elif age >= 6`, resulting in `0` surcharge. |
| `child_ages = [8]` (Age 6-11) | Incurred 100,000/night surcharge via the old catch-all `else` | Explicitly caught by `elif age >= 6`, incurring the 100,000/night surcharge. |
| `child_ages = [12]` (Age 12+) | Counted as an adult (`total_adults += 1`) | Counted as an adult (`total_adults += 1`), unchanged. |

### Boundary & Edge Cases
- **Age 6 threshold (`age == 6`)**: In the old implementation, `age == 6` fell into the `else` branch (treating ages 0-11 as `children += 1`). In the new implementation, `age == 6` explicitly triggers `elif age >= 6`, adding to `children += 1`. (Behaviorally equivalent for age 6, but structurally guarded).
- **Age 5.99 / Under 6 threshold (`age < 6`)**: In the old code, any age `< 12` that wasn't `>= 12` fell into the `else` block, meaning a newborn (`age = 0`) was counted as a chargeable child (`children += 1`). In the new code, `age < 6` skips both `if` and `elif`, correctly bypassing the child surcharge entirely.

### Unchanged Behavior
- Children aged 12 and above (`age >= 12`) continue to be reclassified as adults (`total_adults += 1`).
- Children aged 6 to 11 (`6 <= age < 12`) continue to incur the 100,000/night child surcharge.
- The adult threshold calculation (`max(0, total_adults - 2)`) and final multiplication by `nights` remain unchanged.