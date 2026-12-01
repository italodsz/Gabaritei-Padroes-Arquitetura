# ADR 0002: manter SQLite transacional e artefatos de recomendação congelados

**Status:** proposto

**Contexto:** O Gabaritei persiste contas, sessões, histórico de respostas e perfis TRI em banco relacional local com migrações SQL (`backend/migracoes/*.sql`), além de consultar um dataset de 3.086 questões e o catálogo semântico `titulo_area` validados por SHA-256 na inicialização. A disciplina avalia arquitetura e qualidade de código, sem objetivo de retreinar modelos ou migrar infraestrutura de dados.

**Decisão:** Manter o SQLite com SQLAlchemy para dados transacionais e preservar intactos o dataset, o catálogo `titulo_area` e os parâmetros TRI congelados, validando a refatoração por equivalência em 32.772 combinações.

**Alternativas consideradas:**

- Migrar para PostgreSQL e banco vetorial dedicado: descartado por adicionar infraestrutura externa obrigatória para rodar o projeto localmente e no CI sem demanda de concorrência elevada que justifique o custo.
- Reconstruir índices ou recalibrar pesos TRI durante a refatoração: descartado por misturar mudança de comportamento do algoritmo com avaliação arquitetural, impedindo provar não regressão.

**Consequências:**

- Positivas: execução local reproduzível sem servidores externos, rastreabilidade por SHA-256 e equivalência funcional comprovada nas 2.731 referências do catálogo.
- Negativas: contenção de escrita inerente ao SQLite em cenários de alta concorrência e permanência das limitações originais do catálogo congelado.

**PR de implementação do acesso ao catálogo e da verificação de equivalência:** <!-- PR2 -->[PR #2](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/2)<!-- /PR2 -->
