from dataclasses import dataclass
from math import isfinite
from typing import Tuple

from modelos.cliente import Cliente
from modelos.deposito import Deposito
from modelos.veiculo import Veiculo


@dataclass(frozen=True)
class InstanciaProblema:
    deposito: Deposito
    clientes: Tuple[Cliente, ...]
    veiculos: Tuple[Veiculo, ...]
    penalidade_espera_por_unidade: float = 0.5
    penalidade_atraso_por_unidade: float = 5.0

    def __post_init__(self) -> None:
        if not isinstance(self.deposito, Deposito):
            raise TypeError("deposito deve ser uma instancia de Deposito")

        clientes = tuple(self.clientes)
        veiculos = tuple(self.veiculos)
        object.__setattr__(self, "clientes", clientes)
        object.__setattr__(self, "veiculos", veiculos)

        if not clientes:
            raise ValueError("a instancia deve conter pelo menos um cliente")
        if not veiculos:
            raise ValueError("a instancia deve conter pelo menos um veiculo")
        if any(not isinstance(cliente, Cliente) for cliente in clientes):
            raise TypeError("todos os clientes devem ser instancias de Cliente")
        if any(not isinstance(veiculo, Veiculo) for veiculo in veiculos):
            raise TypeError("todos os veiculos devem ser instancias de Veiculo")

        customer_ids = [cliente.customer_id for cliente in clientes]
        if len(customer_ids) != len(set(customer_ids)):
            raise ValueError("os identificadores dos clientes devem ser unicos")
        if self.deposito.deposito_id in customer_ids:
            raise ValueError("o identificador do deposito nao pode ser de um cliente")

        vehicle_ids = [veiculo.veiculo_id for veiculo in veiculos]
        if len(vehicle_ids) != len(set(vehicle_ids)):
            raise ValueError("os identificadores dos veiculos devem ser unicos")

        penalties = {
            "penalidade_espera_por_unidade": self.penalidade_espera_por_unidade,
            "penalidade_atraso_por_unidade": self.penalidade_atraso_por_unidade,
        }
        for name, penalty in penalties.items():
            if not isinstance(penalty, (int, float)) or isinstance(penalty, bool):
                raise TypeError(f"{name} deve ser numerica")
            if not isfinite(penalty):
                raise ValueError(f"{name} deve ser finita")
            if penalty < 0:
                raise ValueError(f"{name} nao pode ser negativa")
