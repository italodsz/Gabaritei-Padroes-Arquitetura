"""Substitui automaticamente os links permanentes (por SHA) e os links dos PRs no README, nos documentos e nos ADRs."""

import argparse
import json
import re
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repositorio", default="italodsz/Gabaritei-Padroes-Arquitetura")
    parser.add_argument(
        "--sha",
        required=True,
        help="SHA completo de 40 caracteres do commit do PR 04 (feat/decorator-observabilidade)",
    )
    for indice, titulo in enumerate(
        (
            "padronização e CI",
            "Adapter e seleção",
            "Strategy de ordenação",
            "Decorator de observabilidade",
            "ADRs e diagramas",
            "documentação final",
        ),
        start=1,
    ):
        parser.add_argument(f"--pr{indice}", type=int, required=True, help=f"Número do PR de {titulo}")
    parser.add_argument(
        "--aceitar-adrs",
        action="store_true",
        help="Atualiza o status dos ADRs de proposto para aceito",
    )
    args = parser.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repositorio):
        parser.error("use DONO/REPOSITORIO")
    if not re.fullmatch(r"[a-fA-F0-9]{40}", args.sha):
        parser.error("informe o SHA completo de 40 caracteres")

    raiz = Path(__file__).resolve().parents[1]
    citacoes = json.loads((raiz / "scripts_disciplina/citacoes.json").read_text(encoding="utf-8"))

    # 1. Conferir todas as citações contra o SHA informado
    urls = {}
    for item in citacoes:
        retorno = subprocess.run(
            ["git", "show", f"{args.sha}:{item['arquivo']}"],
            cwd=raiz,
            capture_output=True,
            encoding="utf-8",
        )
        if retorno.returncode != 0:
            parser.error(f"não foi possível ler {args.sha}:{item['arquivo']} no Git local")
        trecho = "\n".join(retorno.stdout.splitlines()[item["inicio"] - 1 : item["fim"]])
        if trecho != item["trecho"]:
            parser.error(f"citação {item['id']} ({item['arquivo']}) diverge do commit {args.sha}")
        url = (
            f"https://github.com/{args.repositorio}/blob/{args.sha}/{item['arquivo']}"
            f"#L{item['inicio']}-L{item['fim']}"
        )
        urls[item["id"]] = f"[{item['arquivo']} (linhas {item['inicio']}–{item['fim']})]({url})"

    numeros = [getattr(args, f"pr{i}") for i in range(1, 7)]
    if any(numero < 1 for numero in numeros) or len(set(numeros)) != len(numeros):
        parser.error("informe seis n?meros de PR positivos e distintos")

    docs_atualizados = 0
    adrs_atualizados = 0
    docs = [raiz / "README.md", *sorted((raiz / "docs").glob("[1-8]-*.md"))]
    adrs = sorted((raiz / "adrs").glob("000*.md"))
    for md in [*docs, *adrs]:
        texto = md.read_text(encoding="utf-8")
        novo = texto
        for cid, link_md in urls.items():
            padrao = re.compile(rf"<!-- LINK:{cid} -->.*?<!-- /LINK:{cid} -->", re.S)
            novo = padrao.sub(f"<!-- LINK:{cid} -->{link_md}<!-- /LINK:{cid} -->", novo)
        for indice, numero in enumerate(numeros, start=1):
            chave = f"PR{indice}"
            url = f"https://github.com/{args.repositorio}/pull/{numero}"
            padrao = re.compile(rf"<!-- {chave} -->.*?<!-- /{chave} -->", re.S)
            novo = padrao.sub(f"<!-- {chave} -->[PR #{numero}]({url})<!-- /{chave} -->", novo)
        if md in adrs and args.aceitar_adrs:
            novo = novo.replace("**Status:** proposto", "**Status:** aceito")
        if novo != texto:
            md.write_text(novo, encoding="utf-8", newline="\n")
            if md in adrs:
                adrs_atualizados += 1
            else:
                docs_atualizados += 1

    print(
        f"OK: {len(urls)} citações conferidas em {args.sha[:10]}; "
        f"{docs_atualizados} docs e {adrs_atualizados} ADRs atualizados."
    )


if __name__ == "__main__":
    main()
