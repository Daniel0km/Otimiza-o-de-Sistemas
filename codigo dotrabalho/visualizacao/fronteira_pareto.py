import math
import webbrowser
from pathlib import Path
from typing import Sequence, Union

from otimizacao.ordenacao_nao_dominada import ordenacao_nao_dominada
from otimizacao.solucao import Solucao


def gerar_fronteira_pareto(
    solutions: Sequence[Solucao],
    output_path: Union[str, Path] = "fronteira_pareto.svg",
    *,
    show: bool = False,
) -> Path:
    if not solutions:
        raise ValueError("at least one evaluated solution is required")
    for solution in solutions:
        if len(solution.objectives) != 2:
            raise ValueError("each solution must have exactly two objectives")
        if any(not math.isfinite(value) for value in solution.objectives):
            raise ValueError("objective values must be finite")

    pareto_front = ordenacao_nao_dominada(solutions)[0]
    points = sorted(
        {solution.objectives for solution in pareto_front},
        key=lambda objectives: (objectives[0], objectives[1]),
    )
    x_values = [point[0] for point in points]
    y_values = [point[1] for point in points]

    width, height = 900, 600
    left, right, top, bottom = 105, 40, 85, 95
    plot_width = width - left - right
    plot_height = height - top - bottom

    x_min, x_max = _padded_bounds(min(x_values), max(x_values))
    y_min, y_max = _padded_bounds(min(y_values), max(y_values))

    def x_position(value: float) -> float:
        return left + (value - x_min) / (x_max - x_min) * plot_width

    def y_position(value: float) -> float:
        return top + (y_max - value) / (y_max - y_min) * plot_height

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}" role="img">',
        "<title>Fronteira aproximada de Pareto</title>",
        '<rect width="100%" height="100%" fill="white"/>',
        (
            f'<text x="{width / 2}" y="42" text-anchor="middle" '
            'font-family="sans-serif" font-size="22" font-weight="bold">'
            "Fronteira nao dominada encontrada</text>"
        ),
    ]

    for tick in range(6):
        x_value = x_min + (x_max - x_min) * tick / 5
        x_coord = x_position(x_value)
        elements.extend([
            (
                f'<line x1="{x_coord:.2f}" y1="{top}" x2="{x_coord:.2f}" '
                f'y2="{top + plot_height}" stroke="#e2e8f0"/>'
            ),
            (
                f'<text x="{x_coord:.2f}" y="{top + plot_height + 24}" '
                'text-anchor="middle" font-family="sans-serif" font-size="12">'
                f"{x_value:.2f}</text>"
            ),
        ])

        y_value = y_min + (y_max - y_min) * tick / 5
        y_coord = y_position(y_value)
        elements.extend([
            (
                f'<line x1="{left}" y1="{y_coord:.2f}" '
                f'x2="{left + plot_width}" y2="{y_coord:.2f}" '
                'stroke="#e2e8f0"/>'
            ),
            (
                f'<text x="{left - 12}" y="{y_coord + 4:.2f}" '
                'text-anchor="end" font-family="sans-serif" font-size="12">'
                f"{y_value:.2f}</text>"
            ),
        ])

    elements.append(
        f'<line x1="{left}" y1="{top + plot_height}" '
        f'x2="{left + plot_width}" y2="{top + plot_height}" '
        'stroke="#334155" stroke-width="1.5"/>'
    )
    elements.append(
        f'<line x1="{left}" y1="{top}" x2="{left}" '
        f'y2="{top + plot_height}" stroke="#334155" stroke-width="1.5"/>'
    )

    if len(points) > 1:
        polyline_points = " ".join(
            f"{x_position(x):.2f},{y_position(y):.2f}" for x, y in points
        )
        elements.append(
            f'<polyline points="{polyline_points}" fill="none" '
            'stroke="#2563eb" stroke-width="2.5"/>'
        )

    for cost, penalty in points:
        x_coord, y_coord = x_position(cost), y_position(penalty)
        elements.append(
            f'<circle cx="{x_coord:.2f}" cy="{y_coord:.2f}" r="6" '
            'fill="#dc2626" stroke="white" stroke-width="2">'
            f"<title>Custo: {cost:.4f}; Penalidade por atraso: {penalty:.4f}"
            "</title></circle>"
        )

    elements.extend([
        (
            f'<text x="{left + plot_width / 2:.2f}" y="{height - 28}" '
            'text-anchor="middle" font-family="sans-serif" font-size="15">'
            "Custo operacional (minimizar)</text>"
        ),
        (
            f'<text x="25" y="{top + plot_height / 2:.2f}" '
            f'transform="rotate(-90 25 {top + plot_height / 2:.2f})" '
            'text-anchor="middle" font-family="sans-serif" font-size="15">'
            "Penalidade por atraso (minimizar)</text>"
        ),
        (
            f'<text x="{left + plot_width}" y="{top + plot_height + 48}" '
            'text-anchor="end" font-family="sans-serif" font-size="11" '
            'fill="#475569">'
            f"{len(points)} solucao(oes) nao dominada(s)</text>"
        ),
        "</svg>",
    ])

    path = Path(output_path)
    path.write_text("\n".join(elements), encoding="utf-8")
    if show:
        webbrowser.open(path.resolve().as_uri())
    return path


def _padded_bounds(minimum: float, maximum: float) -> tuple[float, float]:
    if minimum == maximum:
        padding = max(abs(minimum) * 0.05, 1.0)
        return minimum - padding, maximum + padding
    padding = (maximum - minimum) * 0.05
    return minimum - padding, maximum + padding
