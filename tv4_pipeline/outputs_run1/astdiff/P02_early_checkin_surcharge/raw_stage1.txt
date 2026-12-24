### Intent
The change refines the early check-in surcharge tiers to introduce a finer-grained policy for check-ins occurring between midnight and 6:00 AM, satisfying requirement BR-10 by charging a higher 100% surcharge for extremely early arrivals.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Check-in at 05:30 (t = 330 < 360) | Returned `50`% (treated same as 6 AM – 12 PM) | Returns `100`% surcharge |
| Check-in at 07:00 (t = 420, $100 rate) | Returned `50`% ($50 fee) | Returns `50`% ($50 fee) |
| Check-in at 13:00 (t = 780, $100 rate) | Returned `30`% ($30 fee) | Returns `30`% ($30 fee) |

### Boundary & Edge Cases
- **06:00 (t = 360):** The critical boundary separating the new highest-tier surcharge (`100%` for $< 6:00$) from the previous tier (`50%` for $\ge 6:00$).

### Unchanged Behavior
- Check-ins at or after 14:00 still incur a `0%` surcharge.
- Check-ins between 12:00 and 13:59 still incur a `30%` surcharge.
- Check-ins between 06:00 and 11:59 still incur a `50%` surcharge.