"""Avaliacao dos objetivos para rotas com janelas de tempo flexiveis."""

from math import hypot

from modelos.instancia_problema import InstanciaProblema
from otimizacao.solucao import Rota, Solucao


class Avaliador:
    """Calcula o custo operacional e a penalidade de tempo das rotas."""

    def __init__(self, instancia: InstanciaProblema) -> None:
        self.instancia = instancia
        self._clientes_por_id = {
            cliente.customer_id: cliente for cliente in instancia.clientes
        }
        self._veiculos_por_id = {
            veiculo.veiculo_id: veiculo for veiculo in instancia.veiculos
        }

    def avaliar(self, solucao: Solucao) -> Solucao:
        """Valida uma solucao viavel e registra seus dois objetivos."""
        if not solucao.routes:
            raise ValueError("uma solucao deve conter pelo menos uma rota")

        ids_clientes_visitados = []
        ids_veiculos_utilizados = set()
        custo_operacional = 0.0
        penalidade_tempo = 0.0
        deposito = self.instancia.deposito

        for rota in solucao.routes:
            if not isinstance(rota, Rota):
                raise TypeError("as rotas da solucao devem ser objetos Rota")
            if rota.vehicle_id not in self._veiculos_por_id:
                raise ValueError(
                    f"identificador de veiculo desconhecido: {rota.vehicle_id}"
                )
            if rota.vehicle_id in ids_veiculos_utilizados:
                raise ValueError("um veiculo nao pode atender mais de uma rota")
            ids_veiculos_utilizados.add(rota.vehicle_id)

            veiculo = self._veiculos_por_id[rota.vehicle_id]
            try:
                clientes = [
                    self._clientes_por_id[identificador_cliente]
                    for identificador_cliente in rota.customer_ids
                ]
            except KeyError as erro:
                raise ValueError(
                    f"identificador de cliente desconhecido: {erro.args[0]}"
                ) from erro
            ids_clientes_visitados.extend(rota.customer_ids)

            demanda = sum(cliente.demand for cliente in clientes)
            if demanda > veiculo.capacidade:
                raise ValueError(
                    f"a rota do veiculo {veiculo.veiculo_id} excede sua capacidade"
                )

            distancia_rota = 0.0
            coordenada_x_atual, coordenada_y_atual = deposito.x, deposito.y
            tempo_atual = 0.0
            for cliente in clientes:
                distancia_trecho = hypot(
                    cliente.x - coordenada_x_atual,
                    cliente.y - coordenada_y_atual,
                )
                distancia_rota += distancia_trecho
                horario_chegada = tempo_atual + distancia_trecho

                tempo_espera = max(0.0, cliente.ready_time - horario_chegada)
                tempo_atraso = max(0.0, horario_chegada - cliente.due_time)
                penalidade_tempo += (
                    self.instancia.penalidade_espera_por_unidade * tempo_espera
                    + self.instancia.penalidade_atraso_por_unidade * tempo_atraso
                )

                inicio_atendimento = max(
                    horario_chegada,
                    cliente.ready_time,
                )
                tempo_atual = inicio_atendimento + cliente.service_time
                coordenada_x_atual, coordenada_y_atual = cliente.x, cliente.y

            distancia_rota += hypot(
                deposito.x - coordenada_x_atual,
                deposito.y - coordenada_y_atual,
            )
            if (
                veiculo.autonomia_maxima is not None
                and distancia_rota > veiculo.autonomia_maxima
            ):
                raise ValueError(
                    f"a rota do veiculo {veiculo.veiculo_id} excede sua autonomia maxima"
                )

            custo_operacional += (
                veiculo.custo_fixo
                + distancia_rota * veiculo.custo_por_distancia
            )

        ids_clientes_esperados = set(self._clientes_por_id)
        if (
            len(ids_clientes_visitados) != len(ids_clientes_esperados)
            or set(ids_clientes_visitados) != ids_clientes_esperados
        ):
            raise ValueError("cada cliente deve ser visitado exatamente uma vez")

        solucao.objectives = (custo_operacional, penalidade_tempo)
        return solucao
