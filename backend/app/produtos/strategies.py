from abc import ABC, abstractmethod
from sqlalchemy.orm import Query

from .models import Produto


class OrdenacaoProdutoStrategy(ABC):
    """Interface Strategy: define o contrato para ordenar consultas de produtos."""

    @abstractmethod
    def ordenar(self, consulta: Query) -> Query:
        pass


class OrdenarPorNomeStrategy(OrdenacaoProdutoStrategy):
    def ordenar(self, consulta: Query) -> Query:
        return consulta.order_by(Produto.nome.asc())


class OrdenarPorMenorPrecoStrategy(OrdenacaoProdutoStrategy):
    def ordenar(self, consulta: Query) -> Query:
        return consulta.order_by(Produto.preco.asc(), Produto.nome.asc())


class OrdenarPorMaiorPrecoStrategy(OrdenacaoProdutoStrategy):
    def ordenar(self, consulta: Query) -> Query:
        return consulta.order_by(Produto.preco.desc(), Produto.nome.asc())


class OrdenarPorIdStrategy(OrdenacaoProdutoStrategy):
    def ordenar(self, consulta: Query) -> Query:
        return consulta.order_by(Produto.id.asc())


ESTRATEGIAS_ORDENACAO: dict[str, type[OrdenacaoProdutoStrategy]] = {
    "nome": OrdenarPorNomeStrategy,
    "menor_preco": OrdenarPorMenorPrecoStrategy,
    "maior_preco": OrdenarPorMaiorPrecoStrategy,
    "id": OrdenarPorIdStrategy,
}


def obter_estrategia_ordenacao(criterio: str | None) -> OrdenacaoProdutoStrategy:
    classe_estrategia = ESTRATEGIAS_ORDENACAO.get(criterio or "nome", OrdenarPorNomeStrategy)
    return classe_estrategia()