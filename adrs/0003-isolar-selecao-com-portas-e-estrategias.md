# ADR 0003: isolar seleção e ordenação com portas estreitas, Adapter e Strategy

**Status:** proposto

**Contexto:** No código herdado do PI, `Acervo.recommendations` acessava diretamente chaves internas dos dicionários de catálogo e questões, enquanto `Dificuldade.recomendar` acoplava o ramo `usarDificuldade` diretamente à função `tri.ordenar_semelhantes`. Isso impedia testar a lógica de seleção sem carregar todo o acervo do disco e misturava responsabilidades distintas.

**Decisão:** Extrair o caso de uso `SelecionarSugestoes` atrás das portas `FonteSugestoes`, `Familias` e `Sugestoes`, traduzir o `Acervo` com `AdaptadorAcervo` (Adapter) e encapsular as políticas de ordenação sob o protocolo `Ordenacao` com `OrdemCatalogo` e `OrdemTRI` (Strategy).

**Alternativas consideradas:**

- Passar a instância inteira de `Acervo` para o domínio: descartada por manter acoplamento forte à carga de arquivos, mídia e taxonomia (violação de ISP e DIP).
- Manter apenas funções soltas com condicionais `if/else`: descartada por não estabelecer contratos verificáveis nem separar a fronteira de domínio da infraestrutura.

**Consequências:**

- Positivas: núcleo testável em memória sem HTTP/SQL/disco, função de aptidão AST garantindo zero importações de infraestrutura e estratégias substituíveis com contrato verificado.
- Negativas: aumento no número de classes e arquivos, indireção adicional e permanência do condicional de escolha no ponto de composição em `Dificuldade.recomendar`.

**PR de implementação:** <!-- PR2 -->[PR #2](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/2)<!-- /PR2 --> e <!-- PR3 -->[PR #3](https://github.com/italodsz/Gabaritei-Padroes-Arquitetura/pull/3)<!-- /PR3 -->
