### Intent
The change modifies the strictness of the boundary condition for the base tier of late checkout fees, ensuring that checking out exactly at 12:00 (12 * 60 minutes) incurs no late fee rather than pushing the guest into the next pricing tier.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `hour=12, minute=0` ($t = 720$) | Returned fee based on the 30% tier ($nightly\_rate \times 30 // 100$) | Returns $0$ (fee-free base tier) |
| `hour=11, minute=59` ($t = 719$) | Returns $0$ | Returns $0$ |
| `hour=12, minute=1` ($t = 721$) | Returns fee based on the 30% tier ($nightly\_rate \times 30 // 100$) | Returns fee based on the 30% tier ($nightly\_rate \times 30 // 100$) |

### Boundary & Edge Cases
- **Threshold Shift at $t = 720$ (12:00 PM):** The boundary for the $0$ fee tier was extended to inclusive (`<=`). Previously, 12:00 fell through to the `< 15 * 60` (30%) tier because $720 < 720$ was false. Now, $720 \le 720$ is true, correctly capturing 12:00 PM within the zero-fee bracket.

### Unchanged Behavior
- Checkouts before 12:00 PM ($t < 720$) continue to return $0$.
- Checkouts strictly after 12:00 PM ($t > 720$) evaluate against the subsequent tiers ($15 \times 60$, $18 \times 60$) and scale correctly with `late_checkout_fee`.