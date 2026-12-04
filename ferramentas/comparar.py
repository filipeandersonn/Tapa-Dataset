"""Compara as contribuições em resultados/ com métricas que não dependem da máquina nem do motor.

Uso (na raiz do repositório, só biblioteca padrão do Python 3.8+):
    python ferramentas/comparar.py

Para cada contribuição (pasta em resultados/) lê resultados.csv e metadados.json, confere o formato e, quando há a
coluna `solucao`, confere cada solução com o gabarito (dados/solucoes.json). Depois calcula, para cada método:

* resolvidos entre os tabuleiros que exigem escolha de casas (resolve_so_com_propagacao = False), no total e por faixa
  de U;
* aceleração sobre a escolha simples da MESMA contribuição (mesma máquina e mesmo motor): média geométrica de
  tempo_escolha_simples ÷ tempo_método, nos tabuleiros em que os dois resolvem;
* redução de nós sobre a escolha simples da mesma contribuição (média geométrica de nós_simples ÷ nós_método);
* vitórias, empates e derrotas contra a escolha simples, por tempo (empate: até 5% ou até 10 ms de diferença).

Grava comparacao/resumo.md e comparacao/por_tabuleiro.csv.
"""
import csv
import json
import math
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BASE = "escolha_simples"
FAIXAS = ["1-30", "31-100", "101-200", "201+"]
OBRIGATORIAS = ["id", "metodo", "resolveu", "tempo_s"]
MARGEM, FOLGA = 1.05, 0.010


def booleano(v):
    return str(v).strip().lower() in ("true", "1", "sim", "yes")


def numero(v):
    try:
        return float(v) if str(v).strip() != "" else None
    except ValueError:
        return None


def ler_csv(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def media_geo(xs):
    xs = [x for x in xs if x and x > 0]
    return math.exp(sum(math.log(x) for x in xs) / len(xs)) if xs else None


def fmt(x, d=2):
    return "—" if x is None else f"{x:.{d}f}"


def main():
    attrs = {a["id"]: a for a in ler_csv(RAIZ / "dados" / "atributos.csv")}
    gabarito = json.loads((RAIZ / "dados" / "solucoes.json").read_text(encoding="utf-8"))
    exige = [i for i, a in attrs.items() if not booleano(a["resolve_so_com_propagacao"])]
    problemas, linhas_resumo, colunas = [], [], {}

    for pasta in sorted(p for p in (RAIZ / "resultados").iterdir() if p.is_dir()):
        nome = pasta.name
        arq = pasta / "resultados.csv"
        if not arq.exists():
            problemas.append(f"{nome}: falta resultados.csv")
            continue
        meta = json.loads((pasta / "metadados.json").read_text(encoding="utf-8")) if (pasta / "metadados.json").exists() else {}
        regs = ler_csv(arq)
        faltam = [c for c in OBRIGATORIAS if regs and c not in regs[0]]
        if faltam:
            problemas.append(f"{nome}: faltam as colunas {faltam}")
            continue
        dados = {}
        for r in regs:
            if r["id"] not in attrs:
                problemas.append(f"{nome}: tabuleiro desconhecido {r['id']}")
                continue
            ok = booleano(r["resolveu"])
            sol = (r.get("solucao") or "").strip()
            if ok and sol:
                if sol != gabarito[r["id"]]:
                    problemas.append(f"{nome}/{r['metodo']}: solução de {r['id']} difere do gabarito; contada como não resolvida")
                    ok = False
            dados[(r["metodo"], r["id"])] = {"ok": ok, "t": numero(r["tempo_s"]), "nos": numero(r.get("nos"))}
        metodos = sorted({m for m, _ in dados})
        if BASE not in metodos:
            problemas.append(f"{nome}: sem a linha de base '{BASE}'; acelerações não calculadas")
        for m in metodos:
            res = [i for i in exige if dados.get((m, i), {}).get("ok")]
            por_faixa = {f: (sum(1 for i in res if attrs[i]["faixa_U"] == f),
                             sum(1 for i in exige if attrs[i]["faixa_U"] == f)) for f in FAIXAS}
            acel = red = None
            v = e = d = 0
            if BASE in metodos:
                pares = [i for i in exige if dados.get((m, i), {}).get("ok") and dados.get((BASE, i), {}).get("ok")]
                acel = media_geo([dados[(BASE, i)]["t"] / dados[(m, i)]["t"] for i in pares
                                  if dados[(m, i)]["t"] and dados[(BASE, i)]["t"]])
                red = media_geo([dados[(BASE, i)]["nos"] / dados[(m, i)]["nos"] for i in pares
                                 if dados[(m, i)]["nos"] and dados[(BASE, i)]["nos"]])
                for i in exige:
                    a, b = dados.get((m, i), {}), dados.get((BASE, i), {})
                    if not a.get("ok") and not b.get("ok"):
                        continue
                    if a.get("ok") and not b.get("ok"):
                        v += 1
                    elif b.get("ok") and not a.get("ok"):
                        d += 1
                    else:
                        ta, tb = a["t"], b["t"]
                        if ta <= max(tb * MARGEM, tb + FOLGA) and tb <= max(ta * MARGEM, ta + FOLGA):
                            e += 1
                        elif ta < tb:
                            v += 1
                        else:
                            d += 1
            linhas_resumo.append((nome, m, len(res), por_faixa, acel, red, (v, e, d), meta.get("maquina", "")))
            colunas[f"{nome}:{m}"] = {i: dados.get((m, i)) for i in exige}

    sai = RAIZ / "comparacao"
    sai.mkdir(exist_ok=True)
    n = len(exige)
    md = ["# Comparação entre contribuições", "",
          f"Tabuleiros que exigem escolha de casas: **{n}** (os {len(attrs) - n} que a propagação resolve sozinha "
          "ficam de fora). Gerado por `ferramentas/comparar.py`.", "",
          "Aceleração e redução de nós são médias geométricas sobre a escolha simples da mesma contribuição, nos "
          "tabuleiros em que os dois resolvem (> 1 é melhor). V / E / D: vitórias, empates e derrotas por tempo contra a "
          "escolha simples (empate até 5% ou 10 ms; resolver quando a outra não resolve conta como vitória).", "",
          "| Contribuição | Método | Resolvidos | " + " | ".join(f"U {f}" for f in FAIXAS)
          + " | Aceleração | Redução de nós | V / E / D |",
          "|---|---|---|" + "---|" * len(FAIXAS) + "---|---|---|"]
    for nome, m, r, pf, acel, red, ved, _ in sorted(linhas_resumo, key=lambda x: (x[0], -x[2], -(x[4] or 0))):
        md.append(f"| {nome} | {m} | {r}/{n} | " + " | ".join(f"{a}/{b}" for a, b in pf.values())
                  + f" | {fmt(acel)}× | {fmt(red)}× | {ved[0]} / {ved[1]} / {ved[2]} |")
    if problemas:
        md += ["", "## Avisos", ""] + [f"- {p}" for p in problemas]
    (sai / "resumo.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    with open(sai / "por_tabuleiro.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        nomes = sorted(colunas)
        w.writerow(["id", "casas_livres_U", "faixa_U"] + [f"{c}:{x}" for c in nomes for x in ("resolveu", "tempo_s")])
        for i in exige:
            linha = [i, attrs[i]["casas_livres_U"], attrs[i]["faixa_U"]]
            for c in nomes:
                x = colunas[c][i]
                linha += [x["ok"] if x else "", x["t"] if x else ""]
            w.writerow(linha)
    print("\n".join(md))
    return 1 if any("faltam" in p or "falta " in p for p in problemas) else 0


if __name__ == "__main__":
    sys.exit(main())
