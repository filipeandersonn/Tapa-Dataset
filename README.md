# Tapa-Dataset

Este repositório reúne **833 tabuleiros de Tapa**, com gabarito e metadados, e um formato aberto para registrar e comparar resultados de métodos de resolução.

O repositório tem duas partes:

1. **Dataset (fixo, igual para todos):** os tabuleiros, o gabarito e uma tabela com todos os metadados de cada tabuleiro.
2. **Resultados (aberto):** cada pessoa ou grupo registra, numa pasta própria, as medições dos seus métodos em cada tabuleiro, com o tempo de solução como medida principal. Um script junta todas as contribuições numa comparação.

Os tabuleiros são os mesmos que o frontend [Tapa-Puzzle-Frontend](https://github.com/filipeandersonn/Tapa-Puzzle-Frontend) usa em `assets/`. Os arquivos foram copiados sem nenhuma alteração.

## Estrutura

```
dados/                        PARTE FIXA
  boards.json                 653 tabuleiros de repositórios públicos de quebra-cabeças (PPBench)
  boards-gridpuzzle.json      180 tabuleiros do gridpuzzle.com
  tabuleiros.csv              metadados de cada tabuleiro (uma linha por tabuleiro)
  solucoes.json               gabarito
modelo/
  resultados_modelo.csv       planilha em branco no formato padrão, com os 833 ids
  metadados_modelo.json       modelo da descrição da contribuição
resultados/                   PARTE ABERTA: uma pasta por contribuição
  tapaevolve-ac3/
    resultados.csv            medições de cada método em cada tabuleiro
    metadados.json            motor, máquina, limites e métodos
comparacao/                   gerado por ferramentas/comparar.py
  resumo.md                   tabela comparativa de todas as contribuições
  por_tabuleiro.csv           tempo, nós, backtracks... de cada método em cada tabuleiro, lado a lado
ferramentas/
  comparar.py                 confere as contribuições e gera comparacao/ (só biblioteca padrão do Python)
```

## Parte fixa: tabuleiros e metadados

### `dados/tabuleiros.csv`

Uma linha por tabuleiro, com tudo o que pertence ao tabuleiro e não depende de método:

| Coluna | Significado |
|---|---|
| `id` | Identificador único, usado em todos os arquivos |
| `conjunto` | `ppbench` ou `gridpuzzle` |
| `fonte`, `url_fonte`, `url_puzzlink` | Autor ou site de origem, endereço da publicação e o tabuleiro no puzz.link (quando existe) |
| `largura`, `altura`, `area` | Dimensões e número de células |
| `pistas`, `densidade_pistas` | Número de pistas e pistas ÷ área |
| `casas_desconhecidas_iniciais` | Área menos as pistas: as casas a pintar |
| `casas_livres_U` | **U**: casas que continuam desconhecidas depois da propagação inicial, antes de qualquer escolha |
| `fracao_livre_U` | U ÷ casas desconhecidas iniciais |
| `resolve_so_com_propagacao` | **`True` quando U = 0:** a propagação sozinha resolve o tabuleiro, e nenhum método precisa escolher casas. **`False`:** é preciso escolher casas (busca). São 140 `True` e 693 `False` |
| `faixa_U` | `0`, `1-30`, `31-100`, `101-200` ou `201+` |
| `casas_pretas_solucao`, `fracao_pretas_solucao` | Casas pretas no gabarito e a fração da área |
| `dificuldade_fonte` | Dificuldade informada pelo gridpuzzle.com (`easy`, `normal`, `hard`...) |
| `movimentos_fonte` | Metadado `numberRequiredMoves` do PPBench |
| `grupo_selecao_llm` | Papel do tabuleiro na seleção das nossas funções de LLM:<br>`treino_validacao`: 180 tabuleiros usados para escolher as funções, e que por isso podem favorecê-las;<br>`teste_414`: teste final;<br>`nunca_usado`: 239 tabuleiros fora de qualquer etapa da seleção.<br>Quem ajustar o próprio método num subconjunto deve relatar também o desempenho fora dele |

**Como U foi calculado:** a propagação é aplicada até o ponto fixo, com três regras:
- revisão das pistas (AC-3: para cada pista, mantém só os padrões compatíveis com as casas já decididas);
- proibição de blocos pretos 2×2;
- conectividade das casas pretas (Tarjan).

Uma propagação mais fraca deixa mais casas livres, e uma mais forte, menos. Por isso U e `resolve_so_com_propagacao` são atributos de referência do tabuleiro: servem para separar e agrupar os tabuleiros da mesma forma para todos, e não medem o motor de cada contribuição.

### `dados/solucoes.json` e `dados/boards*.json`

- **Gabarito:** para cada `id`, uma sequência de `0` e `1` em ordem linha a linha, com `1` = casa preta e `0` = casa branca (as pistas são sempre brancas). Todos os gabaritos foram conferidos por um validador das regras. Se o seu método encontrar uma solução válida diferente, avise numa issue.
- **Tabuleiros:** os arquivos `boards*.json` trazem as células (`cells`, linha a linha, com `type` igual a `clue` ou `unknown` e `label` com os números da pista) e os campos originais da fonte. Os direitos sobre os tabuleiros são dos autores indicados em `fonte` e `url_fonte`.

## Parte aberta: resultados dos métodos

Cada contribuição tem uma pasta `resultados/<nome>/` com `resultados.csv` e `metadados.json`. O `resultados.csv` tem **uma linha por tabuleiro e método**. O **tempo de solução (`tempo_s`) é a medida principal**; as outras colunas são padronizadas para que todos usem os mesmos nomes e a mesma definição:

| Coluna | Obrigatória | Definição |
|---|---|---|
| `id` | sim | `id` do tabuleiro |
| `metodo` | sim | Nome curto do método. A linha de base deve se chamar `escolha_simples` |
| `resolveu` | sim | `True` se encontrou a solução dentro do limite declarado |
| `tempo_s` | sim | **Tempo de solução** em segundos: tempo decorrido da resolução do tabuleiro (de preferência a mediana de repetições). Quando não resolveu, o tempo até parar |
| `solucao` | recomendada | Solução encontrada, no formato do gabarito. Com ela, `comparar.py` confere cada resultado |
| `motivo_parada` | recomendada | `resolveu`, `limite_nos`, `limite_tempo` ou `erro` |
| `repeticoes`, `tempo_min_s`, `tempo_max_s` | recomendadas | Número de repetições e dispersão do tempo |
| `nos` | recomendada | Nós da árvore de busca (cada estado visitado, inclusive a raiz) |
| `backtracks` | recomendada | Retrocessos: ramos abandonados depois de falhar |
| `decisoes` | opcional | Casas escolhidas pela regra de escolha (nós em que houve ramificação) |
| `contradicoes` | opcional | Nós em que a propagação encontrou contradição |
| `profundidade_max` | opcional | Maior profundidade atingida na busca |
| `atribuicoes_propagadas` | opcional | Casas pintadas pela propagação, somadas em todos os nós |
| `tempo_por_no_ms` | opcional | Tempo ÷ nós, em milissegundos; se ficar vazio, `comparar.py` calcula |
| `memoria_mb` | opcional | Pico de memória |
| `observacao` | opcional | Texto livre |

Colunas que não se aplicam ficam vazias. Outras colunas podem ser acrescentadas ao fim.

O `metadados.json` descreve o motor de propagação, a linguagem, a máquina, como o tempo foi medido, as repetições, os limites (nós e/ou tempo) e cada método. O modelo está em `modelo/metadados_modelo.json`.

## Comparação (`comparacao/`)

`python ferramentas/comparar.py` confere todas as contribuições (formato, ids, soluções contra o gabarito) e gera:

- **`resumo.md`**, com duas tabelas, ambas sobre os 693 tabuleiros que exigem escolha:
  - **Resolvidos e tempo de solução:** resolvidos no total e por faixa de U, além do tempo somado e da mediana por tabuleiro nos tabuleiros que todos os métodos da contribuição resolvem. O tempo é absoluto e depende da máquina e do motor.
  - **Em relação à escolha simples da mesma contribuição:** aceleração, redução de nós, redução de backtracks, custo por nó relativo e vitórias, empates e derrotas. Como a escolha simples roda na mesma máquina e no mesmo motor, essas medidas comparam métodos de contribuições diferentes de forma justa.
- **`por_tabuleiro.csv`**: para cada tabuleiro, `resolveu`, `tempo_s`, `nos`, `backtracks`, `decisoes` e `tempo_por_no_ms` de cada método de cada contribuição, lado a lado.

A **escolha simples** (decidir sempre a primeira casa desconhecida, em ordem linha a linha) é a linha de base porque qualquer implementação consegue reproduzi-la.

### Resultado atual

| Método | Resolvidos (de 693) | Tempo somado* | Mediana* | Aceleração | Redução de nós | Redução de backtracks | Custo por nó | V / E / D |
|---|---|---|---|---|---|---|---|---|
| hibrido | 692 | 1,5 min | 17 ms | 1,04× | 1,05× | 1,06× | 1,00× | 39 / 635 / 18 |
| llm_heavy | 692 | 2,4 min | 60 ms | 0,38× | 6,29× | 17,72× | 17,38× | 55 / 161 / 476 |
| llm_light | 687 | 4,8 min | 22 ms | 0,88× | 2,00× | 2,35× | 2,28× | 109 / 416 / 164 |
| escolha_simples | 686 | 13,8 min | 18 ms | 1,00× | 1,00× | 1,00× | 1,00× | 0 / 686 / 0 |

\* Valores da contribuição `tapaevolve-ac3`, nos 684 tabuleiros que os quatro métodos resolvem.

**Como ler:**
- **LLM heavy:** reduz a árvore em 6,3× no tabuleiro típico, mas cada nó custa 17× o da escolha simples, porque ela testa preto e branco em cada casa.
- **Híbrido:** é a escolha simples na maioria dos tabuleiros, e só passa para a heavy quando a escolha simples explode.

## Como contribuir

1. Crie a pasta `resultados/<nome-da-sua-contribuicao>/`.
2. Copie `modelo/resultados_modelo.csv` como `resultados.csv`. Para cada método, preencha uma linha por tabuleiro: copie as linhas se tiver mais de um método. Inclua sempre a `escolha_simples`, rodada na mesma máquina e no mesmo motor.
3. Copie `modelo/metadados_modelo.json` como `metadados.json` e preencha.
4. Rode `python ferramentas/comparar.py`, confira os avisos e envie um pull request com a sua pasta e a `comparacao/` atualizada.

O mínimo são os 693 tabuleiros com `resolve_so_com_propagacao = False`; o ideal são os 833.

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
- **Busca:** em profundidade, com a propagação descrita acima.
- **Tempo:** decorrido, num processo novo por resolução, com os quatro métodos de cada tabuleiro na mesma rodada. O processo ficou fixado nos núcleos de desempenho (Intel i7-12700H, Windows 11).
- **Repetições:** mediana de 3 nos 414 tabuleiros de teste e nos 107 pequenos, e 1 nos demais.
- **Limites:** sem tempo máximo; cada resolução vai até resolver ou até 1 milhão de nós. A exceção é o `tapa-bakpao-puz-44x44`, em que a heavy e o híbrido pararam em 600 s.
- **Soluções:** todas conferem com o gabarito, e por isso a coluna `solucao` repete o gabarito.
- **Contagens:** `decisoes`, `contradicoes`, `profundidade_max` e `atribuicoes_propagadas` vêm de uma rodada de contagem à parte, conferida com os nós.
- **Contagens do híbrido:**
  - nos tabuleiros em que ele passou para a heavy, há só nós e backtracks (recontados por fase);
  - nos demais, a busca é a mesma da escolha simples.
- **Memória:** não foi medida.
