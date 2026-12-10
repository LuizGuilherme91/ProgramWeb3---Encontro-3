from .erros import (
    NomeJaCadastrado,
    ProdutoEmEstoque,
    ProdutoNaoEncontrado,
)
from .observers import EventoProduto, ProdutoEventSubject, produto_event_subject
from .repository import ProdutoRepository
from .strategies import OrdenacaoProdutoStrategy, OrdenarPorNomeStrategy


class ProdutoService:
    """Camada de regras de negocio que coordena Repository (Decorator), Strategy e Observer."""

    def __init__(
        self,
        repository: ProdutoRepository,
        event_subject: ProdutoEventSubject | None = None,
    ):
        self._repository = repository
        self._event_subject = event_subject or produto_event_subject

    def _emitir_evento(self, tipo: str, produto) -> None:
        evento = EventoProduto(
            tipo=tipo,
            produto_id=produto.id,
            nome=produto.nome,
            dono_id=produto.dono_id,
            em_estoque=produto.em_estoque,
        )
        self._event_subject.notificar(evento)

    def listar(
        self,
        usuario,
        nome: str | None = None,
        em_estoque: bool | None = None,
        estrategia: OrdenacaoProdutoStrategy | None = None,
    ):
        estrategia_ativa = estrategia or OrdenarPorNomeStrategy()
        return self._repository.listar(usuario.id, nome, em_estoque, estrategia_ativa)

    def buscar(self, usuario, produto_id: int):
        produto = self._repository.buscar(produto_id)
        if produto is None or produto.dono_id != usuario.id:
            raise ProdutoNaoEncontrado(f"Produto {produto_id} nao esta no seu catalogo")
        return produto

    def criar(self, usuario, dados: dict):
        if self._repository.buscar_por_nome(usuario.id, dados["nome"]):
            raise NomeJaCadastrado(f"Ja existe um produto chamado {dados['nome']}")
        produto = self._repository.criar({**dados, "dono_id": usuario.id})
        self._emitir_evento("produto_criado", produto)
        return produto

    def atualizar(self, usuario, produto_id: int, mudancas: dict):
        produto = self.buscar(usuario, produto_id)

        novo_nome = mudancas.get("nome")
        if novo_nome and novo_nome != produto.nome:
            if self._repository.buscar_por_nome(usuario.id, novo_nome):
                raise NomeJaCadastrado(f"Ja existe um produto chamado {novo_nome}")

        atualizado = self._repository.atualizar(produto, mudancas)
        self._emitir_evento("produto_atualizado", atualizado)
        return atualizado

    def apagar(self, usuario, produto_id: int):
        produto = self.buscar(usuario, produto_id)
        if produto.em_estoque:
            raise ProdutoEmEstoque(f"Produto {produto_id} ainda tem estoque")

        evento = EventoProduto(
            tipo="produto_apagado",
            produto_id=produto.id,
            nome=produto.nome,
            dono_id=produto.dono_id,
            em_estoque=produto.em_estoque,
        )
        self._repository.apagar(produto)
        self._event_subject.notificar(evento)