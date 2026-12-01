"""Feasibility-preserving construction, cruzamento, and mutation operators."""

import random
from typing import Dict, List, Optional, Sequence
from math import hypot

from modelos.cliente import Cliente
from modelos.instancia_problema import InstanciaProblema
from modelos.veiculo import Veiculo
from otimizacao.avaliador import Avaliador
from otimizacao.solucao import Rota, Solucao


class OperadoresGeneticos:
    """Build and vary customer orderings while respecting fleet constraints."""

    def __init__(
        self,
        instance: InstanciaProblema,
        rng: Optional[random.Random] = None,
    ) -> None:
        self.instance = instance
        self.rng = rng if rng is not None else random.Random()
        self.evaluator = Avaliador(instance)
        self._customers = {
            customer.customer_id: customer for customer in instance.clientes
        }

    def criar_solucao_aleatoria(self) -> Solucao:
        """Create a feasible candidate from a shuffled customer ordering."""
        customer_ids = list(self._customers)
        self.rng.shuffle(customer_ids)
        return self._construir_solucao(customer_ids)

    def cruzamento(self, first: Solucao, second: Solucao) -> Solucao:
        """Apply order cruzamento and decode the resulting customer permutation."""
        first_order = self._ordem_clientes(first)
        second_order = self._ordem_clientes(second)
        if set(first_order) != set(second_order):
            raise ValueError("parents must contain the same customer IDs")
        child_order = self._cruzamento_por_ordem(first_order, second_order)
        try:
            return self._construir_solucao(child_order)
        except ValueError:
            return first.clonar(keep_objectives=False)

    def mutar(self, solution: Solucao) -> Solucao:
        """Swap or reverse customer order, retaining the parent if infeasible."""
        ordem_clientes = self._ordem_clientes(solution)
        if len(ordem_clientes) < 2:
            return solution.clonar(keep_objectives=False)

        first_index, second_index = sorted(self.rng.sample(range(len(ordem_clientes)), 2))
        ordem_mutada = ordem_clientes[:]
        if self.rng.random() < 0.5:
            ordem_mutada[first_index], ordem_mutada[second_index] = (
                ordem_mutada[second_index],
                ordem_mutada[first_index],
            )
        else:
            ordem_mutada[first_index:second_index + 1] = reversed(
                ordem_mutada[first_index:second_index + 1]
            )

        try:
            return self._construir_solucao(ordem_mutada)
        except ValueError:
            return solution.clonar(keep_objectives=False)

    def _construir_solucao(self, ordem_clientes: Sequence[int]) -> Solucao:
        if len(ordem_clientes) != len(self._customers):
            raise ValueError("customer ordering must contain every customer")
        if set(ordem_clientes) != set(self._customers):
            raise ValueError("customer ordering must contain each customer exactly once")

        routes_by_vehicle: Dict[int, List[int]] = {}
        for customer_id in ordem_clientes:
            customer = self._customers[customer_id]
            candidates = []
            for vehicle in self.instance.veiculos:
                current_route = routes_by_vehicle.get(vehicle.veiculo_id, [])
                if sum(self._customers[cid].demand for cid in current_route) + customer.demand > vehicle.capacidade:
                    continue
                proposed_route = self._ordem_vizinho_mais_proximo(
                    current_route + [customer_id]
                )
                distance = self._distancia_rota(proposed_route)
                if (
                    vehicle.autonomia_maxima is not None
                    and distance > vehicle.autonomia_maxima
                ):
                    continue
                incremental_cost = (
                    distance * vehicle.custo_por_distancia
                    + (vehicle.custo_fixo if not current_route else 0.0)
                )
                candidates.append((incremental_cost, vehicle, proposed_route))

            if not candidates:
                raise ValueError(
                    f"no available vehicle can feasibly serve customer {customer_id}"
                )

            candidates.sort(key=lambda candidate: candidate[0])
            best_cost = candidates[0][0]
            equally_good = [
                candidate for candidate in candidates
                if abs(candidate[0] - best_cost) <= 1e-12
            ]
            _, selected_vehicle, selected_route = self.rng.choice(equally_good)
            routes_by_vehicle[selected_vehicle.veiculo_id] = selected_route

        routes = tuple(
            Rota(vehicle_id, tuple(customer_ids))
            for vehicle_id, customer_ids in sorted(routes_by_vehicle.items())
        )
        solution = Solucao(routes)
        self.evaluator.avaliar(solution)
        return solution

    def _ordem_clientes(self, solution: Solucao) -> List[int]:
        return [
            customer_id
            for route in solution.routes
            for customer_id in route.customer_ids
        ]

    def _cruzamento_por_ordem(
        self,
        first: Sequence[int],
        second: Sequence[int],
    ) -> List[int]:
        if len(first) < 2:
            return list(first)

        left, right = sorted(self.rng.sample(range(len(first)), 2))
        child: List[Optional[int]] = [None] * len(first)
        child[left:right + 1] = first[left:right + 1]
        remaining = [
            gene for gene in second[right + 1:] + second[:right + 1]
            if gene not in child
        ]
        empty_positions = list(range(right + 1, len(first))) + list(range(0, left))
        for position, gene in zip(empty_positions, remaining):
            child[position] = gene
        if any(gene is None for gene in child):
            raise RuntimeError("order cruzamento produced an incomplete permutation")
        return [gene for gene in child if gene is not None]

    def _ordem_vizinho_mais_proximo(self, customer_ids: Sequence[int]) -> List[int]:
        remaining = set(customer_ids)
        ordered = []
        current_x = self.instance.deposito.x
        current_y = self.instance.deposito.y

        while remaining:
            next_id = min(
                remaining,
                key=lambda customer_id: hypot(
                    self._customers[customer_id].x - current_x,
                    self._customers[customer_id].y - current_y,
                ),
            )
            ordered.append(next_id)
            remaining.remove(next_id)
            current_x = self._customers[next_id].x
            current_y = self._customers[next_id].y
        return ordered

    def _distancia_rota(self, customer_ids: Sequence[int]) -> float:
        depot = self.instance.deposito
        distance = 0.0
        current_x, current_y = depot.x, depot.y
        for customer_id in customer_ids:
            customer: Cliente = self._customers[customer_id]
            distance += hypot(customer.x - current_x, customer.y - current_y)
            current_x, current_y = customer.x, customer.y
        distance += hypot(depot.x - current_x, depot.y - current_y)
        return distance
