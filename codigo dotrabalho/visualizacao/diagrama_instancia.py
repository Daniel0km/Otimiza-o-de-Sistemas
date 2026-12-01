

from pathlib import Path
import sys
from typing import Union

if __package__ in (None, ""):
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

from dados import carregar_instancia_exemplo
from modelos.instancia_problema import InstanciaProblema


def gerar_diagrama_instancia(
    instancia: InstanciaProblema,
    caminho_saida: Union[str, Path],
) -> Path:

    width, height = 1100, 700
    left, bottom = 120, 590
    scale_x, scale_y = 130.0, 95.0

    def position(x: float, y: float) -> tuple[float, float]:
        return left + x * scale_x, bottom - y * scale_y

    points = {
        cliente.customer_id: position(cliente.x, cliente.y)
        for cliente in instancia.clientes
    }
    depot_position = position(instancia.deposito.x, instancia.deposito.y)

    elements = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
            f'height="{height}" viewBox="0 0 {width} {height}" role="img">'
        ),
        "<title>Instancia implementada do problema de roteamento</title>",
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        (
            '<text x="550" y="42" text-anchor="middle" '
            'font-family="sans-serif" font-size="24" font-weight="bold">'
            "Instancia implementada</text>"
        ),
        (
            '<text x="550" y="68" text-anchor="middle" '
            'font-family="sans-serif" font-size="14" fill="#475569">'
            "Deposito, clientes, frota mista e restricoes reais do codigo</text>"
        ),
    ]

    nodes = [depot_position] + list(points.values())
    for first_index, first in enumerate(nodes):
        for second in nodes[first_index + 1:]:
            elements.append(
                (
                    f'<line x1="{first[0]:.1f}" y1="{first[1]:.1f}" '
                    f'x2="{second[0]:.1f}" y2="{second[1]:.1f}" '
                    'stroke="#cbd5e1" stroke-width="2"/>'
                )
            )

    depot_x, depot_y = depot_position
    elements.append(
        (
            f'<circle cx="{depot_x:.1f}" cy="{depot_y:.1f}" r="42" '
            'fill="#facc15" stroke="#111827" stroke-width="4"/>'
        )
    )
    elements.append(
        (
            f'<text x="{depot_x:.1f}" y="{depot_y - 8:.1f}" '
            'text-anchor="middle" font-family="sans-serif" '
            'font-size="22" font-weight="bold" fill="#111827">0</text>'
        )
    )
    elements.append(
        (
            f'<text x="{depot_x:.1f}" y="{depot_y + 63:.1f}" '
            'text-anchor="middle" font-family="sans-serif" '
            'font-size="16" font-weight="bold">Deposito</text>'
        )
    )
    elements.append(
        (
            f'<text x="{depot_x:.1f}" y="{depot_y + 84:.1f}" '
            'text-anchor="middle" font-family="sans-serif" '
            'font-size="13" fill="#475569">(0, 0)</text>'
        )
    )

    for cliente in instancia.clientes:
        x, y = points[cliente.customer_id]
        elements.append(
            (
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="35" '
                'fill="#38bdf8" stroke="#111827" stroke-width="4"/>'
            )
        )
        elements.append(
            (
                f'<text x="{x:.1f}" y="{y + 8:.1f}" '
                'text-anchor="middle" font-family="sans-serif" '
                'font-size="22" font-weight="bold" fill="#ffffff">'
                f"{cliente.customer_id}</text>"
            )
        )

        label_x = x
        label_y = y - 48
        anchor = "middle"
        if cliente.customer_id in (1, 3):
            label_x = x - 12
            anchor = "end"
        if cliente.customer_id in (2, 4):
            label_x = x + 12
            anchor = "start"

        elements.append(
            (
                f'<text x="{label_x:.1f}" y="{label_y:.1f}" '
                f'text-anchor="{anchor}" font-family="sans-serif" '
                'font-size="14" fill="#111827">'
                f'd<sub>{cliente.customer_id}</sub> = {cliente.demand:g}</text>'
            )
        )
        elements.append(
            (
                f'<text x="{label_x:.1f}" y="{label_y + 20:.1f}" '
                f'text-anchor="{anchor}" font-family="sans-serif" '
                'font-size="13" fill="#334155">'
                f"[{cliente.ready_time:g}, {cliente.due_time:g}] "
                f"servico {cliente.service_time:g}</text>"
            )
        )
        elements.append(
            (
                f'<text x="{label_x:.1f}" y="{label_y - 20:.1f}" '
                f'text-anchor="{anchor}" font-family="sans-serif" '
                'font-size="12" fill="#64748b">'
                f"({cliente.x:g}, {cliente.y:g})</text>"
            )
        )

    legend_x = 790
    legend_y = 108
    elements.extend([
        (
            f'<rect x="{legend_x - 20}" y="{legend_y - 38}" '
            'width="290" height="520" rx="12" '
            'fill="#f8fafc" stroke="#cbd5e1"/>'
        ),
        (
            f'<text x="{legend_x}" y="{legend_y}" font-family="sans-serif" '
            'font-size="18" font-weight="bold">Dados da instancia</text>'
        ),
        (
            f'<text x="{legend_x}" y="{legend_y + 34}" '
            'font-family="sans-serif" font-size="14">'
            f"G = (N, A), N = {{0, ..., {len(instancia.clientes)}}}</text>"
        ),
        (
            f'<text x="{legend_x}" y="{legend_y + 58}" '
            'font-family="sans-serif" font-size="14">'
            f"K = {{1, ..., {len(instancia.veiculos)}}} veiculos</text>"
        ),
        (
            f'<text x="{legend_x}" y="{legend_y + 82}" '
            'font-family="sans-serif" font-size="14">'
            f"Espera = {instancia.penalidade_espera_por_unidade:g}/u</text>"
        ),
        (
            f'<text x="{legend_x}" y="{legend_y + 106}" '
            'font-family="sans-serif" font-size="14">'
            f"Atraso = {instancia.penalidade_atraso_por_unidade:g}/u</text>"
        ),
    ])

    vehicle_y = legend_y + 150
    for vehicle in instancia.veiculos:
        label = "Convencional" if vehicle.tipo.value == "convencional" else "Eletrico"
        autonomy = (
            f"{vehicle.autonomia_maxima:g}"
            if vehicle.autonomia_maxima is not None
            else "sem limite"
        )
        elements.extend([
            (
                f'<rect x="{legend_x}" y="{vehicle_y - 18}" width="290" '
                'height="112" rx="10" fill="#ffffff" stroke="#94a3b8"/>'
            ),
            (
                f'<text x="{legend_x + 14}" y="{vehicle_y + 8}" '
                'font-family="sans-serif" font-size="15" font-weight="bold">'
                f"K={vehicle.veiculo_id} - {label}</text>"
            ),
            (
                f'<text x="{legend_x + 14}" y="{vehicle_y + 34}" '
                'font-family="sans-serif" font-size="13">'
                f"Capacidade: Q = {vehicle.capacidade:g}</text>"
            ),
            (
                f'<text x="{legend_x + 14}" y="{vehicle_y + 56}" '
                'font-family="sans-serif" font-size="13">'
                f"Custo fixo: {vehicle.custo_fixo:g}</text>"
            ),
            (
                f'<text x="{legend_x + 14}" y="{vehicle_y + 78}" '
                'font-family="sans-serif" font-size="13">'
                f"Custo/d: {vehicle.custo_por_distancia:g}; autonomia: {autonomy}</text>"
            ),
        ])
        vehicle_y += 130

    elements.extend([
        (
            f'<rect x="{legend_x}" y="{vehicle_y - 2}" width="290" '
            'height="58" rx="10" fill="#fff7ed" stroke="#fb923c"/>'
        ),
        (
            f'<text x="{legend_x + 14}" y="{vehicle_y + 22}" '
            'font-family="sans-serif" font-size="14" font-weight="bold">'
            "Estacao de recarga</text>"
        ),
        (
            f'<text x="{legend_x + 14}" y="{vehicle_y + 42}" '
            'font-family="sans-serif" font-size="13" fill="#9a3412">'
            "Nao implementada no codigo</text>"
        ),
    ])

    elements.extend([
        '<line x1="35" y1="650" x2="95" y2="650" '
        'stroke="#cbd5e1" stroke-width="3"/>',
        (
            '<text x="105" y="656" font-family="sans-serif" '
            'font-size="14">Arcos possiveis</text>'
        ),
        '<circle cx="268" cy="650" r="12" fill="#facc15" '
        'stroke="#111827" stroke-width="3"/>',
        (
            '<text x="288" y="656" font-family="sans-serif" '
            'font-size="14">Deposito</text>'
        ),
        '<circle cx="405" cy="650" r="12" fill="#38bdf8" '
        'stroke="#111827" stroke-width="3"/>',
        (
            '<text x="425" y="656" font-family="sans-serif" '
            'font-size="14">Clientes</text>'
        ),
        (
            '<text x="580" y="656" font-family="sans-serif" '
            'font-size="14" fill="#475569">'
            "Tempo de deslocamento = distancia euclidiana</text>"
        ),
        "</svg>",
    ])

    path = Path(caminho_saida)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(elements), encoding="utf-8")
    return path


def main() -> None:
    output = Path(__file__).with_name("instancia_implementada.svg")
    result = gerar_diagrama_instancia(
        carregar_instancia_exemplo(),
        output,
    )
    print(f"Diagrama salvo em: {result.resolve()}")


if __name__ == "__main__":
    main()
