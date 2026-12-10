from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class EventoProduto:
    tipo: str
    produto_id: int
    nome: str
    dono_id: int | None
    em_estoque: bool
    ocorrido_em: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class ProdutoEventSubject:
    """Subject (quem anuncia): guarda inscritos e notifica sem conhecer nenhum tipo concreto."""

    def __init__(self):
        self._observers = []

    def inscrever(self, observer) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def desinscrever(self, observer) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notificar(self, evento: EventoProduto) -> None:
        for observer in list(self._observers):
            observer.atualizar(evento)