# Otimizacao multiobjetivo de rotas

Implementacao didatica em Python de um exemplo simplificado inspirado no artigo
**"Bi-Objective Optimization for Vehicle Routing Problems with a Mixed Fleet
of Conventional and Electric Vehicles and Soft Time Windows"**, de Zhao et al.
(2021), publicado no *Journal of Advanced Transportation*.

Artigo: [https://doi.org/10.1155/2021/9086229](https://doi.org/10.1155/2021/9086229)

O exemplo usa o NSGA-II para encontrar rotas nao dominadas considerando dois
objetivos de minimizacao:

1. **Custo operacional:** custo fixo dos veiculos utilizados mais custo por
   distancia percorrida.
2. **Penalidade de tempo:** soma da penalidade por espera antecipada e da
   penalidade por atraso, calculadas a partir do horario de chegada de cada
   veiculo, conforme a estrutura da Equacao (5) do artigo.

Esta implementacao e uma simplificacao academica, nao uma reproducao integral
do modelo do artigo. O tempo de deslocamento e igual a distancia euclidiana.
O objetivo de tempo inclui espera antecipada e atraso, com parametros separados.
O custo operacional continua simplificado: custo fixo mais custo constante por
distancia. Nao sao modelados consumo energetico dependente da carga, custo de
recarga, emissoes/imposto de carbono ou insercao de estacoes de recarga. A
autonomia eletrica e verificada pela distancia total da rota, sem recargas.

## Correspondencia com o artigo e simplificacoes

| Elemento | Artigo de Zhao et al. (2021) | Implementacao |
|---|---|---|
| Objetivo 1 | Custo fixo, energia dependente da carga, recarga e carbono | Custo fixo + custo constante por distancia |
| Objetivo 2 | Penalidade por espera antecipada + atraso (Equacao 5) | Ambos calculados a partir da chegada; parametros separados |
| Frota | Veiculos convencionais e eletricos | Um veiculo de cada tipo no exemplo |
| Capacidade | Restricao de carga | Soma das demandas por rota |
| Bateria | Estado de carga e recargas em estacoes | Autonomia total da rota, sem recarga |
| NSGA-II | Codificacao da frota e da ordem dos clientes | Permutacao de clientes e decodificacao heuristica |

Os parametros numericos e as coordenadas do JSON constituem um cenario didatico
artificial; nao sao resultados nem dados de benchmark reproduzidos do artigo.

## Requisitos

- Python 3.9 ou superior.
- Nenhuma biblioteca externa: o algoritmo, os testes e o grafico SVG usam a
  biblioteca padrao do Python.

## Executar

Na pasta raiz do projeto:

```powershell
python principal.py
```

O programa carrega `dados/instancia_exemplo.json`, executa o NSGA-II, mostra os
pontos nao dominados distintos e grava o grafico em
`visualizacao/fronteira_pareto.svg`.

Para abrir o SVG no navegador:

```powershell
python principal.py --show
```

Opcoes disponiveis:

```text
--population-size N   tamanho da populacao (padrao: 30)
--generations N       numero de geracoes (padrao: 50)
--seed N              semente aleatoria (padrao: 42)
--output CAMINHO      caminho do SVG de saida
--show                abre o SVG no navegador
```

Por exemplo, para uma execucao curta e reproduzivel:

```powershell
python principal.py --population-size 12 --generations 10 --seed 7 --show
```

Para executar a demonstracao visual diretamente:

```powershell
python visualizacao\demonstracao.py
```

Para recriar o desenho da instancia:

```powershell
python visualizacao\diagrama_instancia.py
```

O grafico apresenta custo operacional no eixo horizontal e penalidade de
tempo (espera + atraso) no eixo vertical. Cada eixo indica que o objetivo correspondente deve
ser minimizado; os pontos mostram as solucoes nao dominadas encontradas pelo
algoritmo, nao uma garantia de que toda a fronteira global foi encontrada.

## Testes

Execute os testes de modelos, carregamento de dados, operadores, NSGA-II e
visualizacao com:

```powershell
python -m unittest discover -s testes -v
```

## Estrutura

```text
dados/
  instancia_exemplo.json   Cenario de clientes, deposito e frota
  carregador.py            Leitura do cenario JSON para os modelos
modelos/                    Modelos de cliente, deposito, veiculo e instancia
otimizacao/              Solucao, avaliacao e componentes do NSGA-II
testes/                    Testes automatizados do projeto
visualizacao/
  fronteira_pareto.py      Geracao do grafico SVG
  fronteira_pareto.svg     Grafico do cenario de exemplo
  diagrama_instancia.py    Desenho da instancia implementada
  instancia_implementada.svg
  demonstracao.py          Execucao demonstrativa da visualizacao
principal.py               Ponto de entrada da aplicacao
```
