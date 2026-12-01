from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Cliente:
    customer_id: int
    x: float
    y: float
    demand: float
    service_time: float
    ready_time: float
    due_time: float

    def __post_init__(self) -> None:
        if not isinstance(self.customer_id, int) or isinstance(self.customer_id, bool):
            raise TypeError("customer_id must be an integer")
        if self.customer_id <= 0:
            raise ValueError("customer_id must be positive; the depot is not a customer")

        numeric_values = {
            "x": self.x,
            "y": self.y,
            "demand": self.demand,
            "service_time": self.service_time,
            "ready_time": self.ready_time,
            "due_time": self.due_time,
        }
        for name, value in numeric_values.items():
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise TypeError(f"{name} must be a number")
            if not isfinite(value):
                raise ValueError(f"{name} must be finite")

        if self.demand < 0:
            raise ValueError("demand cannot be negative")
        if self.service_time < 0:
            raise ValueError("service_time cannot be negative")
        if self.ready_time > self.due_time:
            raise ValueError("ready_time cannot be later than due_time")
