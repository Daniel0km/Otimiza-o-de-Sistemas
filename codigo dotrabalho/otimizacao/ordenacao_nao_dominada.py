from typing import List, Sequence

from otimizacao.dominancia import domina
from otimizacao.solucao import Solucao


def ordenacao_nao_dominada(
    population: Sequence[Solucao],
) -> List[List[Solucao]]:
    if any(not solution.objectives for solution in population):
        raise ValueError("todas as soluções devem ter objetivos válidos")

    dominated_indices = [[] for _ in population]
    domination_counts = [0 for _ in population]
    fronts: List[List[int]] = [[]]

    for first_index, first in enumerate(population):
        for second_index, second in enumerate(population):
            if first_index == second_index:
                continue
            if domina(first, second):
                dominated_indices[first_index].append(second_index)
            elif domina(second, first):
                domination_counts[first_index] += 1
        if domination_counts[first_index] == 0:
            first.rank = 0
            fronts[0].append(first_index)

    front_index = 0
    while front_index < len(fronts) and fronts[front_index]:
        next_front = []
        for solution_index in fronts[front_index]:
            for dominated_index in dominated_indices[solution_index]:
                domination_counts[dominated_index] -= 1
                if domination_counts[dominated_index] == 0:
                    population[dominated_index].rank = front_index + 1
                    next_front.append(dominated_index)
        if next_front:
            fronts.append(next_front)
        front_index += 1

    return [[population[index] for index in front] for front in fronts]
