from dataclasses import dataclass, field
from typing import Optional, Tuple


@dataclass(frozen=True)
class Rota:
    vehicle_id: int
    customer_ids: Tuple[int, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.vehicle_id, int) or isinstance(self.vehicle_id, bool):
            raise TypeError("vehicle_id must be an integer")
        if self.vehicle_id <= 0:
            raise ValueError("vehicle_id must be positive")

        customer_ids = tuple(self.customer_ids)
        if not customer_ids:
            raise ValueError("a route must contain at least one customer")
        if any(not isinstance(customer_id, int) or isinstance(customer_id, bool)
               for customer_id in customer_ids):
            raise TypeError("customer IDs must be integers")
        if any(customer_id <= 0 for customer_id in customer_ids):
            raise ValueError("customer IDs must be positive")
        if len(customer_ids) != len(set(customer_ids)):
            raise ValueError("a route cannot visit a customer more than once")
        object.__setattr__(self, "customer_ids", customer_ids)


@dataclass
class Solucao:
    routes: Tuple[Rota, ...]
    objectives: Tuple[float, ...] = ()
    rank: Optional[int] = field(default=None, compare=False)
    crowding_distance: float = field(default=0.0, compare=False)

    def __post_init__(self) -> None:
        self.routes = tuple(self.routes)
        self.objectives = tuple(self.objectives)
        if any(not isinstance(route, Rota) for route in self.routes):
            raise TypeError("routes must contain only Rota objects")
        if self.objectives and any(
            not isinstance(value, (int, float)) or isinstance(value, bool)
            for value in self.objectives
        ):
            raise TypeError("objective values must be numeric")

    def clonar(self, *, keep_objectives: bool = True) -> "Solucao":
        return Solucao(
            routes=self.routes,
            objectives=self.objectives if keep_objectives else (),
            rank=self.rank if keep_objectives else None,
            crowding_distance=self.crowding_distance if keep_objectives else 0.0,
        )
