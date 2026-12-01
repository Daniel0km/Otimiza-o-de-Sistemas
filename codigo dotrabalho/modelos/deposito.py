from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Deposito:
    x: float
    y: float
    deposito_id: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.deposito_id, int) or isinstance(self.deposito_id, bool):
            raise TypeError("deposito_id deve ser um inteiro")
        if self.deposito_id < 0:
            raise ValueError("deposito_id nao pode ser negativo")

        for name, value in (("x", self.x), ("y", self.y)):
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise TypeError(f"{name} deve ser numerico")
            if not isfinite(value):
                raise ValueError(f"{name} deve ser finito")
