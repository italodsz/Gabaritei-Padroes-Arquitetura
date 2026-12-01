// Compara AST dos arquivos JavaScript alterados com a base do trabalho.
// Executar em checkout Git após npm ci; não modifica arquivos nem histórico.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import * as espree from "espree";

const raiz = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const base = process.argv[2];
if (!base) {
  console.error(
    "Informe o hash da base importada: node scripts_disciplina/auditar_formatacao.mjs HASH_DA_BASE",
  );
  process.exit(2);
}
const arquivos = execFileSync(
  "git",
  ["-c", "core.quotepath=false", "diff", "--name-only", "--diff-filter=M", base],
  {
    cwd: raiz,
    encoding: "utf8",
  },
)
  .trim()
  .split("\n")
  .filter((p) => /\.(m?js)$/.test(p));
const limpar = (objeto) =>
  JSON.stringify(objeto, (chave, valor) =>
    ["start", "end", "loc", "range", "raw"].includes(chave) ? undefined : valor,
  );
const comparar = (codigo) =>
  limpar(
    espree.parse(codigo, {
      ecmaVersion: "latest",
      sourceType: "module",
    }),
  );
const resultados = arquivos.map((arquivo) => {
  const antes = execFileSync("git", ["show", `${base}:${arquivo}`], { cwd: raiz, encoding: "utf8" });
  const depois = fs.readFileSync(path.join(raiz, arquivo), "utf8");
  return { arquivo, astIgual: comparar(antes) === comparar(depois) };
});
const destino = path.join(raiz, "evidencias_disciplina", "formatacao_js.json");
fs.mkdirSync(path.dirname(destino), { recursive: true });
fs.writeFileSync(destino, JSON.stringify({ base, resultados }, null, 2));
console.log(
  `${resultados.length} arquivos JavaScript comparados; diferenças AST: ${resultados.filter((r) => !r.astIgual).length}`,
);
process.exitCode = resultados.some((r) => !r.astIgual) ? 1 : 0;
