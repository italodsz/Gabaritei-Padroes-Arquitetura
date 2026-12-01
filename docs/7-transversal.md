# 7. Padrão transversal — Observabilidade (Capítulo 18.5)

## Por que o Gabaritei precisa deste padrão

No Gabaritei, uma solicitação de recomendação pode falhar por referência inválida (`KeyError`), devolver lista vazia (68 questões do catálogo não possuem pares compatíveis na mesma área/título) ou sofrer degradação de tempo de resposta. Sem observabilidade estruturada, esses eventos ficam invisíveis em execução ou só seriam investigados inserindo `print`/logs ad-hoc dentro das regras de negócio.

Seguindo Abreu (2026, §18.5, pp. 153–154), aplicamos o pilar de **logs estruturados** conectado ao fluxo real da aplicação e documentamos o **ponto de saúde (Health Endpoint Monitoring)** já existente no servidor.

## Onde está aplicado no código

1. **Logs estruturados via Decorator (`backend/recomendacao/observabilidade.py`):** `SugestoesObservadas` envolve `SelecionarSugestoes` e emite uma linha JSON consultável no logger `uvicorn.error` contendo `operacao`, `estado` (`"ok"` ou `"erro"`), `quantidade` e `duracao_ms`. Por privacidade (ADR 0005), nenhum ID de aluno, questão de referência ou exclusão é registrado.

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

2. **Conexão efetiva na execução do servidor (`backend/acervo.py`):** o Decorator é instanciado em `Acervo.__init__` e acionado por toda chamada a `Acervo.recommendations` (usada tanto por `/api/recomendar` quanto por `/api/questoes/{id}/recomendacoes`):

<!-- G018 -->
```python
        adaptador = AdaptadorAcervo(self.catalogo, self.by_id)
        self._sugestoes = SugestoesObservadas(
            SelecionarSugestoes(adaptador, adaptador), logging.getLogger("uvicorn.error")
        )
```

<!-- LINK:G018 -->[backend/acervo.py (linhas 144–147)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/acervo.py#L144-L147)<!-- /LINK:G018 -->

<!-- G019 -->
```python
    def recommendations(self, id_, excluir, limite):
        return self._sugestoes.recomendar(id_, excluir, limite)
```

<!-- LINK:G019 -->[backend/acervo.py (linhas 226–227)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/acervo.py#L226-L227)<!-- /LINK:G019 -->

3. **Health check (`backend/app.py`):** herdado do PI, o endpoint `GET /api/health` expõe o estado do acervo carregado e a integridade de hashes verificados na inicialização:

<!-- G021 -->
```python
    @app.get("/api/health")
    def health(request: Request):
        info = request.app.state.acervo.info
        return reply({"status": "ok", **info, "database": "sqlite"})
```

<!-- LINK:G021 -->[backend/app.py (linhas 97–100)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/backend/app.py#L97-L100)<!-- /LINK:G021 -->

## Limitações assumidas

Conforme Abreu (2026, pp. 153–154), observabilidade completa combina logs estruturados, métricas agregadas e rastreamento distribuído ligados por um identificador de correlação (`trace_id`/`request_id`). Nesta entrega implementamos logs estruturados locais no núcleo de seleção; métricas exportadas (Prometheus/OpenTelemetry), correlação ponta a ponta por requisição e uma sondagem ativa (`SELECT 1`) ao SQLite no `/api/health` ficam registradas como próximos passos para um ambiente de produção.
