### Intent
The logic was changed to prioritize the VIP discount when both the voucher and VIP discounts are equal. This ensures a consistent tie-breaking preference for the VIP tier over the voucher when their monetary values match.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| `vip_discount = 10`, `voucher_discount = 10` (Equal discounts) | Returns `("VOUCHER", 10)` (favoring the voucher due to `>=`) | Returns `("VIP", 10)` (favoring the VIP discount due to strict `>`) |
| `vip_discount = 10`, `voucher_discount = 15` (Voucher strictly greater) | Returns `("VOUCHER", 15)` | Returns `("VOUCHER", 15)` |
| `vip_discount = 15`, `voucher_discount = 10` (VIP strictly greater) | Returns `("VIP", 15)` | Returns `("VIP", 15)` |

### Boundary & Edge Cases
- **Threshold Boundary (`vip_discount == voucher_discount`)**: The critical behavioral shift occurs exactly when `voucher_discount` equals `vip_discount`. Previously, the condition `voucher_discount >= vip_discount` evaluated to `True` for equality, returning the voucher. Now, `voucher_discount > vip_discount` evaluates to `False` for equality, causing the function to fall through and return the VIP discount.

### Unchanged Behavior
- When `voucher_discount` is strictly greater than `vip_discount`, the function continues to select and return the voucher.
- When `vip_discount` is strictly greater than `voucher_discount`, the function continues to select and return the VIP discount.