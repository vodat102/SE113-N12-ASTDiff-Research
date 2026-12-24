def select_best_discount(vip_discount, voucher_discount):
    if voucher_discount >= vip_discount:
        return ("VOUCHER", voucher_discount)
    return ("VIP", vip_discount)
