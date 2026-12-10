import logging
import time

from .models import Produto
from .repository import ProdutoRepository
from .strategies import OrdenacaoProdutoStrategy

logger = logging.getLogger("produtos.repository")


class ProdutoRepositoryDecorator(ProdutoRepository):
    """Base Decorator: envolve um ProdutoRepository e delega as operacoes."""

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
    """ConcreteDecorator: registra operacao e tempo de execucao sem alterar o repositorio."""

    def __init__(self, repository: ProdutoRepository):
        super().__init__(repository)
        self.registros: list[str] = []

    def _executar_com_log(self, operacao: str, acao):
        inicio = time.perf_counter()
        resultado = acao()
        duracao_ms = (time.perf_counter() - inicio) * 1000
        mensagem = f"[RepositoryDecorator] {operacao} concluida em {duracao_ms:.2f}ms"
        self.registros.append(mensagem)
        logger.info(mensagem)
        return resultado

    def listar(
        self,
        dono_id: int,
        nome: str | None = None,
        em_estoque: bool | None = None,
        estrategia: OrdenacaoProdutoStrategy | None = None,
    ) -> list[Produto]:
        return self._executar_com_log(
            "listar",
            lambda: super(LoggingProdutoRepositoryDecorator, self).listar(
                dono_id, nome, em_estoque, estrategia
            ),
        )

    def buscar(self, produto_id: int) -> Produto | None:
        return self._executar_com_log(
            f"buscar(id={produto_id})",
            lambda: super(LoggingProdutoRepositoryDecorator, self).buscar(produto_id),
        )

    def criar(self, dados: dict) -> Produto:
        return self._executar_com_log(
            f"criar(nome={dados.get('nome')})",
            lambda: super(LoggingProdutoRepositoryDecorator, self).criar(dados),
        )

    def buscar_por_nome(self, dono_id: int, nome: str) -> Produto | None:
        return self._executar_com_log(
            f"buscar_por_nome(nome={nome})",
            lambda: super(LoggingProdutoRepositoryDecorator, self).buscar_por_nome(dono_id, nome),
        )

    def atualizar(self, produto: Produto, mudancas: dict) -> Produto:
        return self._executar_com_log(
            f"atualizar(id={produto.id})",
            lambda: super(LoggingProdutoRepositoryDecorator, self).atualizar(produto, mudancas),
        )

    def apagar(self, produto: Produto) -> None:
        self._executar_com_log(
            f"apagar(id={produto.id})",
            lambda: super(LoggingProdutoRepositoryDecorator, self).apagar(produto),
        )