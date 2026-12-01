"""Consulta o Gabaritei real com banco temporário, sem dados de estudantes reais."""

import json
import logging
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from backend.app import criar_app  # noqa: E402


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    with tempfile.TemporaryDirectory() as pasta:
        with TestClient(criar_app(Path(pasta) / "demo.db")) as cliente:
            acervo = cliente.app.state.acervo
            referencia = next(i for i in acervo.by_id if len(acervo.catalogo["recomendacoes"][i]) >= 5)
            comparacao = []
            for usar in (False, True):
                resposta = cliente.post(
                    "/api/recomendar",
                    json={
                        "modo": "semelhante",
                        "questaoRef": referencia,
                        "limite": 5,
                        "usarDificuldade": usar,
                    },
                )
                resposta.raise_for_status()
                dados = resposta.json()
                comparacao.append(
                    {
                        "usarDificuldade": usar,
                        "meta": dados["meta"],
                        "top5": [
                            {
                                **item,
                                "area": acervo.by_id[item["id"]]["sourceArea"],
                                "tema": acervo.catalogo["questoes"][item["id"]]["titulo"],
                                "tri": acervo.by_id[item["id"]]["tri"],
                            }
                            for item in dados["itens"]
                        ],
                    }
                )
            print(
                json.dumps(
                    {
                        "natureza": "consulta real ao catálogo; perfil inicial sem aluno real",
                        "referencia": referencia,
                        "catalogo": acervo.info,
                        "comparacao": comparacao,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )


if __name__ == "__main__":
    main()
