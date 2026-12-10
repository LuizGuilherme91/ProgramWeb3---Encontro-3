from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..seguranca import get_current_user
from ..usuarios.models import Usuario

from .decorators import (
    LoggingProdutoRepositoryDecorator,
    TempoExecucaoProdutoRepositoryDecorator,
)
from .eventos import ProdutoEventSubject
from .observers import AuditoriaProdutoObserver, MetricasProdutoObserver
from .repository import SqlAlchemyProdutoRepository
from .schemas import ProdutoAtualizar, ProdutoCriar, ProdutoPublico
from .service import ProdutoService

router = APIRouter(
    prefix="/produtos",
    tags=["Produtos"],
    dependencies=[Depends(get_current_user)],
)

# Montagem do Observer: inscreve os interessados no publicador de eventos.
auditoria_observer = AuditoriaProdutoObserver()
metricas_observer = MetricasProdutoObserver()

produto_event_subject = ProdutoEventSubject()
produto_event_subject.inscrever(auditoria_observer)
produto_event_subject.inscrever(metricas_observer)


def get_produto_service(db: Session = Depends(get_db)) -> ProdutoService:
    """Monta a cadeia com Decorators empilhados sobre o Repository e o Subject do Observer."""
    repositorio_base = SqlAlchemyProdutoRepository(db)
    repositorio_com_tempo = TempoExecucaoProdutoRepositoryDecorator(repositorio_base)
    repositorio_decorado = LoggingProdutoRepositoryDecorator(repositorio_com_tempo)
    return ProdutoService(
        repository=repositorio_decorado,
        event_subject=produto_event_subject,
    )


@router.get("/", response_model=list[ProdutoPublico])
def listar(
    nome: str | None = None,
    em_estoque: bool | None = None,
    ordenar: str = "nome",
    usuario: Usuario = Depends(get_current_user),
    produto_service: ProdutoService = Depends(get_produto_service),
):
    return produto_service.listar(usuario, nome, em_estoque, ordenar)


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