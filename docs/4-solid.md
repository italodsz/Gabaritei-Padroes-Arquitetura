# 4. Princípios SOLID no código

Cada princípio abaixo aponta diretamente para o código do Gabaritei e para o problema concreto que ele resolveu ou evitou.

## S — Princípio da Responsabilidade Única (SRP)

**Antes da refatoração (base do PI, `backend/acervo.py`):** o método `Acervo.recommendations` acumulava acesso direto à estrutura interna de dicionários (`self.catalogo["recomendacoes"]` e `self.by_id[i]["familyId"]`), filtragem por exclusões/famílias e corte de limite:

```python
# Versão anterior no PI (commit 51ea4e2e21):
def recommendations(self, id_, excluir, limite):
    ids = set(excluir)
    familias = {self.by_id[i]["familyId"] for i in ids if i in self.by_id and self.by_id[i]["familyId"]}
    return [
        i
        for i in self.catalogo["recomendacoes"][id_]
        if i not in ids and self.by_id[i]["familyId"] not in familias
    ][:limite]
```

**Depois (<!-- PR2 -->[PR #2](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/2)<!-- /PR2 --> e <!-- PR4 -->[PR #4](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/4)<!-- /PR4 -->):** cada razão de mudança ficou em sua própria classe — `SelecionarSugestoes` guarda a regra de exclusão por ID/família, `AdaptadorAcervo` traduz o formato dos dicionários do catálogo e `SugestoesObservadas` cuida apenas do log estruturado. Alterar telemetria ou o formato do catálogo não exige mais editar a regra de seleção.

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

## O — Princípio Aberto/Fechado (OCP)

**Efeito no código:** em `backend/dificuldade.py`, a ordenação das sugestões semelhantes passou a depender do protocolo `Ordenacao` em vez de chamar diretamente `tri.ordenar_semelhantes` no meio do fluxo. Novas políticas de ordenação (por exemplo, revisão espaçada ou foco em habilidade fraca) podem ser adicionadas implementando `Ordenacao` sem modificar `SelecionarSugestoes` nem o algoritmo TRI existente. O condicional de escolha fica restrito ao ponto de composição em `Dificuldade.recomendar`.

<!-- G006 -->
```python
class Ordenacao(Protocol):
    def ordenar(self, ids: Sequence[str]) -> list[str]: ...
```

<!-- LINK:G006 -->[backend/recomendacao/api.py (linhas 22–23)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/recomendacao/api.py#L22-L23)<!-- /LINK:G006 -->

<!-- G007 -->
```python
class OrdemCatalogo:
    def ordenar(self, ids: Sequence[str]) -> list[str]:
        return list(ids)
```

<!-- LINK:G007 -->[backend/recomendacao/api.py (linhas 26–28)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/recomendacao/api.py#L26-L28)<!-- /LINK:G007 -->

<!-- G004 -->
```python
@dataclass(frozen=True)
class OrdemTRI:
    chance_de: Callable[[str], float | None]
    alvo: float
    config: dict

    def ordenar(self, ids: Sequence[str]) -> list[str]:
        return tri.ordenar_semelhantes(ids, self.chance_de, self.alvo, self.config)
```

<!-- LINK:G004 -->[backend/recomendacao/api.py (linhas 31–38)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/recomendacao/api.py#L31-L38)<!-- /LINK:G004 -->

<!-- G008 -->
```python
            ids = self.acervo.recommendations(referencia, fora, 50)
            ordem = OrdemTRI(chance_de, meta, CONFIG) if usar else OrdemCatalogo()
            ids = ordem.ordenar(ids)
```

<!-- LINK:G008 -->[backend/dificuldade.py (linhas 282–284)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/dificuldade.py#L282-L284)<!-- /LINK:G008 -->

## L — Princípio da Substituição de Liskov (LSP)

**Efeito no código:** tanto `OrdemCatalogo` quanto `OrdemTRI` cumprem integralmente o contrato de `Ordenacao`: recebem qualquer `Sequence[str]`, devolvem uma nova `list[str]` contendo exatamente os mesmos IDs, aceitam entrada vazia e **não mutam a coleção recebida**. O teste automatizado exercita ambas as implementações de forma intercambiável, evitando surpresas quando `Dificuldade.recomendar` alterna a estratégia.

<!-- G009 -->
```python
def test_substituicao_das_estrategias_preserva_contrato_e_entrada():
    ids = ["a", "b", "c"]
    for estrategia in (OrdemCatalogo(), OrdemTRI(lambda _: None, 0.75, CONFIG)):
        resultado = estrategia.ordenar(ids)
        assert sorted(resultado) == sorted(ids)
        assert ids == ["a", "b", "c"]
        assert isinstance(resultado, list)
        assert estrategia.ordenar([]) == []
```

<!-- LINK:G009 -->[tests/test_arquitetura_recomendacao.py (linhas 56–63)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/tests/test_arquitetura_recomendacao.py#L56-L63)<!-- /LINK:G009 -->

## I — Princípio da Segregação de Interfaces (ISP)

**Efeito no código:** em vez de forçar o caso de uso de seleção a depender da classe `Acervo` inteira (que carrega dataset, hashes SHA-256, mídia, taxonomia e `bootstrap`), definimos três protocolos mínimos: `FonteSugestoes` (1 método), `Familias` (1 método) e `Sugestoes` (1 método). Assim, testes unitários e o Decorator dependem apenas da operação que realmente usam.

<!-- G010 -->
```python
class FonteSugestoes(Protocol):
    def candidatas(self, referencia: str) -> Sequence[str]: ...
```

<!-- LINK:G010 -->[backend/recomendacao/api.py (linhas 10–11)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/recomendacao/api.py#L10-L11)<!-- /LINK:G010 -->

<!-- G011 -->
```python
class Familias(Protocol):
    def familia(self, questao_id: str) -> str | None: ...
```

<!-- LINK:G011 -->[backend/recomendacao/api.py (linhas 14–15)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/recomendacao/api.py#L14-L15)<!-- /LINK:G011 -->

<!-- G022 -->
```python
class Sugestoes(Protocol):
    def recomendar(self, referencia: str, excluir: Iterable[str], limite: int) -> list[str]: ...
```

<!-- LINK:G022 -->[backend/recomendacao/api.py (linhas 18–19)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/recomendacao/api.py#L18-L19)<!-- /LINK:G022 -->

## D — Princípio da Inversão de Dependência (DIP)

**Efeito no código:** o módulo de alto nível `SelecionarSugestoes` recebe as abstrações `FonteSugestoes` e `Familias` por injeção no construtor e não importa `Acervo`, FastAPI, SQLite nem `logging`. A composição concreta acontece na borda (`Acervo.__init__`), e uma função de aptidão arquitetural (`test_dominio_nao_importa_http_sql_logging_ou_acervo`) bloqueia em CI qualquer importação proibida no domínio.

<!-- G001 -->
```python
class SelecionarSugestoes:
    def __init__(self, fonte: FonteSugestoes, familias: Familias):
        self._fonte = fonte
        self._familias = familias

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

<!-- LINK:G001 -->[backend/recomendacao/api.py (linhas 41–54)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/recomendacao/api.py#L41-L54)<!-- /LINK:G001 -->

<!-- G018 -->
```python
        adaptador = AdaptadorAcervo(self.catalogo, self.by_id)
        self._sugestoes = SugestoesObservadas(
            SelecionarSugestoes(adaptador, adaptador), logging.getLogger("uvicorn.error")
        )
```

<!-- LINK:G018 -->[backend/acervo.py (linhas 144–147)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/acervo.py#L144-L147)<!-- /LINK:G018 -->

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
