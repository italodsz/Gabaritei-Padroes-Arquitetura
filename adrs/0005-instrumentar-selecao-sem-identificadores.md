# ADR 0005: instrumentar seleção por Decorator com logs JSON sem identificadores

**Status:** proposto

**Contexto:** A operação de recomendação pode retornar listas vazias, lançar erro de referência ausente ou degradar em tempo de execução. Precisamos tornar esses eventos observáveis sem poluir a regra de seleção com código de logging nem expor identificadores de estudantes, questões consultadas ou histórico de exclusões nos logs.

**Decisão:** Envolver `SelecionarSugestoes` com o Decorator `SugestoesObservadas`, conectado em `Acervo.__init__`, emitindo registros JSON estruturados (`operacao`, `estado`, `quantidade`, `duracao_ms`) no logger `uvicorn.error` dentro de um bloco `try/finally`.

**Alternativas consideradas:**

- Inserir chamadas de `logging` diretamente dentro de `SelecionarSugestoes.recomendar`: descartada por misturar responsabilidade transversal com regra de domínio (violação de SRP) e quebrar o isolamento verificado pelo teste AST.
- Adotar pilha externa completa de observabilidade (OpenTelemetry Collector + Prometheus + Grafana): descartada neste estágio pelo custo de infraestrutura e configuração desproporcional a um monólito de execução local.

**Consequências:**

- Positivas: observabilidade estruturada ativa em todas as chamadas reais de recomendação, preservação garantida de exceções e ausência verificada de dados pessoais no log.
- Negativas: emissão síncrona sem correlação por `request_id` nem exportação automática de métricas ou traces distribuídos.

**PR de implementação:** <!-- PR4 -->[PR #4](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/4)<!-- /PR4 -->
