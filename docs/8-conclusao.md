# 8. Conclusão e referências

## O que funcionou

- **Equivalência da seleção de sugestões:** a estratégia de extrair `SelecionarSugestoes`, `AdaptadorAcervo`, `Ordenacao` e `SugestoesObservadas` sem mexer nos pesos TRI nem no catálogo congelado preservou a seleção nos casos exercitados. A verificação incluiu **32.772 comparações** sobre todas as 2.731 referências do catálogo, **31 testes Python** (+ 5 subtestes) e **33 testes JavaScript**.
- **Verificação automatizada e objetiva:** a função de aptidão arquitetural por AST garantiu que `backend/recomendacao/api.py` não importe infraestrutura, e a combinação de Ruff, ESLint (45 regras), Prettier e GitHub Actions passou a verificar estilo e regressões cobertas pela suíte a cada PR.
- **Clareza arquitetural:** formalizar C4 (Apêndice B.4), ADRs (Capítulo 4) e trade-offs tornou explícitas decisões que antes existiam apenas de forma implícita no código do PI.

## O que não funcionou tão bem e limitações

- **Refatoração concentrada em um recorte:** para evitar risco ao aplicativo integrado do PI dentro do prazo da disciplina, `Acervo` e `Dificuldade.recomendar` (especialmente os modos `conjunto` e `aleatorio`) ainda preservam métodos longos e acoplamentos anteriores.
- **Duplicação controlada da matemática TRI:** a lógica TRI permanece duplicada entre `backend/tri.py` e `frontend/dificuldade.js` para permitir uso sem login; embora protegida por testes de paridade, exige manutenção sincronizada.
- **Observabilidade parcial:** temos logs JSON estruturados no núcleo de recomendação e `/api/health`, mas sem `request_id` propagado nem exportação de métricas/traces, e o `/api/health` ainda informa `"database": "sqlite"` sem executar uma consulta ativa de verificação no banco.
- **Concentração temporal do histórico:** por termos migrado o recorte para o repositório público da disciplina na reta final, os PRs concentraram-se em uma janela curta em vez de distribuídos ao longo de várias semanas.

## O que faríamos diferente

1. Iniciar o repositório público protegido com CI desde a primeira semana do semestre, registrando ADRs no momento em que cada decisão nasce (inclusive evoluindo e substituindo ADRs ao longo do projeto).
2. Estender o padrão `Strategy` também aos três modos de recomendação (`semelhante`, `conjunto`, `aleatorio`) de `Dificuldade.recomendar`, reduzindo o tamanho do método.
3. Adicionar `request_id` via middleware FastAPI e checagem ativa do SQLite no `/api/health`, além de habilitar `no-unused-vars` e `eqeqeq` no ESLint após higienizar o código JavaScript legado.

## Referências

- ABREU, Douglas Henrique Siqueira. *Estilos Arquiteturais de Software: guia de consulta*. Campinas: PUC-Campinas, 2026. Capítulos 2, 3, 4, 5, 7, 9, 11, 18 e Apêndice B. Disponível em: <https://puc-campinas.instructure.com/courses/94516/files?preview=4301067>.
- BROWN, Simon. *The C4 model for visualising software architecture*. [s. d.]. Disponível em: <https://c4model.com/>. Acesso em: 30 nov. 2026.
- ISO. *ISO/IEC 25010:2023 — Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model*. Genebra: ISO, 2023. Disponível em: <https://www.iso.org/standard/78176.html>.
- REFACTORING GURU. *Padrões de Projeto (Strategy, Adapter e Decorator)*. [s. d.]. Disponível em: <https://refactoring.guru/pt-br/design-patterns>. Acesso em: 30 nov. 2026.
- REFACTORING GURU. *Refatoração e Code Smells*. [s. d.]. Disponível em: <https://refactoring.guru/pt-br/refactoring>. Acesso em: 30 nov. 2026.
- EQUIPE GABARITEI. *Gabaritei — Projeto Integrador VI (repositório de origem)*. 2026. Disponível em: <https://github.com/italodsz/Gabaritei---PI-VI/tree/51ea4e2e21adfa82c8bdedeb578e712f0049a51c>. Acesso em: 30 nov. 2026.
