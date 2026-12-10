from abc import ABC, abstractmethod
from sqlalchemy.orm import Query

from .erros import OrdenacaoDesconhecida
from .models import Produto


class OrdenacaoProdutoStrategy(ABC):
    """O contrato: toda estrategia de ordenacao responde a este metodo."""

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


# Unico lugar do sistema que sabe quais criterios de ordenacao existem.
ESTRATEGIAS_ORDENACAO: dict[str, OrdenacaoProdutoStrategy] = {
    "nome": OrdenarPorNomeStrategy(),
    "menor_preco": OrdenarPorMenorPrecoStrategy(),
    "maior_preco": OrdenarPorMaiorPrecoStrategy(),
    "id": OrdenarPorIdStrategy(),
}


def obter_estrategia_ordenacao(criterio: str) -> OrdenacaoProdutoStrategy:
    """Troca o nome do criterio pela estrategia dele. A escolha acontece so aqui."""
    if criterio not in ESTRATEGIAS_ORDENACAO:
        aceitos = ", ".join(ESTRATEGIAS_ORDENACAO)
        raise OrdenacaoDesconhecida(
            f"Ordenacao desconhecida: {criterio!r} (aceitas: {aceitos})"
        )
    return ESTRATEGIAS_ORDENACAO[criterio]