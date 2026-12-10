from typing import Literal
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..seguranca import get_current_user
from ..usuarios.models import Usuario

from .decorators import LoggingProdutoRepositoryDecorator
from .observers import produto_event_subject
from .repository import SqlAlchemyProdutoRepository
from .schemas import ProdutoAtualizar, ProdutoCriar, ProdutoPublico
from .service import ProdutoService
from .strategies import obter_estrategia_ordenacao

router = APIRouter(
    prefix="/produtos",
    tags=["Produtos"],
    dependencies=[Depends(get_current_user)],
)


def get_produto_service(db: Session = Depends(get_db)) -> ProdutoService:
    """Monta a cadeia de dependencias com o Repository envolvido pelo Decorator e o Subject do Observer."""
    repositorio_base = SqlAlchemyProdutoRepository(db)
    repositorio_decorado = LoggingProdutoRepositoryDecorator(repositorio_base)
    return ProdutoService(
        repository=repositorio_decorado,
        event_subject=produto_event_subject,
    )


@router.get("/", response_model=list[ProdutoPublico])
def listar(
    nome: str | None = None,
    em_estoque: bool | None = None,
    ordenar: Literal["nome", "menor_preco", "maior_preco", "id"] = "nome",
    usuario: Usuario = Depends(get_current_user),
    produto_service: ProdutoService = Depends(get_produto_service),
):
    estrategia = obter_estrategia_ordenacao(ordenar)
    return produto_service.listar(usuario, nome, em_estoque, estrategia)


@router.post("/", response_model=ProdutoPublico, status_code=201)
def criar(
    dados: ProdutoCriar,
    usuario: Usuario = Depends(get_current_user),
    produto_service: ProdutoService = Depends(get_produto_service),
):
    return produto_service.criar(usuario, dados.model_dump())


@router.get("/{produto_id}", response_model=ProdutoPublico)
def buscar(
    produto_id: int,
    usuario: Usuario = Depends(get_current_user),
    produto_service: ProdutoService = Depends(get_produto_service),
):
    return produto_service.buscar(usuario, produto_id)


@router.patch("/{produto_id}", response_model=ProdutoPublico)
def atualizar(
    produto_id: int,
    dados: ProdutoAtualizar,
    usuario: Usuario = Depends(get_current_user),
    produto_service: ProdutoService = Depends(get_produto_service),
):
    return produto_service.atualizar(
        usuario, produto_id, dados.model_dump(exclude_unset=True)
    )


@router.delete("/{produto_id}", status_code=204)
def apagar(
    produto_id: int,
    usuario: Usuario = Depends(get_current_user),
    produto_service: ProdutoService = Depends(get_produto_service),
):
    produto_service.apagar(usuario, produto_id)