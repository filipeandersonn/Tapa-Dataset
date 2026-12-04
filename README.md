# Tapa-Dataset

Este repositório reúne os **833 tabuleiros de Tapa** usados no trabalho e uma tabela com as principais métricas de cada tabuleiro em cada método de resolução, para comparação.

Os tabuleiros são os mesmos que o frontend [Tapa-Puzzle-Frontend](https://github.com/filipeandersonn/Tapa-Puzzle-Frontend) usa em `assets/`. Os arquivos foram copiados sem nenhuma alteração.

## Estrutura

```
dados/
  boards.json                653 tabuleiros de repositórios públicos de quebra-cabeças
  boards-gridpuzzle.json     180 tabuleiros do gridpuzzle.com
metricas/
  metricas_por_tabuleiro.csv uma linha por tabuleiro (833), com as métricas dos quatro métodos lado a lado
  metricas_por_metodo.csv    uma linha por tabuleiro e método (3.332), com mais detalhes
  resumo_692.csv             totais por método (resumo abaixo)
```

## Formato dos tabuleiros (`dados/*.json`)

Cada arquivo é uma lista de objetos com estes campos:

| Campo | Significado |
|---|---|
| `id` | Identificador único (o mesmo das tabelas de métricas) |
| `width`, `height`, `area` | Dimensões e número de células |
| `sourceName`, `sourceUrl` | Autor ou site de origem e o endereço da publicação |
| `puzzlinkUrl` | O mesmo tabuleiro no puzz.link, quando existe |
| `clueCount` | Número de pistas |
| `numberRequiredMoves` / `difficulty` | Metadado da fonte (`boards.json` / `boards-gridpuzzle.json`) |
| `cells` | Células em ordem linha a linha. Cada célula tem `type` e `label` (os números da pista, quando é uma pista) |

Os direitos sobre os tabuleiros são dos autores indicados em `sourceName` e `sourceUrl`.

## Métodos comparados

Os quatro métodos usam a mesma busca em profundidade, o mesmo motor de propagação (determinístico, AC-3 nas pistas, regra 2×2 e conectividade por Tarjan) e o mesmo validador. Eles diferem só na regra que escolhe a próxima casa a decidir.

| Coluna | Método | Regra de escolha |
|---|---|---|
| `escolha_simples` | Escolha simples | A primeira casa desconhecida, em ordem linha a linha |
| `llm_light` | LLM light | Função gerada por LLM, sem sondagem: `6 * clue_pressure / (1 + clue_pressure) - two_by_two_pressure + 5 * component_bridge` |
| `llm_heavy` | LLM heavy | Função gerada por LLM, com sondagem: para cada casa, testa preto e branco e mede o impacto e as contradições (expressão abaixo) |
| `hibrido` | Híbrido | Escolha simples por até 2 s; se não resolver, a LLM heavy recomeça do zero |

Expressão da LLM heavy:

```
100 * (board_area + 1) * (contradiction_black + contradiction_white)
+ (10 * (impact_white if contradiction_black > contradiction_white else impact_black)
   + 3 * clue_pressure + two_by_two_pressure + 2 * component_bridge
   if contradiction_black + contradiction_white > 0
   else 8 * max(impact_black, impact_white) + 2 * balance + 3 * clue_pressure
        + two_by_two_pressure + 2 * component_bridge)
```

As variáveis das funções da LLM são calculadas por tabelas, uma vez por nó. Esse cálculo toma as mesmas decisões que o original.

## Como as métricas foram medidas

- **Tempo:** decorrido, num processo novo por resolução. Os quatro métodos de cada tabuleiro rodaram na mesma rodada, com o processo fixado nos núcleos de desempenho do processador (Intel i7-12700H).
- **Repetições:** 3 nos 414 tabuleiros de teste e nos 107 pequenos fora deles; 1 nos 312 de U alto. Cada tabela traz a mediana.
- **Limite:** sem timeout. Cada resolução vai até resolver ou até 1 milhão de nós. A exceção é o `tapa-bakpao-puz-44x44`: a heavy e o híbrido pararam no timeout de 600 s e não foram refeitos (a projeção era de semanas).
- **Backtracks:**
  - escolha simples, heavy e light: contados à parte, sem medir tempo, e conferidos com os nós da rodada (`origem_backtracks = contagem`);
  - híbrido: recontados a partir dos nós de cada fase (`recontado_por_fase`);
  - nos tabuleiros em que o híbrido não passou para a heavy e que ficaram fora daquela recontagem, são os mesmos da escolha simples, que faz a mesma busca (`igual_escolha_simples`).
  - Ficam vazios quando o método não resolveu.
- **U (`casas_livres_U`):** casas que continuam livres depois da propagação inicial. Com U = 0, a propagação sozinha resolve o tabuleiro.

## Resumo (`metricas/resumo_692.csv`)

O **ranking** usa 692 tabuleiros: os 833 menos os 140 com U = 0 (que nenhum método precisa decidir) e menos o `tapa-bakpao-puz-44x44`. As somas são dos 684 tabuleiros que os quatro métodos resolvem.

| Método | Resolvidos (de 692) | Nós | Backtracks | Tempo somado | Mediana por tabuleiro |
|---|---|---|---|---|---|
| Híbrido | 692 | 308.215 | 298.970 | 1,51 min | 17,4 ms |
| LLM heavy | 692 | 7.701 | 2.687 | 2,44 min | 59,7 ms |
| LLM light | 687 | 264.851 | 258.564 | 4,82 min | 22,0 ms |
| Escolha simples | 686 | 2.958.491 | 2.949.240 | 13,84 min | 17,7 ms |

**Sobre "quem foi mais rápido":** `mais_rapido` aponta o menor tempo entre os métodos que resolveram, mas a maioria dos tabuleiros leva dezenas de milissegundos e os métodos empatam dentro do ruído. A coluna `empatados_ate_5pct_ou_10ms` lista todos os que ficaram a até 5% ou 10 ms do melhor, que é o critério de empate do ranking.

## Dicionário das colunas

### `metricas_por_tabuleiro.csv`

| Coluna | Significado |
|---|---|
| `id`, `fonte`, `url_fonte`, `url_puzzlink` | Identificação e origem do tabuleiro |
| `largura`, `altura`, `area`, `pistas` | Dimensões e número de pistas |
| `casas_livres_U`, `faixa_U` | U e a faixa (U ≤ 30, 31–100, 101–200, ≥ 201) |
| `grupo` | Papel na seleção das funções da LLM: `treino_validacao` (usado para escolher as funções), `teste_414` (teste final) ou `nunca_usado` |
| `no_ranking_692` | Se o tabuleiro entra no ranking dos 692 |
| `os_quatro_resolvem` | Se os quatro métodos resolvem o tabuleiro (é calculado só para os tabuleiros do ranking) |
| `<método>_resolveu` | Se resolveu dentro de 1 milhão de nós |
| `<método>_nos` | Nós da árvore de busca (mediana) |
| `<método>_backtracks` | Retrocessos da busca |
| `<método>_tempo_s` | Tempo decorrido em segundos (mediana) |
| `mais_rapido`, `empatados_ate_5pct_ou_10ms` | Ver o resumo |

### `metricas_por_metodo.csv`

Traz as mesmas métricas em formato longo, com estas colunas a mais:

| Coluna | Significado |
|---|---|
| `motivo_parada` | `resolveu`, `limite_1M_nos` ou `timeout_600s` |
| `origem_backtracks` | Como os backtracks foram obtidos |
| `tempo_min_s`, `tempo_max_s`, `repeticoes` | Dispersão entre as repetições |
| `tempo_por_no_ms` | Tempo dividido pelos nós |
| `razao_tempo_vs_escolha_simples` | Tempo do método dividido pelo da escolha simples, no mesmo tabuleiro |
| `passou_para_heavy` | Só para o híbrido: se a escolha simples não resolveu em 2 s e a heavy entrou |
