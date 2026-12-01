import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from principal import main


class MainTests(unittest.TestCase):
    def test_runs_algorithm_and_writes_requested_graph(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "nested" / "pareto.svg"
            stdout = io.StringIO()

            with contextlib.redirect_stdout(stdout):
                result = main([
                    "--population-size",
                    "6",
                    "--generations",
                    "1",
                    "--seed",
                    "3",
                    "--output",
                    str(output_path),
                ])

            self.assertEqual(result, 0)
            self.assertTrue(output_path.is_file())
            self.assertIn("Pontos nao dominados distintos:", stdout.getvalue())
            self.assertIn("Grafico salvo em:", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
