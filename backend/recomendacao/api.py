"""Casos de uso e estratégias de ordenação, sem HTTP, SQL ou arquivos."""

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from typing import Protocol

from backend import tri


class FonteSugestoes(Protocol):
    def candidatas(self, referencia: str) -> Sequence[str]: ...


class Familias(Protocol):
    def familia(self, questao_id: str) -> str | None: ...


class Sugestoes(Protocol):
    def recomendar(self, referencia: str, excluir: Iterable[str], limite: int) -> list[str]: ...


class Ordenacao(Protocol):
    def ordenar(self, ids: Sequence[str]) -> list[str]: ...


class OrdemCatalogo:
    def ordenar(self, ids: Sequence[str]) -> list[str]:
        return list(ids)


@dataclass(frozen=True)
class OrdemTRI:
    chance_de: Callable[[str], float | None]
    alvo: float
    config: dict

    def ordenar(self, ids: Sequence[str]) -> list[str]:
        return tri.ordenar_semelhantes(ids, self.chance_de, self.alvo, self.config)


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
