import random
from typing import List, Optional, Sequence
from modelos.instancia_problema import InstanciaProblema
from otimizacao.distancia_agrupamento import atribuir_distancia_agrupamento
from otimizacao.avaliador import Avaliador
from otimizacao.operadores_geneticos import OperadoresGeneticos
from otimizacao.ordenacao_nao_dominada import ordenacao_nao_dominada
from otimizacao.solucao import Solucao


class NSGA2:
    def __init__(
        self,
        instance: InstanciaProblema,
        population_size: int = 40,
        generations: int = 100,
        taxa_cruzamento: float = 0.9,
        taxa_mutacao: float = 0.2,
        seed: Optional[int] = None,
    ) -> None:
        if population_size < 2:
            raise ValueError("population_size must be at least 2")
        if generations < 1:
            raise ValueError("generations must be at least 1")
        if not 0.0 <= taxa_cruzamento <= 1.0:
            raise ValueError("taxa_cruzamento must be between 0 and 1")
        if not 0.0 <= taxa_mutacao <= 1.0:
            raise ValueError("taxa_mutacao must be between 0 and 1")

        self.instance = instance
        self.population_size = population_size
        self.generations = generations
        self.taxa_cruzamento = taxa_cruzamento
        self.taxa_mutacao = taxa_mutacao
        self.rng = random.Random(seed)
        self.evaluator = Avaliador(instance)
        self.operators = OperadoresGeneticos(instance, self.rng)

    def executar(self) -> List[Solucao]:
        population = [
            self.operators.criar_solucao_aleatoria()
            for _ in range(self.population_size)
        ]
        fronts = ordenacao_nao_dominada(population)
        self._atribuir_distancia_agrupamento(fronts)

        for _ in range(self.generations):
            offspring = []
            while len(offspring) < self.population_size:
                first = self._torneio(population)
                second = self._torneio(population)
                if self.rng.random() < self.taxa_cruzamento:
                    child = self.operators.cruzamento(first, second)
                else:
                    child = first.clonar(keep_objectives=False)
                if self.rng.random() < self.taxa_mutacao:
                    child = self.operators.mutar(child)
                self.evaluator.avaliar(child)
                offspring.append(child)

            population = self._selecionar_proxima_geracao(population + offspring)
            fronts = ordenacao_nao_dominada(population)
            self._atribuir_distancia_agrupamento(fronts)

        final_fronts = ordenacao_nao_dominada(population)
        return final_fronts[0]

    def _atribuir_distancia_agrupamento(
        self,
        fronts: Sequence[Sequence[Solucao]],
    ) -> None:
        for front in fronts:
            atribuir_distancia_agrupamento(front)

    def _torneio(self, population: Sequence[Solucao]) -> Solucao:
        first, second = self.rng.sample(list(population), 2)
        if first.rank != second.rank:
            return first if first.rank < second.rank else second
        if first.crowding_distance != second.crowding_distance:
            return (
                first
                if first.crowding_distance > second.crowding_distance
                else second
            )
        return self.rng.choice((first, second))

    def _selecionar_proxima_geracao(
        self,
        combined_population: Sequence[Solucao],
    ) -> List[Solucao]:
        selected = []
        for front in ordenacao_nao_dominada(combined_population):
            atribuir_distancia_agrupamento(front)
            available = self.population_size - len(selected)
            if len(front) <= available:
                selected.extend(front)
            else:
                selected.extend(
                    sorted(
                        front,
                        key=lambda solution: solution.crowding_distance,
                        reverse=True,
                    )[:available]
                )
                break
        return selected
