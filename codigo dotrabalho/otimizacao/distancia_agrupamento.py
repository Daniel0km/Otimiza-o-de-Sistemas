from math import isfinite
from typing import Sequence

from otimizacao.solucao import Solucao


def atribuir_distancia_agrupamento(front: Sequence[Solucao]) -> None:
    if not front:
        return
    objective_count = len(front[0].objectives)
    if objective_count == 0:
        raise ValueError("all solutions must have avaliard objectives")
    if any(len(solution.objectives) != objective_count for solution in front):
        raise ValueError("solutions must have the same number of objectives")
    if any(
        not isfinite(value)
        for solution in front
        for value in solution.objectives
    ):
        raise ValueError("objective values must be finite")

    for solution in front:
        solution.crowding_distance = 0.0
    if len(front) <= 2:
        for solution in front:
            solution.crowding_distance = float("inf")
        return

    for objective_index in range(objective_count):
        ordered = sorted(
            front,
            key=lambda solution: solution.objectives[objective_index],
        )
        ordered[0].crowding_distance = float("inf")
        ordered[-1].crowding_distance = float("inf")

        objective_min = ordered[0].objectives[objective_index]
        objective_max = ordered[-1].objectives[objective_index]
        span = objective_max - objective_min
        if span == 0:
            continue

        for index in range(1, len(ordered) - 1):
            if isfinite(ordered[index].crowding_distance):
                previous_value = ordered[index - 1].objectives[objective_index]
                next_value = ordered[index + 1].objectives[objective_index]
                ordered[index].crowding_distance += (
                    next_value - previous_value
                ) / span
