import json
import tempfile
import unittest
from pathlib import Path

from dados import carregar_instancia_exemplo, carregar_instancia
from modelos import TipoVeiculo


class DataLoaderTests(unittest.TestCase):
    def test_loads_example_scenario(self) -> None:
        instance = carregar_instancia_exemplo()

        self.assertEqual(len(instance.clientes), 5)
        self.assertEqual(len(instance.veiculos), 2)
        self.assertEqual(instance.veiculos[0].tipo, TipoVeiculo.CONVENCIONAL)
        self.assertEqual(instance.veiculos[1].tipo, TipoVeiculo.ELETRICO)

    def test_rejects_unsupported_vehicle_type(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"
            path.write_text(
                json.dumps({
                    "deposito": {"x": 0, "y": 0},
                    "clientes": [{
                        "customer_id": 1,
                        "x": 1,
                        "y": 1,
                        "demand": 1,
                        "service_time": 0,
                        "ready_time": 0,
                        "due_time": 5,
                    }],
                    "veiculos": [{
                        "veiculo_id": 1,
                        "tipo": "hibrido",
                        "capacidade": 2,
                        "custo_fixo": 1,
                        "custo_por_distancia": 1,
                    }],
                }),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "unsupported vehicle type"):
                carregar_instancia(path)


if __name__ == "__main__":
    unittest.main()
