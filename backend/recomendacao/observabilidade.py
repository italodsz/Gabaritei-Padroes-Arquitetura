"""Decorator: mede a seleção sem registrar IDs de aluno, questão ou exclusões."""

import json
import logging
from collections.abc import Iterable
from time import perf_counter

from .api import Sugestoes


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
