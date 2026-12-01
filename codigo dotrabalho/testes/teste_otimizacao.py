import math
import unittest

from modelos import Cliente, Deposito, InstanciaProblema, TipoVeiculo, Veiculo
from otimizacao import (
    Avaliador,
    NSGA2,
    Rota,
    Solucao,
    atribuir_distancia_agrupamento,
    domina,
    ordenacao_nao_dominada,
)


def make_instance() -> InstanciaProblema:
    return InstanciaProblema(
        deposito=Deposito(0, 0),
        clientes=(
            Cliente(1, 1, 0, 1, 0, 0, 2),
            Cliente(2, 2, 0, 1, 0, 0, 2),
            Cliente(3, 0, 2, 1, 0, 0, 2),
        ),
        veiculos=(
            Veiculo(1, TipoVeiculo.CONVENCIONAL, 2, 5, 1),
            Veiculo(2, TipoVeiculo.ELETRICO, 3, 2, 1, 10),
        ),
        penalidade_espera_por_unidade=0.5,
        penalidade_atraso_por_unidade=2,
    )


class ParetoOperationsTests(unittest.TestCase):
    def test_dominance_and_non_dominated_fronts(self) -> None:
        best = Solucao((), (1, 2))
        dominated = Solucao((), (2, 3))
        tradeoff = Solucao((), (3, 1))

        self.assertTrue(domina(best, dominated))
        self.assertFalse(domina(best, tradeoff))
        fronts = ordenacao_nao_dominada([best, dominated, tradeoff])
        self.assertEqual(fronts, [[best, tradeoff], [dominated]])
        self.assertEqual(dominated.rank, 1)

    def test_crowding_distance_marks_front_extremes(self) -> None:
        front = [
            Solucao((), (1, 3)),
            Solucao((), (2, 2)),
            Solucao((), (3, 1)),
        ]

        atribuir_distancia_agrupamento(front)

        self.assertTrue(math.isinf(front[0].crowding_distance))
        self.assertGreater(front[1].crowding_distance, 0)
        self.assertTrue(math.isinf(front[2].crowding_distance))


class AvaliadorTests(unittest.TestCase):
    def test_avaliars_operating_cost(self) -> None:
        instance = make_instance()
        solution = Solucao((Rota(1, (1, 2)), Rota(2, (3,))))

        avaliado = Avaliador(instance).avaliar(solution)

        self.assertAlmostEqual(avaliado.objectives[0], 5 + 4 + 2 + 4)

    def test_charges_waiting_when_vehicle_arrives_early(self) -> None:
        instance = InstanciaProblema(
            deposito=Deposito(0, 0),
            clientes=(Cliente(1, 1, 0, 1, 0, 4, 8),),
            veiculos=(Veiculo(1, TipoVeiculo.CONVENCIONAL, 2, 5, 1),),
            penalidade_espera_por_unidade=0.5,
            penalidade_atraso_por_unidade=2,
        )
        solution = Solucao((Rota(1, (1,)),))

        Avaliador(instance).avaliar(solution)

        # Arrival at 1, ready at 4: 3 time units waiting * 0.5.
        self.assertAlmostEqual(solution.objectives[1], 1.5)

    def test_charges_delay_from_arrival_time(self) -> None:
        instance = InstanciaProblema(
            deposito=Deposito(0, 0),
            clientes=(Cliente(1, 5, 0, 1, 0, 0, 3),),
            veiculos=(Veiculo(1, TipoVeiculo.CONVENCIONAL, 2, 5, 1),),
            penalidade_espera_por_unidade=0.5,
            penalidade_atraso_por_unidade=2,
        )
        solution = Solucao((Rota(1, (1,)),))

        Avaliador(instance).avaliar(solution)

        # Arrival at 5, due at 3: 2 time units late * 2.
        self.assertAlmostEqual(solution.objectives[1], 4.0)

    def test_on_time_arrival_has_no_time_penalty(self) -> None:
        instance = InstanciaProblema(
            deposito=Deposito(0, 0),
            clientes=(Cliente(1, 2, 0, 1, 0, 1, 3),),
            veiculos=(Veiculo(1, TipoVeiculo.CONVENCIONAL, 2, 5, 1),),
            penalidade_espera_por_unidade=0.5,
            penalidade_atraso_por_unidade=2,
        )
        solution = Solucao((Rota(1, (1,)),))

        Avaliador(instance).avaliar(solution)

        self.assertEqual(solution.objectives[1], 0.0)

    def test_rejects_missing_customers_and_capacity_violation(self) -> None:
        evaluator = Avaliador(make_instance())
        with self.assertRaisesRegex(ValueError, "cada cliente deve ser visitado"):
            evaluator.avaliar(Solucao((Rota(1, (1,)),)))
        with self.assertRaisesRegex(ValueError, "excede sua capacidade"):
            evaluator.avaliar(Solucao((Rota(1, (1, 2, 3)),)))


class NSGA2Tests(unittest.TestCase):
    def test_run_returns_feasible_non_dominated_solutions(self) -> None:
        instance = make_instance()
        algorithm = NSGA2(
            instance,
            population_size=8,
            generations=5,
            seed=19,
        )

        result = algorithm.executar()

        self.assertTrue(result)
        evaluator = Avaliador(instance)
        for solution in result:
            self.assertEqual(evaluator.avaliar(solution).objectives, solution.objectives)
            visited = [
                customer_id
                for route in solution.routes
                for customer_id in route.customer_ids
            ]
            self.assertCountEqual(visited, (1, 2, 3))
        for index, solution in enumerate(result):
            self.assertFalse(
                any(
                    domina(other, solution)
                    for other_index, other in enumerate(result)
                    if other_index != index
                )
            )


if __name__ == "__main__":
    unittest.main()
