# 3. Arquitetura

## Plano macro

O Gabaritei adota o estilo **Monólito em camadas** (Abreu, 2026, Capítulo 5), servido como uma única unidade de implantação Python/FastAPI que entrega a API HTTP, as imagens verificadas e os arquivos estáticos do front-end, persistindo dados transacionais em SQLite e lendo artefatos semânticos congelados em disco. No recorte evoluído para esta disciplina (`backend/recomendacao/`), aplicamos fronteiras inspiradas em **Arquitetura Hexagonal (portas e adaptadores)** (Capítulo 7) para isolar a seleção e a ordenação da infraestrutura. Não classificamos o projeto inteiro como monolito modular estrito porque módulos legados (`Acervo`, `Dificuldade`) ainda compartilham dicionários e acesso SQL direto.

A justificativa segue as três seções obrigatórias do Capítulo 5 de Abreu (2026, pp. 40–41):

- **Quando adotar (§5.5):** equipe única trabalhando no mesmo repositório sem necessidade de implantação independente por time; prazo acadêmico curto; carga previsível; regras concentradas em um único fluxo de prática/simulado onde a clareza do arranjo padrão do framework vale mais que distribuir serviços.
- **Quando evitar (§5.6):** múltiplas equipes precisando publicar em ritmos independentes, perfis de carga muito distintos entre módulos ou domínio tão grande que a camada de negócio perca fronteiras — também atento ao erro clássico apontado pelo livro: escolher camadas e não verificar a regra de dependência (mitigado no núcleo novo pelo teste AST em `tests/test_arquitetura_recomendacao.py`).
- **Custo real (§5.7):** operação **baixa** (um processo, um banco SQLite, sem rede interna nem serialização entre serviços) e custo de time **baixo no início e crescente** se os acoplamentos não forem contidos por testes e revisões de PR.

### Dois estilos considerados e descartados

1. **Microsserviços (Capítulo 9):** descartados porque dividir contas, TRI e recomendação em serviços independentes introduziria latência de rede, contratos distribuídos, deploy múltiplo e sincronização de perfis sem haver times autônomos ou escala diferenciada que pagassem esse custo.
2. **Arquitetura orientada a eventos (Capítulo 11):** descartada como estilo principal porque a prática de questões exige resposta síncrona imediata (próxima questão e feedback TRI em tempo real). Introduzir broker, consistência eventual e controle de idempotência para um fluxo essencialmente síncrono complicaria depuração e consistência sem ganho mensurável.

## Plano interno e correspondência com pastas

Dentro da unidade FastAPI, o código organiza-se em camadas com inversão de dependência (portas e adaptadores) no núcleo de recomendação:

```mermaid
flowchart TB
    subgraph front["Apresentação (Navegador)"]
        UI["frontend/*.js, index.html, CSS"]
    end
    subgraph unidade["Aplicação Python: FastAPI (unidade de implantação)"]
        HTTP["Apresentação HTTP: backend/app.py"]
        APP["Aplicação / Casos de uso: dificuldade.py, contas.py, auth.py"]
        DOM["Domínio e Portas: recomendacao/api.py, tri.py"]
        OBS["Observabilidade (Decorator): recomendacao/observabilidade.py"]
        ADP["Adaptadores e Fachada: acervo.py, recomendacao/adaptador.py"]
        PER["Persistência: db.py, repositorio.py, migracoes/*.sql"]
    end
    UI -->|"chamada: HTTP JSON"| HTTP
    HTTP -->|"chamada"| APP
    APP -->|"chamada: Ordenacao"| DOM
    APP -->|"chamada: recommendations"| ADP
    ADP -->|"chamada: Sugestoes"| OBS
    OBS -->|"chamada: Sugestoes"| DOM
    DOM -->|"chamada: FonteSugestoes / Familias"| ADP
    APP -->|"chamada"| PER
    style unidade fill:#ffffff,stroke:#444444,stroke-dasharray: 6 4
```

| Camada / responsabilidade | Pastas e arquivos no repositório |
|---|---|
| Apresentação (cliente) | `frontend/*.js`, `frontend/index.html`, `frontend/*.css` |
| Apresentação HTTP (bordas) | `backend/app.py`, routers em `backend/contas.py`, `backend/dificuldade.py`, `backend/dev.py`, `backend/media.py` |
| Aplicação / composição | `backend/dificuldade.py`, `backend/contas.py`, `backend/auth.py` |
| Domínio e portas (sem infra) | `backend/recomendacao/api.py`, `backend/tri.py` |
| Observabilidade (transversal) | `backend/recomendacao/observabilidade.py` |
| Adaptadores e catálogo | `backend/recomendacao/adaptador.py`, `backend/acervo.py` |
| Persistência | `backend/db.py`, `backend/repositorio.py`, `backend/migracoes/*.sql` |

## Diagramas C4 (Capítulo 3 e Apêndice B.4)

Os níveis 1 e 2 usam a sintaxe `C4Context` e `C4Container` (Apêndice B.4.1 e B.4.2) e o nível 3 usa `flowchart TB` com unidade de implantação tracejada e cilindros de armazenamento (Apêndice B.4.3), respeitando o limite de 12 elementos por figura (§3.6) e rotulando conectores com os tipos pedidos (`chamada`, `arquivo`, `fluxo`). Os arquivos-fonte ficam em `diagrams/`.

### C4 — Nível 1: Contexto

```mermaid
C4Context
    title Nível 1 (contexto) do Gabaritei
    Person(aluno, "Estudante ENEM", "Pratica questões, faz simulados e acompanha proficiência TRI")
    Person(dev, "Desenvolvedor autorizado", "Inspeciona escores e calibração pelo modo dev")
    System(gabaritei, "Gabaritei", "Plataforma de prática adaptativa para o ENEM com recomendação semântica e TRI")
    System_Ext(inep, "Microdados e provas oficiais do INEP", "Fonte offline usada para curadoria do acervo e índices versionados")
    Rel(aluno, gabaritei, "Pratica questões e consulta progresso", "HTTPS / chamada")
    Rel(dev, gabaritei, "Consulta diagnóstico do recomendador", "HTTPS / chamada")
    Rel(inep, gabaritei, "Fornece base curada e catálogo offline", "arquivo")
    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

### C4 — Nível 2: Contêineres

```mermaid
C4Container
    title Nível 2 (contêineres) do Gabaritei
    Person(aluno, "Estudante ENEM", "Usa a interface web para estudar e responder questões")
    Person(dev, "Desenvolvedor autorizado", "Acessa o painel de diagnóstico do recomendador")
    System_Boundary(gabaritei, "Gabaritei") {
        Container(web, "Aplicação Web", "HTML, CSS, JavaScript", "Telas de prática, simulados, histórico e estado local")
        Container(api, "API e Servidor Web", "Python 3.12, FastAPI, Uvicorn", "Autenticação, TRI, recomendação, observabilidade e arquivos estáticos")
        ContainerDb(db, "Banco Transacional", "SQLite, SQLAlchemy", "Contas, sessões, respostas, perfis TRI e histórico")
        ContainerDb(acervo, "Artefatos Congelados", "JSONL, JSON, NumPy, PNG", "Questões oficiais, catálogo titulo_area, índices e imagens verificadas")
    }
    Rel(aluno, web, "Interage no navegador", "chamada")
    Rel(dev, web, "Usa o modo dev", "chamada")
    Rel(web, api, "Consome rotas /api/* e recebe estáticos", "HTTP JSON / chamada")
    Rel(api, db, "Lê e grava contas, respostas e perfis TRI", "SQL / chamada")
    Rel(api, acervo, "Carrega e valida hashes na inicialização", "arquivo")
    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

### C4 — Nível 3: Componentes (unidade FastAPI)

```mermaid
flowchart TB
    web["Aplicação Web (Navegador)"]
    subgraph backend["API Python: FastAPI / Uvicorn (unidade de implantação)"]
        http["Rotas HTTP e Middleware (app.py)"]
        contas["Contas e Sessão (contas.py, auth.py)"]
        dif["Aplicação TRI e Recomendação (dificuldade.py)"]
        rec["Núcleo de Seleção e Ordenação (recomendacao/api.py, tri.py)"]
        obs["Observabilidade de Seleção (recomendacao/observabilidade.py)"]
        adp["Acervo e Adaptador (acervo.py, recomendacao/adaptador.py)"]
        rep["Repositório SQL (repositorio.py, db.py)"]
    end
    db[("Banco SQLite")]
    arq[("Dataset, Catálogo e Mídia")]
    logs["Saída de Logs (uvicorn.error)"]
    web -->|"chamada"| http
    http -->|"chamada"| contas
    http -->|"chamada"| dif
    dif -->|"chamada"| adp
    dif -->|"chamada"| rec
    adp -->|"chamada"| obs
    obs -->|"chamada"| rec
    rec -->|"chamada"| adp
    obs -->|"fluxo"| logs
    contas -->|"chamada"| rep
    dif -->|"chamada"| rep
    rep -->|"chamada"| db
    adp -->|"arquivo"| arq
    style backend fill:#ffffff,stroke:#444444,stroke-dasharray: 6 4
```

## Diagrama de sequência — fluxo central (`/api/recomendar`, modo semelhante)

```mermaid
sequenceDiagram
    actor Aluno
    participant Navegador
    participant API as Dificuldade.recomendar
    participant Acervo
    participant Observado as SugestoesObservadas
    participant Seletor as SelecionarSugestoes
    participant Adaptador as AdaptadorAcervo
    participant Ordem as Ordenacao
    participant Logs as Saída de logs
    Aluno->>Navegador: chamada: pedir próxima semelhante
    Navegador->>API: chamada HTTP: referência, exclusões, usarDificuldade
    API->>API: ler perfil TRI, meta e ajustes
    API->>Acervo: chamada: recommendations(ref, exclusões, 50)
    Acervo->>Observado: chamada: recomendar
    Observado->>Seletor: chamada: recomendar
    Seletor->>Adaptador: chamada: candidatas e família
    Adaptador-->>Seletor: ordem original e famílias
    Seletor-->>Observado: excluir IDs/famílias, preservar ordem
    Observado->>Logs: fluxo: registrar operação, estado, quantidade e duração
    Observado-->>Acervo: lista de sugestões
    Acervo-->>API: IDs filtrados
    alt usarDificuldade true
      API->>Ordem: chamada: OrdemTRI.ordenar
    else false
      API->>Ordem: chamada: OrdemCatalogo.ordenar
    end
    Ordem-->>API: ordem resultante
    API-->>Navegador: fluxo: IDs, chances e meta
    Navegador-->>Aluno: fluxo: exibir questão e explicação
```

## Trechos que provam a estrutura no código

Composição da unidade única FastAPI e registro dos routers:

<!-- G020 -->
```python
    app = FastAPI(title="Gabaritei", lifespan=lifespan)
    app.include_router(rotas_conta)
    app.include_router(rotas_dificuldade)
    app.include_router(rotas_dev)
    app.include_router(rotas_media)
```

<!-- LINK:G020 -->[backend/app.py (linhas 64–68)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/app.py#L64-L68)<!-- /LINK:G020 -->

Adaptador que traduz os dicionários do acervo para as portas do núcleo:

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

Estratégia de ordenação TRI desacoplada do protocolo HTTP:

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
