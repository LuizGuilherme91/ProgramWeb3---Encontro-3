"""Testes dedicados aos 3 padroes GoF: Strategy, Decorator e Observer."""

import pytest

from app.produtos.controller import auditoria_observer, metricas_observer
from app.produtos.decorators import (
    LoggingProdutoRepositoryDecorator,
    ProdutoRepositoryDecorator,
    TempoExecucaoProdutoRepositoryDecorator,
)
from app.produtos.erros import OrdenacaoDesconhecida
from app.produtos.eventos import EventoProduto, ProdutoEventSubject
from app.produtos.observers import AuditoriaProdutoObserver, MetricasProdutoObserver
from app.produtos.repository import ProdutoRepository
from app.produtos.strategies import (
    OrdenacaoProdutoStrategy,
    OrdenarPorMaiorPrecoStrategy,
    OrdenarPorMenorPrecoStrategy,
    obter_estrategia_ordenacao,
)
from tests.test_produtos import entrar


# --- 1. STRATEGY ---

def test_strategy_ordenacao_por_preco_e_nome_na_api(cliente):
    ana = entrar(cliente, "strategy@ifg.edu.br")
    cliente.post("/produtos/", json={"nome": "Mouse", "preco": 150.0}, headers=ana)
    cliente.post("/produtos/", json={"nome": "Cadeira", "preco": 900.0}, headers=ana)
    cliente.post("/produtos/", json={"nome": "Teclado", "preco": 300.0}, headers=ana)

    por_menor = cliente.get("/produtos/", params={"ordenar": "menor_preco"}, headers=ana).json()
    por_maior = cliente.get("/produtos/", params={"ordenar": "maior_preco"}, headers=ana).json()
    por_nome = cliente.get("/produtos/", params={"ordenar": "nome"}, headers=ana).json()

    assert [p["nome"] for p in por_menor] == ["Mouse", "Teclado", "Cadeira"]
    assert [p["nome"] for p in por_maior] == ["Cadeira", "Teclado", "Mouse"]
    assert [p["nome"] for p in por_nome] == ["Cadeira", "Mouse", "Teclado"]


def test_strategy_instancias_implementam_interface_abstrata():
    assert isinstance(obter_estrategia_ordenacao("nome"), OrdenacaoProdutoStrategy)
    assert isinstance(obter_estrategia_ordenacao("menor_preco"), OrdenarPorMenorPrecoStrategy)
    assert isinstance(obter_estrategia_ordenacao("maior_preco"), OrdenarPorMaiorPrecoStrategy)

    with pytest.raises(OrdenacaoDesconhecida):
        obter_estrategia_ordenacao("invalido")


def test_strategy_criterio_desconhecido_devolve_422(cliente):
    ana = entrar(cliente, "strategy422@ifg.edu.br")

    resposta = cliente.get("/produtos/", params={"ordenar": "invalido"}, headers=ana)

    assert resposta.status_code == 422
    assert "aceitas" in resposta.json()["detail"]


# --- 2. DECORATOR ---

class _FakeProdutoRepository(ProdutoRepository):
    def __init__(self):
        self.chamadas = []

    def listar(self, dono_id, nome=None, em_estoque=None, estrategia=None):
        self.chamadas.append("listar")
        return []

    def buscar(self, produto_id):
        self.chamadas.append("buscar")
        return {"id": produto_id}

    def criar(self, dados):
        self.chamadas.append("criar")
        return dados

    def buscar_por_nome(self, dono_id, nome):
        self.chamadas.append("buscar_por_nome")
        return None

    def atualizar(self, produto, mudancas):
        self.chamadas.append("atualizar")
        return produto

    def apagar(self, produto):
        self.chamadas.append("apagar")


def test_decorator_delega_preserva_retorno_e_registra_logs():
    fake = _FakeProdutoRepository()
    decorado = LoggingProdutoRepositoryDecorator(fake)

    assert isinstance(decorado, ProdutoRepository)
    assert isinstance(decorado, ProdutoRepositoryDecorator)

    encontrado = decorado.buscar(7)
    criado = decorado.criar({"nome": "Monitor", "preco": 1200.0})

    assert encontrado == {"id": 7}
    assert criado == {"nome": "Monitor", "preco": 1200.0}
    assert fake.chamadas == ["buscar", "criar"]
    assert "buscar(id=7)" in decorado.registros[0]
    assert "criar(nome=Monitor)" in decorado.registros[1]


def test_decorator_empilhado_combina_log_e_tempo_de_execucao():
    fake = _FakeProdutoRepository()
    com_tempo = TempoExecucaoProdutoRepositoryDecorator(fake)
    empilhado = LoggingProdutoRepositoryDecorator(com_tempo)

    resposta = empilhado.buscar(42)

    assert resposta == {"id": 42}
    assert fake.chamadas == ["buscar"]
    assert len(empilhado.registros) == 1
    assert len(com_tempo.tempos_ms) == 1
    assert com_tempo.tempos_ms[0][0] == "buscar"
    assert com_tempo.tempos_ms[0][1] >= 0


# --- 3. OBSERVER ---

def test_observer_subject_notifica_multiplos_inscritos_e_respeita_desinscricao():
    subject = ProdutoEventSubject()
    auditoria = AuditoriaProdutoObserver()
    metricas = MetricasProdutoObserver()

    subject.inscrever(auditoria)
    subject.inscrever(metricas)

    evento_1 = EventoProduto("produto_criado", 1, "Cadeira", 10, True)
    subject.notificar(evento_1)

    assert len(auditoria.historico) == 1
    assert metricas.contadores["produto_criado"] == 1

    subject.desinscrever(metricas)
    evento_2 = EventoProduto("produto_atualizado", 1, "Cadeira Pro", 10, True)
    subject.notificar(evento_2)

    assert len(auditoria.historico) == 2
    assert metricas.contadores["produto_atualizado"] == 0


def test_observer_integrado_aos_endpoints_da_api(cliente):
    ana = entrar(cliente, "observer@ifg.edu.br")
    criados_antes = metricas_observer.contadores["produto_criado"]
    atualizados_antes = metricas_observer.contadores["produto_atualizado"]
    apagados_antes = metricas_observer.contadores["produto_apagado"]
    historico_antes = len(auditoria_observer.historico)

    criado = cliente.post(
        "/produtos/",
        json={"nome": "Headset", "preco": 250.0, "em_estoque": True},
        headers=ana,
    ).json()
    cliente.patch(
        f"/produtos/{criado['id']}",
        json={"em_estoque": False},
        headers=ana,
    )
    cliente.delete(f"/produtos/{criado['id']}", headers=ana)

    assert metricas_observer.contadores["produto_criado"] == criados_antes + 1
    assert metricas_observer.contadores["produto_atualizado"] == atualizados_antes + 1
    assert metricas_observer.contadores["produto_apagado"] == apagados_antes + 1
    assert len(auditoria_observer.historico) == historico_antes + 3