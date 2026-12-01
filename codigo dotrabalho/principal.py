import argparse
from pathlib import Path
from typing import Optional, Sequence

from dados import carregar_instancia_exemplo
from otimizacao import NSGA2
from visualizacao import gerar_fronteira_pareto


def criar_parser() -> argparse.ArgumentParser:
    project_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description=(
            "Executa o NSGA-II e gera o grafico da fronteira de Pareto "
            "do cenario de roteamento."
        )
    )
    parser.add_argument(
        "--population-size",
        type=int,
        default=30,
        help="quantidade de solucoes por geracao (padrao: 30)",
    )
    parser.add_argument(
        "--generations",
        type=int,
        default=50,
        help="numero de geracoes do algoritmo (padrao: 50)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="semente para reproduzir a execucao (padrao: 42)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=project_dir / "visualizacao" / "fronteira_pareto.svg",
        help="caminho do arquivo SVG de saida",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="abre o grafico no navegador apos salva-lo",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = criar_parser().parse_args(argv)
    instance = carregar_instancia_exemplo()
    algorithm = NSGA2(
        instance,
        population_size=args.population_size,
        generations=args.generations,
        seed=args.seed,
    )
    solutions = algorithm.executar()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    output_path = gerar_fronteira_pareto(solutions, args.output, show=args.show)
    objective_points = sorted(
        {solution.objectives for solution in solutions},
        key=lambda objectives: (objectives[0], objectives[1]),
    )

    print(f"Pontos nao dominados distintos: {len(objective_points)}")
    for index, (cost, time_penalty) in enumerate(objective_points, start=1):
        print(
            f"{index}. Custo operacional: {cost:.4f}; "
            f"penalidade de tempo (espera + atraso): {time_penalty:.4f}"
        )
    print(f"Grafico salvo em: {output_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
