from abc import ABC, abstractmethod
import logging

from .eventos import EventoProduto

logger = logging.getLogger("produtos.observers")


class ProdutoObserver(ABC):
    """Contrato Observer: todo interessado implementa atualizar(evento)."""

    @abstractmethod
    def atualizar(self, evento: EventoProduto) -> None:
        pass


class AuditoriaProdutoObserver(ProdutoObserver):
    """ConcreteObserver 1: mantem trilha de auditoria das alteracoes."""

    def __init__(self):
        self.historico: list[EventoProduto] = []

    def atualizar(self, evento: EventoProduto) -> None:
        self.historico.append(evento)
        logger.info(
            "[AuditoriaObserver] evento=%s produto_id=%s nome=%s dono_id=%s",
            evento.tipo,
            evento.produto_id,
            evento.nome,
            evento.dono_id,
        )


class MetricasProdutoObserver(ProdutoObserver):
    """ConcreteObserver 2: contabiliza eventos por tipo de operacao."""

    def __init__(self):
        self.contadores: dict[str, int] = {
            "produto_criado": 0,
            "produto_atualizado": 0,
            "produto_apagado": 0,
        }

    def atualizar(self, evento: EventoProduto) -> None:
        self.contadores[evento.tipo] = self.contadores.get(evento.tipo, 0) + 1