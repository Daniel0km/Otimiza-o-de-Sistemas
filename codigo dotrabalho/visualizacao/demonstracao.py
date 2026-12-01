import sys
from pathlib import Path

if __package__ in (None, ""):
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

from dados import carregar_instancia_exemplo
from modelos.instancia_problema import InstanciaProblema
from otimizacao import NSGA2
from visualizacao.fronteira_pareto import gerar_fronteira_pareto


def criar_instancia_demonstrativa() -> InstanciaProblema:
    return carregar_instancia_exemplo()


def main() -> None:
    algorithm = NSGA2(
        criar_instancia_demonstrativa(),
        population_size=30,
        generations=50,
        seed=42,
    )
    pareto_solutions = algorithm.executar()
    output_path = gerar_fronteira_pareto(
        pareto_solutions,
        Path(__file__).with_name("fronteira_pareto.svg"),
        show=True,
    )
    print(f"Grafico salvo em: {output_path.resolve()}")
    print(f"Solucoes nao dominadas: {len(pareto_solutions)}")


if __name__ == "__main__":
    main()
