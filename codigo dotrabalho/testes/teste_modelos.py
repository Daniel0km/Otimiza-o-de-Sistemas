import unittest

from modelos import (
    Cliente,
    Deposito,
    InstanciaProblema,
    TipoVeiculo,
    Veiculo,
)


class DepositoTests(unittest.TestCase):
    def test_creates_depot_at_origin_by_default(self) -> None:
        depot = Deposito(0, 0)

        self.assertEqual(depot.deposito_id, 0)

    def test_rejects_nonfinite_coordinate(self) -> None:
        with self.assertRaisesRegex(ValueError, "x deve ser finito"):
            Deposito(float("inf"), 0)


class VeiculoTests(unittest.TestCase):
    def test_creates_conventional_and_electric_vehicles(self) -> None:
        conventional = Veiculo(1, TipoVeiculo.CONVENCIONAL, 10, 5, 1.2)
        electric = Veiculo(2, TipoVeiculo.ELETRICO, 8, 7, 0.8, 100)

        self.assertEqual(conventional.tipo, TipoVeiculo.CONVENCIONAL)
        self.assertEqual(electric.autonomia_maxima, 100)

    def test_rejects_invalid_capacity_and_vehicle_type(self) -> None:
        with self.assertRaisesRegex(ValueError, "capacidade deve ser positiva"):
            Veiculo(1, TipoVeiculo.ELETRICO, 0, 0, 1, 100)
        with self.assertRaisesRegex(TypeError, "tipo deve ser"):
            Veiculo(1, "eletrico", 1, 0, 1)


class InstanciaProblemaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.depot = Deposito(0, 0)
        self.customer = Cliente(1, 2, 1, 3, 1, 0, 10)
        self.vehicle = Veiculo(1, TipoVeiculo.ELETRICO, 10, 5, 0.8, 100)

    def test_creates_instance_and_freezes_input_collections(self) -> None:
        customers = [self.customer]
        vehicles = [self.vehicle]

        problem = InstanciaProblema(self.depot, customers, vehicles)
        customers.clear()
        vehicles.clear()

        self.assertEqual(problem.clientes, (self.customer,))
        self.assertEqual(problem.veiculos, (self.vehicle,))
        self.assertEqual(problem.penalidade_espera_por_unidade, 0.5)
        self.assertEqual(problem.penalidade_atraso_por_unidade, 5.0)

    def test_rejects_duplicate_customer_and_vehicle_ids(self) -> None:
        duplicate_customer = Cliente(1, 3, 1, 2, 1, 0, 10)
        with self.assertRaisesRegex(ValueError, "clientes devem ser unicos"):
            InstanciaProblema(
                self.depot,
                (self.customer, duplicate_customer),
                (self.vehicle,),
            )

        duplicate_vehicle = Veiculo(1, TipoVeiculo.CONVENCIONAL, 8, 3, 1)
        with self.assertRaisesRegex(ValueError, "veiculos devem ser unicos"):
            InstanciaProblema(
                self.depot,
                (self.customer,),
                (self.vehicle, duplicate_vehicle),
            )

    def test_rejects_customer_using_depot_id(self) -> None:
        depot = Deposito(0, 0, deposito_id=1)

        with self.assertRaisesRegex(ValueError, "identificador do deposito"):
            InstanciaProblema(depot, (self.customer,), (self.vehicle,))

    def test_rejects_negative_late_penalty(self) -> None:
        with self.assertRaisesRegex(ValueError, "nao pode ser negativa"):
            InstanciaProblema(
                self.depot,
                (self.customer,),
                (self.vehicle,),
                penalidade_atraso_por_unidade=-1,
            )


if __name__ == "__main__":
    unittest.main()
