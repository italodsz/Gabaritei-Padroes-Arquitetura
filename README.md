# Gabaritei

Aplicativo de estudos para o ENEM com front-end conectado ao acervo oficial do INEP e ao
recomendador semântico `titulo_area` combinado com adaptação de dificuldade por TRI (Teoria de Resposta ao Item).
Esta é a versão integrada para execução local e entrega do **Trabalho Final de Padrões e Arquitetura de Software (PUC-Campinas, 2026-2)**, evoluída a partir do Projeto Integrador VI ([origem histórica do PI](https://github.com/italodsz/Gabaritei---PI-VI/tree/51ea4e2e21adfa82c8bdedeb578e712f0049a51c)).

## Integrantes do Grupo

| Integrante | GitHub | Contribuição principal (PR) |
|---|---|---|
| Ítalo de Souza | `@italodsz` | Padronização Python/JS, Ruff, ESLint (45 regras), Prettier e GitHub Actions (<!-- PR1 -->[PR #1](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/1)<!-- /PR1 -->) |
| Gabriel dos Santos | `@GabrielSantosv` | Extração do caso de uso de seleção, portas estreitas e GoF Adapter (<!-- PR2 -->[PR #2](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/2)<!-- /PR2 -->) |
| Felipe Teles | `@FelipeMTeles` | Separação da ordenação por catálogo e TRI com GoF Strategy (<!-- PR3 -->[PR #3](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/3)<!-- /PR3 -->) |
| Bruno Macedo | [@Macedopy](https://github.com/Macedopy) | Observabilidade transversal com logs JSON estruturados via GoF Decorator (<!-- PR4 -->[PR #4](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/4)<!-- /PR4 -->) |
| Bruno Martins | [@brunomartinsr](https://github.com/brunomartinsr) | Cinco ADRs (`adrs/0001..0005`) e diagramas C4/Mermaid (`diagrams/`) (<!-- PR5 -->[PR #6](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/6)<!-- /PR5 -->) |
| João Mucci | [@muccijoao](https://github.com/muccijoao) | Documentação completa (`docs/1..8`), README e permalinks por SHA (<!-- PR6 -->[PR #5](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/5)<!-- /PR6 -->) |

## Mapa da documentação (Trabalho Final)

| Documento | Conteúdo |
|---|---|
| [docs/1-contexto.md](docs/1-contexto.md) | Problema, público, escopo, evolução sobre o PI e mapa dos PRs |
| [docs/2-qualidade.md](docs/2-qualidade.md) | Três atributos de qualidade (ISO/IEC 25010:2023), métricas e trade-off |
| [docs/3-arquitetura.md](docs/3-arquitetura.md) | Plano macro (§5.5–5.7), plano interno, estilos descartados, C4 (Apêndice B.4) e sequência |
| [docs/4-solid.md](docs/4-solid.md) | Aplicação dos cinco princípios SOLID com trechos do código e efeito |
| [docs/5-clean-code.md](docs/5-clean-code.md) | Práticas de Clean Code, code smells removidos, linters, formatadores e testes |
| [docs/6-gof.md](docs/6-gof.md) | Três padrões GoF (Strategy, Adapter e Decorator): problema, código, diagrama, ganho e custo |
| [docs/7-transversal.md](docs/7-transversal.md) | Padrão transversal do livro: Observabilidade (§18.5) aplicada ao acervo |
| [docs/8-conclusao.md](docs/8-conclusao.md) | Balanço crítico, limitações, o que faríamos diferente e referências |
| [adrs/](adrs/) | Cinco registros de decisão arquitetural (`0001` a `0005`) no formato do Cap. 4 |
| [diagrams/](diagrams/) | Fontes Mermaid dos diagramas C4, plano interno, sequência e classes GoF |
| [.github/](.github/) | Modelo de PR (`pull_request_template.md`) e workflow CI (`workflows/qualidade.yml`) |

Documentação complementar do PI: [banco de dados e MER](docs/banco-de-dados.md), [recomendador de dificuldade](docs/recomendador-dificuldade.md) e [modo dev](docs/modo-dev.md).

## Como instalar e rodar localmente

Requer **Python 3.12** e **Node.js 22.13+** (necessário para ESLint, Prettier e testes JavaScript).

### Linux / macOS

```sh
git clone --branch main https://github.com/italodsz/Gabaritei-Padroes-Arquitetura.git
cd Gabaritei-Padroes-Arquitetura
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
npm ci --ignore-scripts
python -m backend
```

### Windows (PowerShell)

```powershell
git clone --branch main https://github.com/italodsz/Gabaritei-Padroes-Arquitetura.git
cd Gabaritei-Padroes-Arquitetura
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
npm ci --ignore-scripts
python -m backend
```

Abra **http://127.0.0.1:4173**. A documentação interativa da API fica em **/docs** e o endpoint de saúde em **/api/health**.
Para mudar a porta, defina `PORT`. O banco SQLite é criado automaticamente em `backend/dados/gabaritei.db`.

## Verificações de qualidade (linters, formatadores e testes)

Com o ambiente virtual `.venv` ativado (obrigatório também para `npm test`, pois dois testes JS consultam o módulo Python `backend.acervo`):

```sh
python -m ruff check .
python -m ruff format --check .
npm run lint
npm run format:check
python -m pytest -q
npm test
python scripts_disciplina/demonstrar.py
```

Ou execute toda a bateria de uma vez com:

```sh
python scripts_disciplina/verificar.py
```

## Demonstrar o fluxo na aplicação

1. **Início → Prática sob medida**: escolha uma questão, tema ou aleatório; a próxima questão combina similaridade semântica (`titulo_area`) com ordenação por adequação TRI.
2. **Feedback imediato**: após responder, o card **O que o recomendador aprendeu** exibe a chance prevista, θ e a estimativa de nota antes e depois.
3. **Questões → Montar lista**: filtros por matéria, assunto e ano; **Semelhante** consulta `/api/recomendar` via `Acervo → SugestoesObservadas → SelecionarSugestoes → AdaptadorAcervo` e ordena com `OrdemTRI` ou `OrdemCatalogo`.
4. **Simulados e Contas**: simulados por área ou personalizados; sem login o progresso fica no navegador e, com conta, é persistido no SQLite.

## Estrutura do repositório

- `backend/`: FastAPI, SQLite, migrações SQL, cálculo TRI, catálogo, modo dev e o novo pacote `backend/recomendacao/` (`api.py`, `adaptador.py`, `observabilidade.py`).
- `frontend/`: interface HTML/CSS/JavaScript e motor compilado (`legacy/src/` mantém os módulos TypeScript de origem do motor).
- `tests/`: suíte Python (`pytest`), incluindo [tests/test_arquitetura_recomendacao.py](tests/test_arquitetura_recomendacao.py) com 32.772 comparações de equivalência e função de aptidão arquitetural.
- `Dataset/base_trabalho/`: base oficial curada (3.086 registros, 2.731 elegíveis, 2.657 disponíveis na prática) e as 622 imagens verificadas em `media/`.
- `recomendador/rrf-tfidf-minilm-J/`: catálogo `titulo_area` e índices congelados com validação por SHA-256 na inicialização.
- `docs/`, `adrs/`, `diagrams/`, `.github/`: documentação arquitetural, decisões, fontes Mermaid e automação de qualidade.
