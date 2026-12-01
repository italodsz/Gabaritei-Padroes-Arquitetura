# ADR 0001: manter monólito FastAPI em camadas e isolar o núcleo de seleção

**Status:** proposto

**Contexto:** O Gabaritei herdado do Projeto Integrador VI já possui front-end, API FastAPI, autenticação, SQLite e acervo integrados no mesmo repositório. A equipe é única, o prazo é acadêmico e não há demanda de escala independente por módulo nem múltiplos times publicando em ritmos distintos.

**Decisão:** Manter o sistema como um monólito em camadas em uma única unidade FastAPI e aplicar fronteiras de portas e adaptadores no núcleo de recomendação (`backend/recomendacao/`).

**Alternativas consideradas:**

- Microsserviços: descartados pelo custo operacional, latência de rede, contratos distribuídos e complexidade de sincronização de perfis TRI sem benefício proporcional ao tamanho da equipe.
- Reescrita completa em Clean Architecture: descartada pelo alto risco de introduzir regressões nos fluxos já validados do PI dentro do prazo disponível.

**Consequências:**

- Positivas: implantação simples em processo único, baixo custo operacional e suíte de regressão completa executável localmente e em CI.
- Negativas: escala compartilhada entre toda a API e acoplamentos residuais em módulos legados que não foram reescritos.

**PR de implementação das portas e adaptadores no monólito:** <!-- PR2 -->[PR #2](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/2)<!-- /PR2 -->
