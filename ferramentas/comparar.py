"""Confere as contribuições em resultados/ e gera a comparação em comparacao/.

Uso (na raiz do repositório, só biblioteca padrão do Python 3.8+):
    python ferramentas/comparar.py

Para cada contribuição (pasta em resultados/, exceto as que começam com "_") lê resultados.csv e metadados.json,
confere o formato e, quando há a coluna `solucao`, confere cada solução com o gabarito (dados/solucoes.json).

Considera só os tabuleiros que exigem escolha de casas (resolve_so_com_propagacao = False em dados/tabuleiros.csv).
Para cada método calcula:
* resolvidos, no total e por faixa de U;
* tempo de solução: soma e mediana nos tabuleiros que todos os métodos da contribuição resolvem (valor absoluto:
  depende da máquina e do motor; compare entre contribuições com cuidado);
* em relação à escolha simples da MESMA contribuição (mesma máquina e motor), nos tabuleiros em que os dois resolvem:
  aceleração (média geométrica de tempo_simples ÷ tempo_método), redução de nós e de backtracks (média geométrica de
  simples ÷ método), custo por nó relativo (mediana de (tempo/nós do método) ÷ (tempo/nós da simples)) e vitórias,
  empates e derrotas por tempo (empate: até 5% ou 10 ms).

Grava comparacao/resumo.md e comparacao/por_tabuleiro.csv.
"""
import csv
import json
import math
import statistics as st
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BASE = "escolha_simples"
FAIXAS = ["1-30", "31-100", "101-200", "201+"]
OBRIGATORIAS = ["id", "metodo", "resolveu", "tempo_s"]
DETALHE = ["tempo_s", "nos", "backtracks", "decisoes", "tempo_por_no_ms"]
MARGEM, FOLGA = 1.05, 0.010


def booleano(v):
    return str(v).strip().lower() in ("true", "1", "sim", "yes", "verdadeiro")


def numero(v):
    try:
        return float(v) if v is not None and str(v).strip() != "" else None
    except ValueError:
        return None


def ler_csv(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def media_geo(xs):
    xs = [x for x in xs if x is not None and x > 0]
    return math.exp(sum(math.log(x) for x in xs) / len(xs)) if xs else None


def razoes(dados, m, pares, campo):
    out = []
    for i in pares:
        a, b = dados[(m, i)].get(campo), dados[(BASE, i)].get(campo)
        if a and b:
            out.append(b / a)
    return out


def fmt(x, d=2, suf=""):
    return "—" if x is None else f"{x:.{d}f}{suf}"


def tempo_txt(s):
    return "—" if s is None else (f"{s * 1000:.0f} ms" if s < 1 else f"{s:.1f} s" if s < 120 else f"{s / 60:.1f} min")


def main():
    tabs = {a["id"]: a for a in ler_csv(RAIZ / "dados" / "tabuleiros.csv")}
    gabarito = json.loads((RAIZ / "dados" / "solucoes.json").read_text(encoding="utf-8"))
    exige = [i for i, a in tabs.items() if not booleano(a["resolve_so_com_propagacao"])]
    problemas, resumo, colunas = [], [], {}

    for pasta in sorted(p for p in (RAIZ / "resultados").iterdir() if p.is_dir() and not p.name.startswith("_")):
        nome = pasta.name
        arq = pasta / "resultados.csv"
        if not arq.exists():
            problemas.append(f"{nome}: falta resultados.csv")
            continue
        if not (pasta / "metadados.json").exists():
            problemas.append(f"{nome}: falta metadados.json")
        regs = [r for r in ler_csv(arq) if (r.get("metodo") or "").strip()]
        faltam = [c for c in OBRIGATORIAS if regs and c not in regs[0]]
        if faltam:
            problemas.append(f"{nome}: faltam as colunas {faltam}")
            continue
        dados = {}
        for r in regs:
            if r["id"] not in tabs:
                problemas.append(f"{nome}: tabuleiro desconhecido {r['id']}")
                continue
            ok = booleano(r["resolveu"])
            sol = (r.get("solucao") or "").strip()
            if ok and sol and sol != gabarito[r["id"]]:
                problemas.append(f"{nome}/{r['metodo']}: solução de {r['id']} difere do gabarito; contada como não resolvida")
                ok = False
            d = {"ok": ok}
            for c in DETALHE:
                d[c] = numero(r.get(c))
            if d["tempo_por_no_ms"] is None and d["tempo_s"] and d["nos"]:
                d["tempo_por_no_ms"] = 1000 * d["tempo_s"] / d["nos"]
            dados[(r["metodo"], r["id"])] = d
        metodos = sorted({m for m, _ in dados})
        if BASE not in metodos:
            problemas.append(f"{nome}: sem a linha de base '{BASE}'; medidas relativas não calculadas")
        todos = [i for i in exige if all(dados.get((m, i), {}).get("ok") for m in metodos)]
        for m in metodos:
            res = [i for i in exige if dados.get((m, i), {}).get("ok")]
            pf = {f: (sum(1 for i in res if tabs[i]["faixa_U"] == f), sum(1 for i in exige if tabs[i]["faixa_U"] == f))
                  for f in FAIXAS}
            ts = [dados[(m, i)]["tempo_s"] for i in todos if dados[(m, i)]["tempo_s"] is not None]
            linha = {"contribuicao": nome, "metodo": m, "resolvidos": len(res), "faixas": pf, "comuns": len(todos),
                     "tempo_soma": sum(ts) if ts else None, "tempo_mediana": st.median(ts) if ts else None,
                     "acel": None, "red_nos": None, "red_bt": None, "custo_no": None, "ved": None}
            if BASE in metodos:
                pares = [i for i in exige if dados.get((m, i), {}).get("ok") and dados.get((BASE, i), {}).get("ok")]
                linha["acel"] = media_geo(razoes(dados, m, pares, "tempo_s"))
                linha["red_nos"] = media_geo(razoes(dados, m, pares, "nos"))
                linha["red_bt"] = media_geo([x for x in razoes(dados, m, pares, "backtracks")])
                cn = [1 / x for x in razoes(dados, m, pares, "tempo_por_no_ms")]
                linha["custo_no"] = st.median(cn) if cn else None
                v = e = d_ = 0
                for i in exige:
                    a, b = dados.get((m, i), {}), dados.get((BASE, i), {})
                    if not a.get("ok") and not b.get("ok"):
                        continue
                    if a.get("ok") and not b.get("ok"):
                        v += 1
                    elif b.get("ok") and not a.get("ok"):
                        d_ += 1
                    else:
                        ta, tb = a["tempo_s"], b["tempo_s"]
                        if ta <= max(tb * MARGEM, tb + FOLGA) and tb <= max(ta * MARGEM, ta + FOLGA):
                            e += 1
                        elif ta < tb:
                            v += 1
                        else:
                            d_ += 1
                linha["ved"] = (v, e, d_)
            resumo.append(linha)
            colunas[f"{nome}:{m}"] = {i: dados.get((m, i)) for i in exige}

    sai = RAIZ / "comparacao"
    sai.mkdir(exist_ok=True)
    n = len(exige)
    resumo.sort(key=lambda x: (x["contribuicao"], -x["resolvidos"], x["tempo_soma"] or 1e18))
    md = ["# Comparação entre contribuições", "",
          f"Tabuleiros que exigem escolha de casas: **{n}** (os {len(tabs) - n} que a propagação resolve sozinha ficam de "
          "fora). Gerado por `ferramentas/comparar.py`.", "",
          "## Resolvidos e tempo de solução", "",
          "Tempo somado e mediana por tabuleiro, nos tabuleiros que todos os métodos da contribuição resolvem. São "
          "valores absolutos: dependem da máquina e do motor (ver `metadados.json` de cada contribuição).", "",
          "| Contribuição | Método | Resolvidos | " + " | ".join(f"U {f}" for f in FAIXAS)
          + " | Tabuleiros comuns | Tempo somado | Mediana por tabuleiro |",
          "|---|---|---|" + "---|" * len(FAIXAS) + "---|---|---|"]
    for r in resumo:
        md.append(f"| {r['contribuicao']} | {r['metodo']} | {r['resolvidos']}/{n} | "
                  + " | ".join(f"{a}/{b}" for a, b in r["faixas"].values())
                  + f" | {r['comuns']} | {tempo_txt(r['tempo_soma'])} | {tempo_txt(r['tempo_mediana'])} |")
    md += ["", "## Em relação à escolha simples da mesma contribuição", "",
           "Medidas que não dependem da máquina nem do motor, nos tabuleiros em que o método e a escolha simples "
           "resolvem. Aceleração, redução de nós e redução de backtracks: médias geométricas de simples ÷ método (> 1 é "
           "melhor). Custo por nó: mediana de (tempo por nó do método) ÷ (tempo por nó da simples). V / E / D: "
           "vitórias, empates e derrotas por tempo (empate até 5% ou 10 ms; resolver quando a outra não resolve conta "
           "como vitória).", "",
           "| Contribuição | Método | Aceleração | Redução de nós | Redução de backtracks | Custo por nó | V / E / D |",
           "|---|---|---|---|---|---|---|"]
    for r in resumo:
        ved = " / ".join(map(str, r["ved"])) if r["ved"] else "—"
        md.append(f"| {r['contribuicao']} | {r['metodo']} | {fmt(r['acel'], suf='×')} | {fmt(r['red_nos'], suf='×')} | "
                  f"{fmt(r['red_bt'], suf='×')} | {fmt(r['custo_no'], suf='×')} | {ved} |")
    if problemas:
        md += ["", "## Avisos", ""] + [f"- {p}" for p in problemas]
    (sai / "resumo.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    with open(sai / "por_tabuleiro.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        nomes = sorted(colunas)
        campos = ["resolveu"] + DETALHE
        w.writerow(["id", "casas_livres_U", "faixa_U"] + [f"{c}:{x}" for c in nomes for x in campos])
        for i in exige:
            linha = [i, tabs[i]["casas_livres_U"], tabs[i]["faixa_U"]]
            for c in nomes:
                x = colunas[c][i] or {}
                linha += [x.get("ok", "")] + ["" if x.get(k) is None else round(x[k], 6) for k in DETALHE]
            w.writerow(linha)
    print("\n".join(md))
    return 1 if any("faltam" in p or "falta " in p for p in problemas) else 0


if __name__ == "__main__":
    sys.exit(main())
