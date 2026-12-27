from target import select_best_discount


def test_select_best_discount_voucher_greater():
    expected_result = ("VOUCHER", 15)
    actual_result = select_best_discount(10, 15)
    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_select_best_discount_vip_greater():
    expected_result = ("VIP", 15)
    actual_result = select_best_discount(15, 10)
    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_select_best_discount_exact_tie_boundary():
    expected_result = ("VIP", 10)
    actual_result = select_best_discount(10, 10)
    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"
