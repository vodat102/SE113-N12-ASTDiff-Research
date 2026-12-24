import pytest
from target import select_best_discount


def test_select_best_discount_exact_tie_favors_vip():
    """Verify that when VIP and voucher discounts are equal, VIP is prioritized."""
    vip_discount = 10
    voucher_discount = 10
    expected_result = ("VIP", 10)
    
    actual_result = select_best_discount(vip_discount, voucher_discount)
    
    assert actual_result == expected_result, (
        f"Expected tie-breaker to favor VIP discount {expected_result}, "
        f"but got {actual_result}"
    )


@pytest.mark.parametrize(
    "vip_discount, voucher_discount, expected_result",
    [
        (10, 15, ("VOUCHER", 15)),
        (15, 10, ("VIP", 15)),
    ],
)
def test_select_best_discount_strictly_greater(vip_discount, voucher_discount, expected_result):
    """Verify that the strictly greater discount is chosen when there is no tie."""
    actual_result = select_best_discount(vip_discount, voucher_discount)
    
    assert actual_result == expected_result, (
        f"For vip={vip_discount} and voucher={voucher_discount}, "
        f"expected {expected_result}, but got {actual_result}"
    )
