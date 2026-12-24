### Intent
The logic was updated to refine the early check-increasing surcharge (BR-10) by introducing a more granular tiered pricing structure for very early morning arrivals. Specifically, it distinguishes check-ins between 06:00 and 12:00 from those before 06:00.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Check-in at 08:00 (`hour=8, minute=0`) | Returned a 100% surcharge of the nightly rate (treated as extreme early arrival) | Returns a 50% surcharge of the nightly rate |
| Check-in at 04:00 (`hour=4, minute=0`) | Returns a 100% surcharge of the nightly rate | Returns a 100% surcharge of the nightly rate |

### Boundary & Edge Cases
- **06:00 boundary (`hour=6, minute=0` / `t=360`):** Shifts from triggering the maximum 100% surcharge to the newly introduced 50% tier.
- **12:00 boundary (`hour=12, minute=0` / `t=720`):** Remains the threshold where the surcharge drops from 50% to 30% (though the 50% tier now only applies down to 06:00 instead of covering everything below 12:00).

### Unchanged Behavior
- Check-ins at or after 14:00 (`t >= 840`) continue to incur a 0% surcharge (`early_checkin_fee` returns `0`).
- Check-ins between 12:00 and 14:00 continue to incur a 30% surcharge.
- Extremely early check-ins before 06:00 (`t < 360`) continue to incur the maximum 100% surcharge.