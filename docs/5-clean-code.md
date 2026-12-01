# 5. Clean Code, refatorações e ferramentas

## Práticas de Clean Code no código do projeto

### 1. Nomes claros e reveladores de intenção
No módulo TRI, variáveis ambíguas de uma letra (`l`, que o linter aponta como confusa com o dígito `1`) foram substituídas por nomes de domínio (`logit`), e no novo pacote `backend/recomendacao/` todos os identificadores expressam o conceito real (`candidatas`, `excluidas`, `familias`, `duracao_ms`).

<!-- G013 -->
```python
        for evento, logit in zip(eventos, logits):
            p = _sigmoid(logit + delta)
            g += evento["y"] - p
```

<!-- LINK:G013 -->[backend/tri.py (linhas 254–256)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/tri.py#L254-L256)<!-- /LINK:G013 -->

### 2. Funções pequenas, responsabilidade única e poucos parâmetros
Cada método do núcleo de recomendação tem entre 2 e 10 linhas, no máximo 3 parâmetros e faz uma única coisa (buscar candidatas, consultar família, filtrar exclusões ou ordenar IDs).

<!-- G005 -->
```python
    def recomendar(self, referencia: str, excluir: Iterable[str], limite: int) -> list[str]:
        excluidas = set(excluir)
        # Bloqueia a família inteira para evitar clones ou variações da mesma questão já vista.
        familias = {f for questao in excluidas if (f := self._familias.familia(questao))}
        return [
            questao
            for questao in self._fonte.candidatas(referencia)
            if questao not in excluidas and self._familias.familia(questao) not in familias
        ][:limite]
```

<!-- LINK:G005 -->[backend/recomendacao/api.py (linhas 46–54)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/recomendacao/api.py#L46-L54)<!-- /LINK:G005 -->

### 3. Ausência de duplicação relevante
A regra de exclusão por ID e família foi centralizada em `SelecionarSugestoes.recomendar` e consumida por todas as rotas via `Acervo.recommendations` (`/api/questoes/{id}/recomendacoes` e `/api/recomendar`), evitando copiar a mesma filtragem em múltiplos endpoints. Reconhecemos explicitamente que a matemática TRI ainda existe em Python (`backend/tri.py`) e JavaScript (`frontend/dificuldade.js`) para suportar modo offline sem conta; essa duplicação controlada é vigiada pelo teste automatizado de paridade `backend/tri-paridade.test.mjs`.

<!-- G019 -->
```python
    def recommendations(self, id_, excluir, limite):
        return self._sugestoes.recomendar(id_, excluir, limite)
```

<!-- LINK:G019 -->[backend/acervo.py (linhas 226–227)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/acervo.py#L226-L227)<!-- /LINK:G019 -->

### 4. Baixo acoplamento e alta coesão
`AdaptadorAcervo` concentra toda a tradução dos dicionários do catálogo, deixando `SelecionarSugestoes` coeso e livre de dependências de infraestrutura — garantido pelo teste estático de importações:

<!-- G003 -->
```python
class AdaptadorAcervo:
    def __init__(self, catalogo: Mapping, questoes: Mapping):
        self._catalogo = catalogo
        self._questoes = questoes

    def candidatas(self, referencia: str) -> Sequence[str]:
        # Mantém intacta a ordem semântica pré-calculada no catálogo congelado (ADR 0002).
        return self._catalogo["recomendacoes"][referencia]

    def familia(self, questao_id: str) -> str | None:
        questao = self._questoes.get(questao_id)
        return questao["familyId"] if questao is not None else None
```

<!-- LINK:G003 -->[backend/recomendacao/adaptador.py (linhas 6–17)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/recomendacao/adaptador.py#L6-L17)<!-- /LINK:G003 -->

<!-- G012 -->
```python
def test_dominio_nao_importa_http_sql_logging_ou_acervo():
    caminho = Path(__file__).resolve().parents[1] / "backend/recomendacao/api.py"
    arvore = ast.parse(caminho.read_text(encoding="utf-8"))
    imports = []
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            imports.extend(alias.name for alias in no.names)
        elif isinstance(no, ast.ImportFrom):
            imports.append(no.module or "")
    assert not any(
        termo in nome
        for nome in imports
        for termo in ("fastapi", "sqlalchemy", "sqlite", "logging", "acervo", "observabilidade")
    )
```

<!-- LINK:G012 -->[tests/test_arquitetura_recomendacao.py (linhas 84–97)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/tests/test_arquitetura_recomendacao.py#L84-L97)<!-- /LINK:G012 -->

### 5. Comentários apenas para explicar o porquê
Evitamos comentários que repetem o óbvio e mantemos comentários curtos somente quando justificam uma restrição não evidente no código — como a exceção de lint `E402` em `pyproject.toml`, o motivo pedagógico de bloquear toda a família de questões e a omissão intencional de PII nos logs:

<!-- G015 -->
```toml
[tool.ruff.lint.per-file-ignores]
# O diagnóstico precisa registrar o diretório do recomendador antes de importar seus módulos.
"backend/recomendador_debug.py" = ["E402"]
```

<!-- LINK:G015 -->[pyproject.toml (linhas 9–11)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/pyproject.toml#L9-L11)<!-- /LINK:G015 -->

<!-- G014 -->
```python
class SugestoesObservadas:
    def __init__(self, destino: Sugestoes, logger: logging.Logger):
        self._destino = destino
        self._logger = logger

    def recomendar(self, referencia: str, excluir: Iterable[str], limite: int) -> list[str]:
        inicio = perf_counter()
        estado, quantidade = "erro", None
        try:
            resultado = self._destino.recomendar(referencia, excluir, limite)
            estado, quantidade = "ok", len(resultado)
            return resultado
        finally:
            # Emite apenas métricas agregadas, omitindo IDs de usuário/questão por privacidade (ADR 0005).
            self._logger.info(
                json.dumps(
                    {
                        "operacao": "selecionar_sugestoes",
                        "estado": estado,
                        "quantidade": quantidade,
                        "duracao_ms": round((perf_counter() - inicio) * 1000, 3),
                    }
                )
            )
```

<!-- LINK:G014 -->[backend/recomendacao/observabilidade.py (linhas 11–34)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/recomendacao/observabilidade.py#L11-L34)<!-- /LINK:G014 -->

### 6. Tratamento de erro explícito
Nenhuma exceção é engolida silenciosamente. Na borda HTTP, `ApiError` é convertido em resposta estruturada com status explícito; na validação de entrada, valores fora do contrato lançam `ApiError(400, ...)`; e no Decorator de observabilidade, o bloco `try/finally` registra `"estado": "erro"` e deixa a exceção original propagar ao chamador.

<!-- G016 -->
```python
    @app.exception_handler(ApiError)
    async def erro_api(request, exc):
        return reply(dict(error=str(exc), **exc.extra), exc.status)
```

<!-- LINK:G016 -->[backend/app.py (linhas 82–84)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/app.py#L82-L84)<!-- /LINK:G016 -->

<!-- G017 -->
```python
        if modo not in MODOS:
            raise ApiError(400, f"modo deve ser um de: {', '.join(MODOS)}.")
```

<!-- LINK:G017 -->[backend/dificuldade.py (linhas 233–234)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/dificuldade.py#L233-L234)<!-- /LINK:G017 -->

## Code smells identificados e refatorações (Refactoring Guru)

| Code smell (Refactoring Guru) | Onde ocorria | Técnica aplicada | Resultado e custo |
|---|---|---|---|
| **Feature Envy** e **Inappropriate Intimacy** | `Acervo.recommendations` manipulava diretamente chaves internas de `catalogo` e `by_id` dentro da lógica de filtragem | **Extract Class** (`AdaptadorAcervo`) | Regra de seleção desacoplada do esquema do dicionário; custo de manter o adaptador se o JSON mudar |
| **Divergent Change** / **Large Class** | `Acervo` acumulava carga/validação de arquivos, filtragem e potencial instrumentação | **Extract Class** (`SelecionarSugestoes`, `SugestoesObservadas`) | Responsabilidades separadas e testáveis em isolamento; mais arquivos e composição |
| **Switch Statements / Conditional Complexity** | Ramificação de ordenação (`usarDificuldade`) embutida em `Dificuldade.recomendar` | **Replace Conditional with Polymorphism** (Strategy `Ordenacao`) | Estratégias testáveis e substituíveis; condicional permanece no ponto de escolha |
| **Ambiguous Naming** | Variável `l` em `backend/tri.py` | **Rename Variable** (`l` → `logit`) | Leitura matemática mais clara sem alterar resultado numérico |

## Linter, formatador e testes

- **Python — Ruff (`0.14.10`, configurado em `pyproject.toml`):** regras `E4`, `E7`, `E9`, `F` (Pyflakes) e `I` (isort), linha máxima de 110 caracteres e aspas duplas; cobre `backend/`, `tests/` e `scripts_disciplina/`. Comandos: `python -m ruff check .` e `python -m ruff format --check .`.
- **JavaScript — ESLint (`10.16.0`, configurado em `eslint.config.js`):** **45 regras** ativas cobrindo prevenção de bugs e boas práticas (`constructor-super`, `for-direction`, `getter-return`, `no-cond-assign`, `no-const-assign`, `no-debugger`, `no-dupe-args`, `no-dupe-keys`, `no-duplicate-case`, `no-duplicate-imports`, `no-empty`, `no-fallthrough`, `no-redeclare`, `no-self-assign`, `no-self-compare`, `no-unreachable`, `no-unreachable-loop`, `no-unsafe-finally`, `no-var`, `use-isnan`, `valid-typeof`, entre outras) sobre todos os arquivos `.js`/`.mjs` ativos. Comando: `npm run lint`.
- **JavaScript — Prettier (`3.7.4`, configurado em `.prettierrc.json` e `.prettierignore`):** indentação 2 espaços, aspas duplas, linha 110, `trailingComma: "all"`. Comando: `npm run format:check`.
- **Automação no GitHub Actions (`.github/workflows/qualidade.yml`):** executa Ruff, Ruff format, ESLint, Prettier, `pytest` e `npm test` em todo PR e push na `main`.
- **Testes automatizados:**
  - `python -m pytest -q`: **31 testes Python** (+ 5 subtestes), cobrindo API HTTP, contas, banco SQLite, integridade, modo dev, cálculo TRI, 32.772 cenários de equivalência do catálogo, substituição de estratégias, preservação de erros/privacidade no Decorator e função de aptidão AST.
  - `npm test`: **33 testes JavaScript**, cobrindo simulação de dificuldade, paridade numérica TRI com Python, renderização de texto/tabelas e fluxos das telas.

Referências: Refactoring Guru — [Code Smells](https://refactoring.guru/pt-br/refactoring/smells) e [Extract Class](https://refactoring.guru/pt-br/extract-class).
