import json
from pathlib import Path
from typing import Any, Dict, Union

from modelos import Cliente, Deposito, InstanciaProblema, TipoVeiculo, Veiculo


def carregar_instancia_exemplo() -> InstanciaProblema:
    return carregar_instancia(Path(__file__).with_name("instancia_exemplo.json"))


def carregar_instancia(path: Union[str, Path]) -> InstanciaProblema:
    with Path(path).open("r", encoding="utf-8-sig") as input_file:
        data = json.load(input_file)
    if not isinstance(data, dict):
        raise ValueError("the JSON root must be an object")

    depot_data = _require_object(data.get("deposito"), "deposito")
    customer_records = _require_list(data.get("clientes"), "clientes")
    vehicle_records = _require_list(data.get("veiculos"), "veiculos")

    customers = tuple(
        Cliente(**_require_object(record, f"clientes[{index}]"))
        for index, record in enumerate(customer_records)
    )
    vehicles = tuple(
        _build_vehicle(record, index)
        for index, record in enumerate(vehicle_records)
    )

    return InstanciaProblema(
        deposito=Deposito(**depot_data),
        clientes=customers,
        veiculos=vehicles,
        penalidade_espera_por_unidade=data.get(
            "penalidade_espera_por_unidade", 0.5
        ),
        penalidade_atraso_por_unidade=data.get(
            "penalidade_atraso_por_unidade", 5.0
        ),
    )


def _build_vehicle(record: Any, index: int) -> Veiculo:
    vehicle_data = _require_object(record, f"veiculos[{index}]")
    if "tipo" not in vehicle_data:
        raise ValueError(f"veiculos[{index}] is missing 'tipo'")
    try:
        vehicle_data["tipo"] = TipoVeiculo(vehicle_data["tipo"])
    except ValueError as error:
        raise ValueError(
            f"veiculos[{index}] has an unsupported vehicle type"
        ) from error
    return Veiculo(**vehicle_data)


def _require_object(value: Any, field_name: str) -> Dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"'{field_name}' must be a JSON object")
    return dict(value)


def _require_list(value: Any, field_name: str) -> list:
    if not isinstance(value, list):
        raise ValueError(f"'{field_name}' must be a JSON array")
    return value
