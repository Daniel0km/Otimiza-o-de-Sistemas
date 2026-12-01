import tempfile
import unittest
from pathlib import Path

from otimizacao.solucao import Solucao
from visualizacao import gerar_fronteira_pareto


class ParetoFrontierPlotTests(unittest.TestCase):
    def test_writes_svg_for_non_dominated_objectives(self) -> None:
        solutions = [
            Solucao((), (1, 5)),
            Solucao((), (3, 2)),
            Solucao((), (4, 4)),
        ]
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "frontier.svg"

            result = gerar_fronteira_pareto(solutions, output_path)

            content = result.read_text(encoding="utf-8")
            self.assertIn("<svg", content)
            self.assertIn("Custo operacional (minimizar)", content)
            self.assertIn("Penalidade por atraso (minimizar)", content)
            self.assertIn("2 solucao(oes) nao dominada(s)", content)
            self.assertEqual(content.count("<circle "), 2)

    def test_rejects_solution_without_two_objectives(self) -> None:
        with self.assertRaisesRegex(ValueError, "exactly two objectives"):
            gerar_fronteira_pareto([Solucao((), (1,))])

    def test_rejects_empty_input(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least one"):
            gerar_fronteira_pareto([])


if __name__ == "__main__":
    unittest.main()
