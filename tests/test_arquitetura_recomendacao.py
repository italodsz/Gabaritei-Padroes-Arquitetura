"""Contratos e equivalência da refatoração, sem novos treinamentos."""

import ast
from pathlib import Path

from backend.acervo import Acervo
from backend.recomendacao.adaptador import AdaptadorAcervo
from backend.recomendacao.api import SelecionarSugestoes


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


def test_familia_excluida_e_ordem_preservada():
    adaptador = AdaptadorAcervo(
        {"recomendacoes": {"ref": ["a", "b", "c"]}},
        {"a": {"familyId": "F"}, "b": {"familyId": "F"}, "c": {"familyId": "G"}},
    )
    servico = SelecionarSugestoes(adaptador, adaptador)
    assert servico.recomendar("ref", ["a"], 5) == ["c"]
    assert servico.recomendar("ref", [], 2) == ["a", "b"]


def test_dominio_nao_importa_http_sql_logging_ou_acervo():
    caminho = Path(__file__).resolve().parents[1] / "backend/recomendacao/api.py"
    arvore = ast.parse(caminho.read_text(encoding="utf-8"))
    imports = []
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            imports.extend(alias.name for alias in no.names)
        elif isinstance(no, ast.ImportFrom):
            imports.append(no.module or "")
    assert not any(
        termo in nome
        for nome in imports
        for termo in ("fastapi", "sqlalchemy", "sqlite", "logging", "acervo", "observabilidade")
    )
