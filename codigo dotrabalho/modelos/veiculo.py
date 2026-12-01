from dataclasses import dataclass
from enum import Enum
from math import isfinite
from typing import Optional


class TipoVeiculo(Enum):
    CONVENCIONAL = "convencional"
    ELETRICO = "eletrico"


@dataclass(frozen=True)
class Veiculo:
    veiculo_id: int
    tipo: TipoVeiculo
    capacidade: float
    custo_fixo: float
    custo_por_distancia: float
    autonomia_maxima: Optional[float] = None

    def __post_init__(self) -> None:
        if not isinstance(self.veiculo_id, int) or isinstance(self.veiculo_id, bool):
            raise TypeError("veiculo_id deve ser um inteiro")
        if self.veiculo_id <= 0:
            raise ValueError("veiculo_id deve ser positivo")
        if not isinstance(self.tipo, TipoVeiculo):
            raise TypeError("tipo deve ser um membro de TipoVeiculo")

        numeric_values = {
            "capacidade": self.capacidade,
            "custo_fixo": self.custo_fixo,
            "custo_por_distancia": self.custo_por_distancia,
        }
        if self.autonomia_maxima is not None:
            numeric_values["autonomia_maxima"] = self.autonomia_maxima

        for name, value in numeric_values.items():
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise TypeError(f"{name} deve ser numerico")
            if not isfinite(value):
                raise ValueError(f"{name} deve ser finito")

        if self.capacidade <= 0:
            raise ValueError("capacidade deve ser positiva")
        if self.custo_fixo < 0:
            raise ValueError("custo_fixo nao pode ser negativo")
        if self.custo_por_distancia < 0:
            raise ValueError("custo_por_distancia nao pode ser negativo")
        if self.autonomia_maxima is not None and self.autonomia_maxima <= 0:
            raise ValueError("autonomia_maxima deve ser positiva")
