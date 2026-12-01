# 6. Padrões GoF

Os três padrões abaixo seguem exatamente os nomes e categorias do catálogo do **Refactoring Guru** (um comportamental e dois estruturais). Não foram inseridos padrões criacionais sem um problema real que os justificasse.

## 1. Strategy — Comportamental

- **Problema concreto:** no endpoint `/api/recomendar` (modo semelhante), o aluno ou a tela alternam entre preservar a ordem puramente semântica do catálogo (`usarDificuldade = false`) ou reordenar as candidatas pela adequação probabilística da TRI (`usarDificuldade = true`). Antes, a chamada direta a `tri.ordenar_semelhantes` ficava embutida no meio de `Dificuldade.recomendar`, dificultando testar o contrato de ordenação de forma uniforme e estender políticas.
- **Implementação no código:** `Ordenacao` define o contrato; `OrdemCatalogo` e `OrdemTRI` implementam as estratégias; `Dificuldade.recomendar` atua como contexto selecionando a estratégia ativa.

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

```mermaid
classDiagram
    class Ordenacao {
      <<interface>>
      ordenar(ids: Sequence~str~) list~str~
    }
    class OrdemCatalogo {
      ordenar(ids: Sequence~str~) list~str~
    }
    class OrdemTRI {
      chance_de: Callable
      alvo: float
      config: dict
      ordenar(ids: Sequence~str~) list~str~
    }
    class Dificuldade {
      recomendar(uid, dados) dict
    }
    OrdemCatalogo ..|> Ordenacao
    OrdemTRI ..|> Ordenacao
    Dificuldade --> Ordenacao : escolhe estratégia conforme usarDificuldade
```

- **Benefício:** algoritmos de ordenação isolados atrás de um contrato único, facilmente verificáveis por testes de substituição (`OrdemCatalogo` e `OrdemTRI` garantem saída sem mutação e mesmos IDs).
- **Custo:** duas classes extras e um nível adicional de indireção para um ponto que hoje tem apenas duas variações; o condicional que decide qual estratégia instanciar não desaparece, apenas fica explícito no ponto de composição.

## 2. Adapter — Estrutural

- **Problema concreto:** o `Acervo` carrega dicionários legados (`catalogo["recomendacoes"]` e `by_id[id]["familyId"]`), enquanto o caso de uso `SelecionarSugestoes` precisa apenas de duas consultas estreitas (`candidatas(referencia)` e `familia(questao_id)`), sem acoplar o domínio ao layout interno dos JSONs nem exigir leitura de disco nos testes unitários.
- **Implementação no código:** `AdaptadorAcervo` adapta as estruturas do `Acervo` às portas `FonteSugestoes` e `Familias`.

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

```mermaid
classDiagram
    class FonteSugestoes {
      <<interface>>
      candidatas(referencia: str) Sequence~str~
    }
    class Familias {
      <<interface>>
      familia(questao_id: str) str | None
    }
    class AdaptadorAcervo {
      -catalogo: Mapping
      -questoes: Mapping
      candidatas(referencia: str) Sequence~str~
      familia(questao_id: str) str | None
    }
    class Acervo {
      catalogo: dict
      by_id: dict
    }
    class SelecionarSugestoes {
      recomendar(referencia, excluir, limite) list~str~
    }
    AdaptadorAcervo ..|> FonteSugestoes
    AdaptadorAcervo ..|> Familias
    AdaptadorAcervo --> Acervo : adapta dicionários catalogo/by_id
    SelecionarSugestoes --> FonteSugestoes
    SelecionarSugestoes --> Familias
```

- **Benefício:** o caso de uso pode ser testado com dicionários mínimos em memória sem inicializar FastAPI, SQLite ou os 42 MB de embeddings; mudanças nas chaves do catálogo ficam confinadas ao adaptador.
- **Custo:** uma camada de tradução extra que precisa ser mantida em sincronia caso o esquema de `catalogo` ou `by_id` evolua.

## 3. Decorator — Estrutural

- **Problema concreto:** precisamos medir duração, quantidade retornada e taxa de sucesso/erro da seleção de sugestões em execução real, sem misturar `logging`, `perf_counter` e serialização JSON dentro da regra de domínio `SelecionarSugestoes`.
- **Implementação no código:** `SugestoesObservadas` implementa o mesmo protocolo `Sugestoes` que `SelecionarSugestoes`, envolve a instância real em `Acervo.__init__`, delega `recomendar(...)` e emite log estruturado em `finally`.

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

<!-- G018 -->
```python
        adaptador = AdaptadorAcervo(self.catalogo, self.by_id)
        self._sugestoes = SugestoesObservadas(
            SelecionarSugestoes(adaptador, adaptador), logging.getLogger("uvicorn.error")
        )
```

<!-- LINK:G018 -->[backend/acervo.py (linhas 144–147)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/acervo.py#L144-L147)<!-- /LINK:G018 -->

```mermaid
classDiagram
    class Sugestoes {
      <<interface>>
      recomendar(referencia, excluir, limite) list~str~
    }
    class SelecionarSugestoes {
      recomendar(referencia, excluir, limite) list~str~
    }
    class SugestoesObservadas {
      -destino: Sugestoes
      -logger: Logger
      recomendar(referencia, excluir, limite) list~str~
    }
    SelecionarSugestoes ..|> Sugestoes
    SugestoesObservadas ..|> Sugestoes
    SugestoesObservadas o--> Sugestoes : delega e registra log JSON
```

- **Benefício:** adiciona observabilidade por composição sem alterar uma linha do caso de uso, preservando retorno e exceções originais e permitindo injetar loggers falsos em teste.
- **Custo:** mais um objeto na pilha de chamadas a cada recomendação e emissão síncrona de log no processo (ainda sem exportação assíncrona para coletor externo).

Referências: Refactoring Guru — [Strategy](https://refactoring.guru/pt-br/design-patterns/strategy), [Adapter](https://refactoring.guru/pt-br/design-patterns/adapter) e [Decorator](https://refactoring.guru/pt-br/design-patterns/decorator).
