from math import isfinite
from otimizacao.solucao import Solucao

def domina(first: Solucao, second: Solucao) -> bool:
    first_values = first.objectives
    second_values = second.objectives
    if not first_values or not second_values:
        raise ValueError("Ambas as soluções devem ter objetivos válidos")
    if len(first_values) != len(second_values):
        raise ValueError("As soluções devem ter o mesmo número de objetivos")
    if any(not isfinite(value) for value in first_values + second_values):
        raise ValueError("Os valores dos objetivos devem ser finitos")

    no_worse = all(a <= b for a, b in zip(first_values, second_values))
    strictly_better = any(a < b for a, b in zip(first_values, second_values))
    return no_worse and strictly_better



