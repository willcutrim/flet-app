import unittest
from unittest.mock import patch

from services.api_client import ApiClientError
from state.cash_register_state import CashRegisterState
from state.sales_state import SalesState


class TimeoutWriteOperationTest(unittest.TestCase):
    def test_sale_timeout_does_not_create_local_sale(self):
        state = SalesState()
        initial_count = len(state.sales)

        with patch(
            "state.sales_state.sale_service.create_sale",
            side_effect=ApiClientError("A API demorou.", code="timeout"),
        ):
            result = state.add_sale(
                customer="Cliente",
                operator="Operador",
                items=[{"price": 10, "quantity": 1}],
                payment_method="Pix",
                cash_register_id=1,
            )

        self.assertFalse(result["success"])
        self.assertEqual(len(state.sales), initial_count)

    def test_cash_register_timeout_does_not_open_local_register(self):
        state = CashRegisterState()

        with patch(
            "state.cash_register_state.cash_register_service.list_cash_registers",
            return_value=[],
        ), patch(
            "state.cash_register_state.cash_register_service.open_cash_register",
            side_effect=ApiClientError("A API demorou.", code="timeout"),
        ):
            result = state.open_cash_register("Operador", 100)

        self.assertFalse(result["success"])
        self.assertIsNone(state.current_cash_register)


if __name__ == "__main__":
    unittest.main()
