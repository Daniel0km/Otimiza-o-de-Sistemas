import unittest

from modelos.cliente import Cliente


class ClienteTests(unittest.TestCase):
    def test_creates_customer_with_valid_soft_time_window(self) -> None:
        customer = Cliente(1, 2.5, 3.0, 4, 5, 8, 10)

        self.assertEqual(customer.customer_id, 1)
        self.assertEqual(customer.demand, 4)
        self.assertEqual(customer.ready_time, 8)
        self.assertEqual(customer.due_time, 10)

    def test_allows_zero_service_and_zero_demand(self) -> None:
        customer = Cliente(1, 0, 0, 0, 0, 5, 5)

        self.assertEqual(customer.demand, 0)
        self.assertEqual(customer.service_time, 0)

    def test_rejects_nonpositive_customer_id(self) -> None:
        with self.assertRaisesRegex(ValueError, "customer_id must be positive"):
            Cliente(0, 0, 0, 1, 0, 0, 1)

    def test_rejects_negative_demand_and_service_time(self) -> None:
        with self.assertRaisesRegex(ValueError, "demand cannot be negative"):
            Cliente(1, 0, 0, -1, 0, 0, 1)
        with self.assertRaisesRegex(ValueError, "service_time cannot be negative"):
            Cliente(1, 0, 0, 1, -1, 0, 1)

    def test_rejects_invalid_time_window_and_nonfinite_coordinates(self) -> None:
        with self.assertRaisesRegex(ValueError, "ready_time cannot be later"):
            Cliente(1, 0, 0, 1, 0, 2, 1)
        with self.assertRaisesRegex(ValueError, "x must be finite"):
            Cliente(1, float("inf"), 0, 1, 0, 0, 1)

    def test_rejects_boolean_customer_id(self) -> None:
        with self.assertRaisesRegex(TypeError, "customer_id must be an integer"):
            Cliente(True, 0, 0, 1, 0, 0, 1)


if __name__ == "__main__":
    unittest.main()
