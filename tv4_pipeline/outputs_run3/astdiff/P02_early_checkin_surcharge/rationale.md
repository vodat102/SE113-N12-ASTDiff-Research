### Intent
The logic was updated to refine the early check-increasingly tier structure for check-ins occurring before 12:00 PM (BR-10). It introduces a distinct intermediate fee tier for check-ins between 6:00 AM and 11:59 AM while preserving the maximum 100% surcharge for excessively early arrivals.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Check-in at 7:00 AM (`hour=7, minute=0`) | Returned `50`% of the nightly rate (due to falling into the pre-12:00 PM catch-all) | Returns `50`% of the nightly rate (now explicitly handled by the new `6 * 60` tier) |
| Check-in at 4:00 AM (`hour=4, minute=0`) | Returned `50`% of the nightly rate (assuming a single pre-noon tier) | Returns `100`% of the nightly rate (due to falling below the new 6:00 AM threshold) |

### Boundary & Edge Cases
- **6:00 AM boundary (`hour=6, minute=0`)**: Transitions the fee from 100% down to 50%.
- **12:00 PM boundary (`hour=12, minute=0`)**: Remains the threshold where the fee drops from 30% to 0%.

### Unchanged Behavior
- Check-ins at or after 2:00 PM (`t >= 14 * 60`) continue to incur a `0`% surcharge.
- Check-ins between 12:00 PM and 1:59 PM (`12 * 60 <= t < 14 * 60`) continue to incur a `30`% surcharge.