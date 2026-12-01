# ADR 0004: manter implantação em unidade única com volume persistente e verificação de CI

**Status:** proposto

**Contexto:** O Gabaritei já opera com um único serviço Python/FastAPI servindo a API, as imagens e o front-end estático, armazenando o SQLite em disco local ou no volume persistente `/data` (no deploy Railway do PI). Na evolução para esta disciplina, precisamos preservar essa implantação simples e impedir que alterações quebrem lint, formatação ou testes antes de chegar à `main`.

**Decisão:** Manter a implantação em unidade única (FastAPI/Uvicorn + SQLite em volume persistente) e adicionar verificação automatizada no GitHub Actions (`.github/workflows/qualidade.yml` com Python 3.12 e Node 22) executando Ruff, ESLint, Prettier, Pytest e testes Node em todo pull request.

**Alternativas consideradas:**

- Separar front-end em CDN/serviço estático e API em contêiner próprio: descartada por exigir configuração de CORS, dois pipelines de deploy e coordenação de versões sem ganho de autonomia para uma equipe única.
- Manter execução apenas manual sem CI em pull requests: descartada por permitir regressões silenciosas e inconsistências de formatação na branch `main`.

**Consequências:**

- Positivas: reprodução local e implantação com um único comando, zero configuração de CORS entre front e back e resultado automatizado das verificações em cada PR.
- Negativas: indisponibilidade do processo único afeta front-end e API simultaneamente, e o acoplamento ao volume local impede múltiplas réplicas simultâneas com escrita no mesmo SQLite.

**PR de implementação do CI para a unidade única:** <!-- PR1 -->[PR #1](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/1)<!-- /PR1 -->
