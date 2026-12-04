# Tapa-Dataset

Este repositório reúne **833 tabuleiros de Tapa** com gabarito, atributos de cada tabuleiro e um formato aberto para comparar métodos de resolução. Qualquer pessoa pode acrescentar os resultados do próprio método e comparar com os outros, sem depender da máquina nem do motor que usou.

Os tabuleiros são os mesmos que o frontend [Tapa-Puzzle-Frontend](https://github.com/filipeandersonn/Tapa-Puzzle-Frontend) usa em `assets/`. Os arquivos foram copiados sem nenhuma alteração.

## Estrutura

```
dados/
  boards.json               653 tabuleiros de repositórios públicos de quebra-cabeças (PPBench)
  boards-gridpuzzle.json    180 tabuleiros do gridpuzzle.com
  solucoes.json             gabarito de cada tabuleiro
  atributos.csv             atributos fixos de cada tabuleiro, inclusive U e a flag de propagação
resultados/
  <contribuicao>/           uma pasta por contribuição (pessoa, grupo ou implementação)
    resultados.csv          uma linha por tabuleiro e método, no formato padrão
    metadados.json          motor, máquina, limites e descrição dos métodos
comparacao/
  resumo.md                 tabela comparativa de todas as contribuições
  por_tabuleiro.csv         resultado e tempo de cada método em cada tabuleiro
ferramentas/
  comparar.py               confere as contribuições e gera comparacao/ (só biblioteca padrão do Python)
```

## Tabuleiros

`dados/boards.json` e `dados/boards-gridpuzzle.json` são listas de objetos com estes campos:

| Campo | Significado |
|---|---|
| `id` | Identificador único, usado em todos os outros arquivos |
| `width`, `height`, `area` | Dimensões e número de células |
| `sourceName`, `sourceUrl` | Autor ou site de origem e o endereço da publicação |
| `puzzlinkUrl` | O mesmo tabuleiro no puzz.link, quando existe |
| `clueCount` | Número de pistas |
| `numberRequiredMoves` / `difficulty` | Metadado da fonte (`boards.json` / `boards-gridpuzzle.json`) |
| `cells` | Células em ordem linha a linha. `type` é `clue` ou `unknown`; `label` traz os números da pista |

Os direitos sobre os tabuleiros são dos autores indicados em `sourceName` e `sourceUrl`.

**Gabarito (`dados/solucoes.json`):** para cada `id`, uma sequência de `0` e `1` em ordem linha a linha, com `1` = casa preta e `0` = casa branca (as pistas são sempre brancas). Todos os gabaritos foram conferidos por um validador das regras. Se o seu método encontrar uma solução válida diferente do gabarito, avise numa issue.

## Atributos (`dados/atributos.csv`)

| Coluna | Significado |
|---|---|
| `id`, `conjunto` | Identificador; `ppbench` ou `gridpuzzle` |
| `fonte`, `url_fonte`, `url_puzzlink` | Origem do tabuleiro |
| `largura`, `altura`, `area`, `pistas` | Dimensões e número de pistas |
| `casas_livres_U` | **U**: quantas casas continuam desconhecidas depois da propagação inicial, antes de qualquer escolha |
| `resolve_so_com_propagacao` | **`True` quando U = 0**: a propagação sozinha resolve o tabuleiro, e nenhum método precisa escolher casas. **`False`**: é preciso escolher casas (busca) |
| `faixa_U` | `0`, `1-30`, `31-100`, `101-200` ou `201+` |
| `grupo_selecao_llm` | Papel no nosso trabalho: `treino_validacao` (usado para escolher as funções da LLM), `teste_414` (teste final) ou `nunca_usado` |

**Como U foi calculado:** com a propagação determinística da contribuição `tapaevolve-ac3`, aplicando até o ponto fixo:
- revisão das pistas (AC-3: para cada pista, só os padrões compatíveis com as casas já decididas);
- a regra que proíbe blocos pretos 2×2;
- a conectividade das casas pretas (Tarjan).

Uma propagação mais fraca deixa mais casas livres, e uma mais forte, menos. Por isso U e a flag são atributos de referência: servem para separar os tabuleiros e montar faixas iguais para todos, e não medem o seu motor. A flag separa os 140 tabuleiros que não testam a heurística dos 693 que testam.

## Métricas: o que se compara entre contribuições

Tempo, nós e backtracks dependem da máquina, da linguagem e da força da propagação, e por isso não se comparam diretamente entre contribuições. A comparação usa medidas relativas, calculadas dentro de cada contribuição.

| Métrica | Agnóstica? | Como |
|---|---|---|
| Resolvidos | Sim | Quantos dos 693 tabuleiros que exigem escolha o método resolve. Com a coluna `solucao`, cada solução é conferida com o gabarito |
| Aceleração sobre a escolha simples | Sim | Média geométrica de tempo_escolha_simples ÷ tempo_método, com as duas medidas na mesma máquina e no mesmo motor, nos tabuleiros em que os dois resolvem |
| Redução de nós sobre a escolha simples | Sim | Média geométrica de nós_escolha_simples ÷ nós_método no mesmo motor: mede o quanto a regra de escolha encurta a busca |
| Vitórias / empates / derrotas | Sim | Por tabuleiro, contra a escolha simples da mesma contribuição (empate quando a diferença fica em até 5% ou 10 ms) |
| Tempo, nós e backtracks absolutos | Não | Ficam como contexto, junto com `metadados.json` |

A **escolha simples** é a linha de base comum: decide sempre a primeira casa desconhecida, em ordem linha a linha, sem nenhum cálculo de heurística. Como ela roda no motor e na máquina de cada contribuição, a razão com ela cancela essas diferenças e isola o efeito da regra de escolha.

## Como contribuir

1. Crie a pasta `resultados/<nome-da-sua-contribuicao>/`.
2. Rode seus métodos e também a escolha simples, na mesma máquina e no mesmo motor, de preferência nos 833 tabuleiros (no mínimo, nos 693 com `resolve_so_com_propagacao = False`).
3. Grave `resultados.csv` com uma linha por tabuleiro e método:

   | Coluna | Obrigatória | Conteúdo |
   |---|---|---|
   | `id` | sim | `id` do tabuleiro |
   | `metodo` | sim | Nome curto do método. A linha de base deve se chamar `escolha_simples` |
   | `resolveu` | sim | `True` ou `False`, dentro do seu limite |
   | `tempo_s` | sim | Tempo em segundos (de preferência a mediana de repetições) |
   | `nos` | recomendada | Nós da árvore de busca |
   | `backtracks` | recomendada | Retrocessos |
   | `solucao` | recomendada | A solução encontrada, no formato do gabarito. Sem ela, `resolveu` é aceito como declarado |

   Outras colunas podem ser acrescentadas livremente.
4. Grave `metadados.json` descrevendo o motor de propagação, a linguagem, a máquina, como o tempo foi medido, os limites (tempo ou nós) e cada método. Use `resultados/tapaevolve-ac3/metadados.json` como modelo.
5. Rode `python ferramentas/comparar.py`, confira os avisos e envie um pull request com a sua pasta e a `comparacao/` atualizada.

## Comparação atual (`comparacao/resumo.md`)

| Contribuição | Método | Resolvidos (de 693) | Aceleração | Redução de nós | V / E / D |
|---|---|---|---|---|---|
| tapaevolve-ac3 | hibrido | 692 | 1,04× | 1,05× | 39 / 635 / 18 |
| tapaevolve-ac3 | llm_heavy | 692 | 0,38× | 6,29× | 55 / 161 / 476 |
| tapaevolve-ac3 | llm_light | 687 | 0,88× | 2,00× | 109 / 416 / 164 |
| tapaevolve-ac3 | escolha_simples | 686 | 1,00× | 1,00× | 0 / 686 / 0 |

**Como ler:**
- **LLM heavy:** reduz a árvore em 6,3× no tabuleiro típico, mas cada nó custa mais (ela testa preto e branco em cada casa), e por isso é mais lenta que a escolha simples em quase 70% dos tabuleiros.
- **Híbrido:** empata com a escolha simples na maioria dos tabuleiros, porque nesses ela faz a mesma busca. Ganha e resolve os tabuleiros em que a escolha simples explode.

## Contribuição `tapaevolve-ac3`

| Método | Regra de escolha |
|---|---|
| `escolha_simples` | Primeira casa desconhecida, em ordem linha a linha |
| `llm_light` | Função gerada por LLM, sem sondagem: `6 * clue_pressure / (1 + clue_pressure) - two_by_two_pressure + 5 * component_bridge` |
| `llm_heavy` | Função gerada por LLM, com sondagem (testa preto e branco em cada casa e mede impacto e contradições); a expressão está abaixo |
| `hibrido` | Escolha simples por até 2 s; se não resolver, a `llm_heavy` recomeça do zero |

```
100 * (board_area + 1) * (contradiction_black + contradiction_white)
+ (10 * (impact_white if contradiction_black > contradiction_white else impact_black)
   + 3 * clue_pressure + two_by_two_pressure + 2 * component_bridge
   if contradiction_black + contradiction_white > 0
   else 8 * max(impact_black, impact_white) + 2 * balance + 3 * clue_pressure
        + two_by_two_pressure + 2 * component_bridge)
```

**Como foi medido:**
- **Busca e propagação:** busca em profundidade com a propagação descrita em "Atributos".
- **Tempo:** decorrido, num processo novo por resolução, com os quatro métodos de cada tabuleiro na mesma rodada. O processo ficou fixado nos núcleos de desempenho (Intel i7-12700H).
- **Repetições:** mediana de 3 nos 414 tabuleiros de teste e nos 107 pequenos, e 1 nos demais.
- **Limite:** sem tempo máximo; cada resolução vai até resolver ou até 1 milhão de nós. A exceção é o `tapa-bakpao-puz-44x44`, em que a heavy e o híbrido pararam em 600 s.
- **Conferência:** todas as soluções conferem com o gabarito.

**Colunas a mais em `resultados/tapaevolve-ac3/resultados.csv`:**

| Coluna | Significado |
|---|---|
| `confere_gabarito` | Solução conferida com o gabarito |
| `motivo_parada` | `resolveu`, `limite_nos` ou `limite_tempo` |
| `tempo_min_s`, `tempo_max_s`, `repeticoes` | Dispersão entre as repetições |
| `origem_backtracks` | Como os backtracks foram obtidos:<br>`contagem`: contados à parte e conferidos com os nós;<br>`recontado_por_fase`: no híbrido, recontados a partir dos nós de cada fase;<br>`igual_escolha_simples`: no híbrido que não passou para a heavy, os mesmos da escolha simples |
| `passou_para_heavy` | Só para o híbrido: se a escolha simples não resolveu em 2 s e a heavy entrou |

O arquivo `metricas_por_tabuleiro.csv` traz as mesmas medições lado a lado, uma linha por tabuleiro.
