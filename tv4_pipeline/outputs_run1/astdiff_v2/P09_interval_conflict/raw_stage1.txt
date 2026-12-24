### Intent
The interval overlap condition was modified from inclusive-exclusive boundaries to strictly exclusive boundaries to ensure that adjacent bookings sharing a precise endpoint do not register as conflicting.

### Behavior Contrast
| Input scenario | OLD behavior (inferred) | NEW behavior |
|---|---|---|
| Interval `a` is `[1, 5]` and `b` starts exactly where `a` ends: `[5, 10]` (`s=5, e=10, start=1, end=5`) | `True` (considered an overlap due to inclusive touch at `5`) | `False` (strictly non-overlapping since `5 < 5` is false) |
| Interval `a` is `[1, 5]` and `b` is strictly overlapping: `[4, 8]` (`s=4, e=8, start=1, end=5`) | `True` | `True` |

### Boundary & Edge Cases
- **Touch points (Exact endpoint equality):** When one interval ends exactly at the start of another (e.g., `a_end == b_start` or `b_end == a_start`), the OLD version evaluated to `True`, whereas the NEW version evaluates to `False`.

### Unchanged Behavior
- Intervals that share positive duration/overlap (where `a_start < b_end` and `b_start < a_end` strictly hold) continue to return `True`.
- Intervals that are completely disjoint with a gap between them (e.g., `[1, 3]` and `[4, 6]`) continue to return `False`.