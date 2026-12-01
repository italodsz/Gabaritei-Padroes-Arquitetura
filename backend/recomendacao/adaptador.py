"""Adapter do acervo existente para as portas estreitas da seleção."""

from collections.abc import Mapping, Sequence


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
