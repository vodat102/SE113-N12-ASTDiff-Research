def settle(total, deposit_paid):
    amount_due = total - deposit_paid
    if amount_due > 0:
        return ("CHARGE", amount_due)
    elif amount_due < 0:
        return ("REFUND", -amount_due)
    return ("NONE", 0)
