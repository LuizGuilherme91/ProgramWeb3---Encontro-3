import logging
import time

from .models import Produto
from .repository import ProdutoRepository
from .strategies import OrdenacaoProdutoStrategy

logger = logging.getLogger("produtos.repository")


class ProdutoRepositoryDecorator(ProdutoRepository):
    """Base Decorator: guarda o repositorio original e repassa todas as chamadas."""

    def __init__(self, repository: ProdutoRepository):
        self._repository = repository

    def listar(
        self,
        dono_id: int,
        nome: str | None = None,
        em_estoque: bool | None = None,
        estrategia: OrdenacaoProdutoStrategy | None = None,
    ) -> list[Produto]:
        return self._repository.listar(dono_id, nome, em_estoque, estrategia)

    def buscar(self, produto_id: int) -> Produto | None:
        return self._repository.buscar(produto_id)

    def criar(self, dados: dict) -> Produto:
        return self._repository.criar(dados)

    def buscar_por_nome(self, dono_id: int, nome: str) -> Produto | None:
        return self._repository.buscar_por_nome(dono_id, nome)

    def atualizar(self, produto: Produto, mudancas: dict) -> Produto:
        return self._repository.atualizar(produto, mudancas)

    def apagar(self, produto: Produto) -> None:
        self._repository.apagar(produto)


class LoggingProdutoRepositoryDecorator(ProdutoRepositoryDecorator):
    """ConcreteDecorator 1: registra cada operacao feita no repositorio."""

    def __init__(self, repository: ProdutoRepository):
        super().__init__(repository)
        self.registros: list[str] = []

    def _registrar(self, operacao: str) -> None:
        mensagem = f"[LoggingDecorator] {operacao}"
        self.registros.append(mensagem)
        logger.info(mensagem)

    def listar(
        self,
        dono_id: int,
        nome: str | None = None,
        em_estoque: bool | None = None,
        estrategia: OrdenacaoProdutoStrategy | None = None,
    ) -> list[Produto]:
        self._registrar(f"listar(dono_id={dono_id})")
        return self._repository.listar(dono_id, nome, em_estoque, estrategia)

    def buscar(self, produto_id: int) -> Produto | None:
        self._registrar(f"buscar(id={produto_id})")
        return self._repository.buscar(produto_id)

    def criar(self, dados: dict) -> Produto:
        self._registrar(f"criar(nome={dados.get('nome')})")
        return self._repository.criar(dados)

    def buscar_por_nome(self, dono_id: int, nome: str) -> Produto | None:
        self._registrar(f"buscar_por_nome(nome={nome})")
        return self._repository.buscar_por_nome(dono_id, nome)

    def atualizar(self, produto: Produto, mudancas: dict) -> Produto:
        self._registrar(f"atualizar(id={produto.id})")
        return self._repository.atualizar(produto, mudancas)

    def apagar(self, produto: Produto) -> None:
        self._registrar(f"apagar(id={produto.id})")
        self._repository.apagar(produto)


class TempoExecucaoProdutoRepositoryDecorator(ProdutoRepositoryDecorator):
    """ConcreteDecorator 2: mede o tempo de execucao em ms de cada operacao."""

    def __init__(self, repository: ProdutoRepository):
        super().__init__(repository)
        self.tempos_ms: list[tuple[str, float]] = []

    def _medir(self, operacao: str, acao):
        inicio = time.perf_counter()
        resultado = acao()
        duracao_ms = (time.perf_counter() - inicio) * 1000
        self.tempos_ms.append((operacao, duracao_ms))
        logger.info("[TempoDecorator] %s levou %.2fms", operacao, duracao_ms)
        return resultado

    def listar(
        self,
        dono_id: int,
        nome: str | None = None,
        em_estoque: bool | None = None,
        estrategia: OrdenacaoProdutoStrategy | None = None,
    ) -> list[Produto]:
        return self._medir(
            "listar",
            lambda: self._repository.listar(dono_id, nome, em_estoque, estrategia),
        )

    def buscar(self, produto_id: int) -> Produto | None:
        return self._medir("buscar", lambda: self._repository.buscar(produto_id))

    def criar(self, dados: dict) -> Produto:
        return self._medir("criar", lambda: self._repository.criar(dados))

    def buscar_por_nome(self, dono_id: int, nome: str) -> Produto | None:
        return self._medir(
            "buscar_por_nome",
            lambda: self._repository.buscar_por_nome(dono_id, nome),
        )

    def atualizar(self, produto: Produto, mudancas: dict) -> Produto:
        return self._medir(
            "atualizar",
            lambda: self._repository.atualizar(produto, mudancas),
        )

    def apagar(self, produto: Produto) -> None:
        self._medir("apagar", lambda: self._repository.apagar(produto))