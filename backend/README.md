## Padrões de Projeto (GoF)

- **Strategy** (`backend/app/produtos/strategies.py`): interface `OrdenacaoProdutoStrategy` e estratégias concretas (`OrdenarPorNomeStrategy`, `OrdenarPorMenorPrecoStrategy`, `OrdenarPorMaiorPrecoStrategy`, `OrdenarPorIdStrategy`) para variar a ordenação no `GET /produtos/?ordenar=...` sem condicionais espalhadas no repositório.

- **Decorator** (`backend/app/produtos/decorators.py` e `repository.py`): interface `ProdutoRepository`, implementação `SqlAlchemyProdutoRepository`, decorador base `ProdutoRepositoryDecorator` e `LoggingProdutoRepositoryDecorator`, que adiciona medição de tempo e log em todas as operações de banco sem alterar o repositório concreto.

- **Observer** (`backend/app/produtos/observers.py` e `service.py`): publicador `ProdutoEventSubject`, interface `ProdutoObserver` e observadores concretos (`AuditoriaProdutoObserver` e `MetricasProdutoObserver`) notificados pelo `ProdutoService` a cada criação, edição ou remoção de produto.