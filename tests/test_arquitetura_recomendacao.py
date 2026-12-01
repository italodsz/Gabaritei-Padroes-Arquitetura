"""Contratos e equivalência da refatoração, sem novos treinamentos."""

import ast
import io
import json
import logging
from pathlib import Path

import pytest

from backend import tri
from backend.acervo import Acervo
from backend.dificuldade import CONFIG
from backend.recomendacao.adaptador import AdaptadorAcervo
from backend.recomendacao.api import OrdemCatalogo, OrdemTRI, SelecionarSugestoes
from backend.recomendacao.observabilidade import SugestoesObservadas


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


@pytest.mark.parametrize("alvo", [0.65, 0.75, 0.85])
def test_estrategia_tri_delega_sem_alterar_resultado(alvo):
    ids = [str(i) for i in range(35)]
    chances = {i: None if int(i) % 7 == 0 else 0.1 + (int(i) % 9) / 10 for i in ids}
    assert OrdemTRI(chances.get, alvo, CONFIG).ordenar(ids) == tri.ordenar_semelhantes(
        ids, chances.get, alvo, CONFIG
    )
    assert OrdemCatalogo().ordenar(ids) == ids


def test_substituicao_das_estrategias_preserva_contrato_e_entrada():
    ids = ["a", "b", "c"]
    for estrategia in (OrdemCatalogo(), OrdemTRI(lambda _: None, 0.75, CONFIG)):
        resultado = estrategia.ordenar(ids)
        assert sorted(resultado) == sorted(ids)
        assert ids == ["a", "b", "c"]
        assert isinstance(resultado, list)
        assert estrategia.ordenar([]) == []


def test_decorator_preserva_resultado_erro_e_nao_expoe_ids():
    saida = io.StringIO()
    logger = logging.Logger("teste")
    logger.addHandler(logging.StreamHandler(saida))
    adaptador = AdaptadorAcervo(
        {"recomendacoes": {"referencia-secreta": ["candidata-secreta"]}},
        {"candidata-secreta": {"familyId": "f"}},
    )
    servico = SelecionarSugestoes(adaptador, adaptador)
    observado = SugestoesObservadas(servico, logger)
    assert observado.recomendar("referencia-secreta", [], 5) == ["candidata-secreta"]
    with pytest.raises(KeyError):
        observado.recomendar("ausente", [], 5)
    logs = [json.loads(linha) for linha in saida.getvalue().splitlines()]
    assert [linha["estado"] for linha in logs] == ["ok", "erro"]
    assert "secreta" not in saida.getvalue()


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
