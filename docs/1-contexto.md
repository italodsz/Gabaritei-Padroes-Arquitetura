# 1. Contexto

O **Gabaritei** é uma plataforma web de estudos para o ENEM voltada a estudantes que desejam praticar questões oficiais de forma direcionada e acompanhar sua evolução por área de conhecimento. Em vez de um cadastro simples (CRUD), o sistema combina um acervo curado de 2.657 questões oficiais ativas, um catálogo semântico pré-calculado (`titulo_area`), estimação contínua de proficiência via Teoria de Resposta ao Item (modelo logístico de 3 parâmetros — TRI 3PL), simulados cronometrados, histórico de respostas e painel de diagnóstico para desenvolvedores.

## Escopo

- **O que entra:** aplicação web completa (front-end HTML/CSS/JS + back-end FastAPI/SQLite), refatoração arquitetural do núcleo de seleção e ordenação de recomendações, observabilidade estruturada sem dados pessoais, padronização automatizada (Ruff, ESLint e Prettier), suíte de testes de equivalência/contrato/dependências, ADRs e diagramas C4/Mermaid.
- **O que fica fora:** novo treinamento ou ajuste de pesos do modelo de embeddings/TRI, alteração do dataset oficial congelado, coleta de dados de alunos reais em produção e infraestruturas distribuídas (broker de mensagens, cluster Kubernetes ou banco externo).

## O que já existia no Projeto Integrador e o que mudou nesta disciplina

O sistema parte diretamente da branch `main` do **Projeto Integrador VI** ([commit `51ea4e2e21`](https://github.com/italodsz/Gabaritei---PI-VI/tree/51ea4e2e21adfa82c8bdedeb578e712f0049a51c), preservado nos primeiros 55 commits deste repositório), que já trazia a interface web, a API FastAPI, autenticação com SQLite, as fórmulas TRI (`backend/tri.py`), o catálogo `titulo_area` e as telas de prática/simulado.

Para a disciplina de **Padrões e Arquitetura de Software**, aplicamos uma camada explícita de arquitetura, SOLID, Clean Code, GoF e observabilidade, entregue em seis pull requests encadeados, cada um dedicado a uma mudan?a:

| Mudança feita para a disciplina | Pull Request |
|---|---|
| Padronização mecânica Python/JS, Ruff, ESLint (45 regras), Prettier, template de PR e CI no GitHub Actions | <!-- PR1 -->[PR #1](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/1)<!-- /PR1 --> |
| Extração do caso de uso `SelecionarSugestoes`, portas estreitas (`Protocol`), `AdaptadorAcervo` (Adapter) e testes de equivalência/AST | <!-- PR2 -->[PR #2](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/2)<!-- /PR2 --> |
| Separação da ordenação por catálogo vs TRI com `Ordenacao`, `OrdemCatalogo` e `OrdemTRI` (Strategy) | <!-- PR3 -->[PR #3](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/3)<!-- /PR3 --> |
| Observabilidade transversal com logs JSON estruturados sem identificadores via `SugestoesObservadas` (Decorator) | <!-- PR4 -->[PR #4](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/4)<!-- /PR4 --> |
| Cinco registros de decisão arquitetural (`adrs/0001..0005`) e oito diagramas C4/Mermaid (`diagrams/`) | <!-- PR5 -->[PR #6](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/6)<!-- /PR5 --> |
| Documentação completa (`docs/1..8`), atualização do `README.md` e vinculação de permalinks por SHA | <!-- PR6 -->[PR #5](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/5)<!-- /PR6 --> |
