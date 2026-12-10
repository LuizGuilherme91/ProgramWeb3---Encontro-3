## Sistema no ar (Render)

- **Aplicação (Flutter Web):** https://produtos-app-tcr4.onrender.com
- **API / Documentação Swagger:** https://produtos-api-fzib.onrender.com/docs

## Padrões de Projeto (GoF)

Os três padrões foram implementados no módulo `backend/app/produtos/` com refatoração da camada de serviço para a classe `ProdutoService` (`service.py`) e cobertura dedicada em `backend/tests/test_padroes.py`:

1. **Strategy (`strategies.py` e `erros.py`):**
   - Contrato abstrato `OrdenacaoProdutoStrategy` e estratégias concretas (`OrdenarPorNomeStrategy`, `OrdenarPorMenorPrecoStrategy`, `OrdenarPorMaiorPrecoStrategy`, `OrdenarPorIdStrategy`).
   - Dicionário `ESTRATEGIAS_ORDENACAO` e função `obter_estrategia_ordenacao()` usada no `GET /produtos/?ordenar=...`, lançando `OrdenacaoDesconhecida` (HTTP 422) para critérios inválidos sem condicionais no serviço ou no repositório.

2. **Decorator (`decorators.py` e `repository.py`):**
   - Contrato `ProdutoRepository`, implementação concreta `SqlAlchemyProdutoRepository`, decorador base `ProdutoRepositoryDecorator` e dois decoradores empilháveis (`LoggingProdutoRepositoryDecorator` e `TempoExecucaoProdutoRepositoryDecorator`).
   - Aplicados na montagem em `controller.py` sem alterar o código do repositório original.
   
3. **Observer (`eventos.py`, `observers.py` e `controller.py`):**
   - Publicador `ProdutoEventSubject` (isolado em `eventos.py`, sem importar nenhum observador concreto), contrato `ProdutoObserver` e dois observadores concretos (`AuditoriaProdutoObserver` e `MetricasProdutoObserver`) inscritos na montagem (`controller.py`) e notificados pelo `ProdutoService` em criação, atualização e exclusão de produtos.