# 2. Atributos de qualidade

Seguindo Abreu (2026, §2.3–2.4, pp. 13–14) e a norma **ISO/IEC 25010:2023**, priorizamos **três atributos de qualidade** diretamente ligados aos riscos reais do Gabaritei. Para cada atributo explicitamos a justificativa em contraste com outros atributos, a decisão arquitetural vinculada (ADR) e o cenário/medida observável.

## Os três atributos priorizados

### 1. Manutenibilidade (Modificabilidade e Testabilidade)
- **Por que ele, e não Escalabilidade ou Portabilidade:** o projeto está em evolução acadêmica com equipe única e prazo curto; ainda não há tráfego concorrente alto que justifique escalar serviços separadamente, mas o código de recomendação já misturava chaves internas do JSON do acervo, regra de exclusão por família e observabilidade. Se o formato do catálogo ou a política de ordenação mudar, o risco principal hoje é quebrar código acoplado.
- **Decisões de arquitetura:** **ADR 0001** (manter monolito em camadas) e **ADR 0003** (isolar seleção atrás de portas estreitas `Protocol`, `AdaptadorAcervo` e `Ordenacao`).
- **Cenário e medida observável:** ao alterar o formato dos dicionários do acervo, o objetivo é limitar os ajustes na seleção à tradução em `backend/recomendacao/adaptador.py` (um arquivo no núcleo refatorado); o núcleo `backend/recomendacao/api.py` possui **0 importações** de FastAPI, SQLAlchemy, SQLite, logging ou `Acervo`, verificado automaticamente por teste AST a cada PR.

### 2. Confiabilidade (Integridade funcional e não regressão)
- **Por que ele, e não Desempenho sob alta carga:** o catálogo `titulo_area` e os parâmetros TRI foram validados e congelados no PI; otimizar latência em milissegundos não compensaria se uma refatoração alterasse silenciosamente a ordem ou o conjunto de questões recomendadas ao estudante.
- **Decisões de arquitetura:** **ADR 0002** (preservar dataset/catálogo verificados por SHA-256 e garantir equivalência funcional).
- **Cenário e medida observável:** ao executar a seleção extraída sobre **todas as 2.731 referências** do catálogo oficial, combinando 3 conjuntos de exclusão e 4 limites (`0, 1, 5, 50`), **100% das 32.772 comparações** devem coincidir exatamente com o comportamento legado, e os 33 testes Node, que incluem casos de paridade Python/JS devem passar com 0 falhas.

### 3. Segurança (Privacidade e proteção de dados)
- **Por que ele, e não Implantabilidade multi-região:** o Gabaritei armazena contas, senhas, sessões autenticadas, histórico de respostas e expõe rotas administrativas (`/api/dev/*`). Adicionar logs de observabilidade sem critério criaria risco imediato de vazar identificadores de alunos e padrões de resposta.
- **Decisões de arquitetura:** **ADR 0005** (instrumentação por Decorator sem identificadores pessoais) somada às proteções de origem/sessão já presentes em `backend/app.py` e `backend/contas.py`.
- **Cenário e medida observável:** em qualquer chamada a `SugestoesObservadas.recomendar` (sucesso ou exceção), 0 identificadores de aluno, questão de referência ou exclusões aparecem no payload JSON registrado; os testes de API de conta, origem e acesso dev passam com 0 falhas.

## Trade-off assumido (§2.4)

Seguindo a primeira lei da arquitetura (Abreu, 2026, §2.4, p. 14): **pioramos deliberadamente a escalabilidade horizontal independente e aceitamos contenção de escrita em SQLite, além de acrescentar indireção (mais classes e protocolos)** em `backend/recomendacao/`, **para ganhar manutenibilidade, testabilidade sem infraestrutura externa e baixo custo operacional**. Separar microsserviços ou adotar um banco distribuído daria autonomia de escala, mas aumentaria o risco de inconsistência e o custo de operação sem demanda comprovada.

## Evidências no código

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

<!-- G002 -->
```python
def test_equivalencia_em_todas_as_referencias_do_catalogo():
    acervo = Acervo(mostrar_imagens=False)
    for referencia in acervo.ids:
        candidatas = acervo.catalogo["recomendacoes"][referencia]
        for excluir in ([], candidatas[:2], [referencia, "inexistente"]):
            familias = {
                acervo.by_id[i]["familyId"]
                for i in excluir
                if i in acervo.by_id and acervo.by_id[i]["familyId"]
            }
            legado = [
                i for i in candidatas if i not in set(excluir) and acervo.by_id[i]["familyId"] not in familias
            ]
            for limite in (0, 1, 5, 50):
                assert acervo.recommendations(referencia, excluir, limite) == legado[:limite]
```

<!-- LINK:G002 -->[tests/test_arquitetura_recomendacao.py (linhas 19–33)](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/blob/5da95655c90008e7d2e247d64e182f9c46b8258b/tests/test_arquitetura_recomendacao.py#L19-L33)<!-- /LINK:G002 -->
