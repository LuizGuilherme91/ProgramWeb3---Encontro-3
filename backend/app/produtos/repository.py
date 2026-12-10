from abc import ABC, abstractmethod
from sqlalchemy.orm import Session

from .models import Produto
from .strategies import OrdenacaoProdutoStrategy, OrdenarPorNomeStrategy


class ProdutoRepository(ABC):
    """Interface Component do repositorio de produtos."""

    @abstractmethod
    def listar(
        self,
        dono_id: int,
        nome: str | None = None,
        em_estoque: bool | None = None,
        estrategia: OrdenacaoProdutoStrategy | None = None,
    ) -> list[Produto]:
        pass

    @abstractmethod
    def buscar(self, produto_id: int) -> Produto | None:
        pass

    @abstractmethod
    def criar(self, dados: dict) -> Produto:
        pass

    @abstractmethod
    def buscar_por_nome(self, dono_id: int, nome: str) -> Produto | None:
        pass

    @abstractmethod
    def atualizar(self, produto: Produto, mudancas: dict) -> Produto:
        pass

    @abstractmethod
    def apagar(self, produto: Produto) -> None:
        pass


class SqlAlchemyProdutoRepository(ProdutoRepository):
    """ConcreteComponent: implementacao real persistindo via SQLAlchemy."""

    def __init__(self, db: Session):
        self._db = db

    def listar(
        self,
        dono_id: int,
        nome: str | None = None,
        em_estoque: bool | None = None,
        estrategia: OrdenacaoProdutoStrategy | None = None,
    ) -> list[Produto]:
        consulta = self._db.query(Produto).filter(Produto.dono_id == dono_id)
        if nome:
            consulta = consulta.filter(Produto.nome.ilike(f"%{nome}%"))
        if em_estoque is not None:
            consulta = consulta.filter(Produto.em_estoque == em_estoque)

        estrategia_ativa = estrategia or OrdenarPorNomeStrategy()
        return estrategia_ativa.ordenar(consulta).all()

    def buscar(self, produto_id: int) -> Produto | None:
        return self._db.query(Produto).filter(Produto.id == produto_id).first()

    def criar(self, dados: dict) -> Produto:
        produto = Produto(**dados)
        self._db.add(produto)
        self._db.commit()
        self._db.refresh(produto)
        return produto

    def buscar_por_nome(self, dono_id: int, nome: str) -> Produto | None:
        return (
            self._db.query(Produto)
            .filter(Produto.dono_id == dono_id, Produto.nome == nome)
            .first()
        )

    def atualizar(self, produto: Produto, mudancas: dict) -> Produto:
        for campo, valor in mudancas.items():
            setattr(produto, campo, valor)
        self._db.commit()
        self._db.refresh(produto)
        return produto

    def apagar(self, produto: Produto) -> None:
        self._db.delete(produto)
        self._db.commit()