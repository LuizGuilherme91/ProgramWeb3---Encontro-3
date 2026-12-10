from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
import logging

logger = logging.getLogger("produtos.observers")


@dataclass(frozen=True)
class EventoProduto:
    tipo: str
    produto_id: int
    nome: str
    dono_id: int | None
    em_estoque: bool
    ocorrido_em: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class ProdutoObserver(ABC):
    """Interface Observer: reage a mudancas de estado no catalogo de produtos."""

    @abstractmethod
    def atualizar(self, evento: EventoProduto) -> None:
        pass


class ProdutoEventSubject:
    """Subject (Publicador): gerencia inscritos e notifica eventos de produto."""

    def __init__(self):
        self._observers: list[ProdutoObserver] = []

    def inscrever(self, observer: ProdutoObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def desinscrever(self, observer: ProdutoObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notificar(self, evento: EventoProduto) -> None:
        for observer in list(self._observers):
            observer.atualizar(evento)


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


# Instancias padrao conectadas ao Subject da aplicacao
auditoria_observer = AuditoriaProdutoObserver()
metricas_observer = MetricasProdutoObserver()

produto_event_subject = ProdutoEventSubject()
produto_event_subject.inscrever(auditoria_observer)
produto_event_subject.inscrever(metricas_observer)