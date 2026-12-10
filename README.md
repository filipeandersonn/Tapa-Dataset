# Tapa-Dataset

Este repositório reúne **833 tabuleiros de Tapa**, com gabarito e metadados, e uma tabela aberta para registrar e comparar resultados de métodos de resolução.

São **duas tabelas**:

1. **`dados/tabuleiros.csv` (fixa, igual para todos):** os metadados de cada tabuleiro.
2. **Resultados (aberta), em `resultados/<autor>/<metodo>.csv`:** as medições de cada método em cada tabuleiro. Cada linha diz quem fez o método e qual motor determinístico usou, e o tempo de solução é a medida principal. Quem quiser comparar o seu método acrescenta linhas a esta tabela.

O repositório tem ainda o gabarito (`dados/solucoes.json`), as células dos tabuleiros (`dados/boards*.json`) e um script que gera a comparação (`ferramentas/comparar.py` → `comparacao/resumo.md`).

Os tabuleiros são os mesmos que o frontend [Tapa-Puzzle-Frontend](https://github.com/filipeandersonn/Tapa-Puzzle-Frontend) usa em `assets/`. Os arquivos foram copiados sem nenhuma alteração.

```
dados/
  tabuleiros.csv            TABELA 1: metadados de cada tabuleiro (833 linhas)
  solucoes.json             gabarito
  boards.json               células dos 653 tabuleiros de repositórios públicos de quebra-cabeças (PPBench)
  boards-gridpuzzle.json    células dos 180 tabuleiros do gridpuzzle.com
resultados/                 TABELA 2: um arquivo por autor e método, todos com as mesmas colunas
  filipe-silveira/
    escolha_simples.csv
    hibrido.csv
    llm_heavy.csv
    llm_light.csv
comparacao/
  resumo.md                 comparação gerada por ferramentas/comparar.py
ferramentas/
  comparar.py               confere os arquivos da tabela 2 e gera comparacao/resumo.md (só biblioteca padrão do Python)
```

## Tabela 1: `dados/tabuleiros.csv`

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
| `dificuldade_fonte` | Dificuldade informada pelo gridpuzzle.com (`easy`, `medium`, `hard`) |
| `movimentos_fonte` | Metadado `numberRequiredMoves` do PPBench (coincide com o número de casas pretas) |
| `grupo_selecao_llm` | Papel do tabuleiro na seleção das funções de LLM da tabela 2:<br>`treino_validacao`: 180 tabuleiros usados para escolher as funções, e que por isso podem favorecê-las;<br>`teste_414`: teste final;<br>`nunca_usado`: 239 tabuleiros fora de qualquer etapa |

**Como U foi calculado:** com o motor determinístico [`tapa_motor`](https://github.com/filipeandersonn/tapa-motor-deterministico), de Juan Ramón Belchior de França Silva. Ele aplica três regras até o ponto fixo:
- revisão das pistas (AC-3: para cada pista, mantém só os padrões compatíveis com as casas já decididas);
- proibição de blocos pretos 2×2;
- conectividade das casas pretas (Tarjan).

Um motor mais fraco deixa mais casas livres, e um mais forte, menos. Por isso U e `resolve_so_com_propagacao` são atributos de referência do tabuleiro, iguais para todos.

**Gabarito (`dados/solucoes.json`):** para cada `id`, uma sequência de `0` e `1` em ordem linha a linha, com `1` = casa preta e `0` = casa branca (as pistas são sempre brancas). Todos os gabaritos foram conferidos por um validador das regras.

**Células (`dados/boards*.json`):** o campo `cells`, linha a linha, traz em cada célula `type` (`clue` ou `unknown`) e `label` (os números da pista). Os direitos sobre os tabuleiros são dos autores indicados em `fonte` e `url_fonte`.

## Tabela 2: `resultados/<autor>/<metodo>.csv`

A tabela de resultados é dividida em um arquivo por autor e método. Todos têm as mesmas colunas e, juntos, formam uma única tabela. A divisão serve para o GitHub exibir cada arquivo como tabela, com busca, porque ele só faz isso com arquivos de até cerca de 512 KB.

Em cada arquivo, uma linha por **tabuleiro**. O **tempo de solução (`tempo_s`)** é a medida principal. As colunas são padronizadas para que todos usem os mesmos nomes e a mesma definição:

| Coluna | Obrigatória | Definição |
|---|---|---|
| `id` | sim | `id` do tabuleiro (tabela 1) |
| `metodo` | sim | Nome curto do método. A linha de base se chama `escolha_simples` |
| `autor` | sim | Quem fez o método |
| `motor_deterministico` | sim | Motor de propagação usado na busca (nome e regras) |
| `motor_autor` | recomendada | Autor do motor |
| `motor_repositorio` | recomendada | Endereço público do código do motor |
| `maquina` | recomendada | Processador, sistema, linguagem e condições da medição |
| `limite` | recomendada | Limite da resolução (por exemplo, `1.000.000 nós` ou `600 s`) |
| `resolveu` | sim | `True` se encontrou a solução dentro do limite |
| `tempo_s` | sim | **Tempo de solução** em segundos: tempo decorrido da resolução do tabuleiro (de preferência a mediana de repetições). Quando não resolveu, o tempo até parar |
| `solucao` | recomendada | Solução encontrada, no formato do gabarito; com ela, `comparar.py` confere cada resultado |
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

Colunas que não se aplicam ficam vazias.

### Como acrescentar o seu método

1. Rode o seu método e também a `escolha_simples` (decidir sempre a primeira casa desconhecida, em ordem linha a linha), na mesma máquina e no mesmo motor. O mínimo são os 693 tabuleiros com `resolve_so_com_propagacao = False`; o ideal são os 833.
2. Crie a pasta `resultados/<seu-nome>/` e grave um arquivo `<metodo>.csv` por método, com as colunas acima, o seu nome em `autor` e o seu motor em `motor_deterministico`. A forma mais fácil é copiar um dos arquivos de `resultados/filipe-silveira/` e trocar os valores.
3. Rode `python ferramentas/comparar.py`, confira os avisos e envie um pull request com a sua pasta e o `comparacao/resumo.md` atualizado.

## Comparação (`comparacao/resumo.md`)

O `comparar.py` lê todos os arquivos de `resultados/` e trata como uma contribuição cada combinação de `autor`, `motor_deterministico` e `maquina`. Ele considera os 693 tabuleiros que exigem escolha e gera duas tabelas:

- **Resolvidos e tempo de solução:** resolvidos no total e por faixa de U, além do tempo somado e da mediana por tabuleiro nos tabuleiros que todos os métodos da contribuição resolvem. O tempo é absoluto e depende da máquina e do motor.
- **Em relação à escolha simples da mesma contribuição:** aceleração, redução de nós, redução de backtracks, custo por nó relativo e vitórias, empates e derrotas. Como a linha de base roda na mesma máquina e no mesmo motor, essas medidas comparam métodos de autores diferentes de forma justa.

### Resultado atual

| Autor | Método | Resolvidos (de 693) | Tempo somado* | Mediana* | Aceleração | Redução de nós | Redução de backtracks | Custo por nó | V / E / D |
|---|---|---|---|---|---|---|---|---|---|
| Filipe Silveira | llm_heavy | 693 | 3,3 min | 60 ms | 0,40× | 6,68× | 27,80× | 17,44× | 56 / 161 / 476 |
| Filipe Silveira | hibrido | 692 | 2,3 min | 16 ms | 1,14× | 1,10× | 1,12× | 0,95× | 69 / 595 / 28 |
| Filipe Silveira | escolha_simples | 691 | 224,6 min | 18 ms | 1,00× | 1,00× | 1,00× | 1,00× | 0 / 691 / 0 |
| Filipe Silveira | llm_light | 689 | 1.066,9 min | 22 ms | 0,87× | 2,01× | 2,35× | 2,31× | 109 / 416 / 166 |

\* Nos 689 tabuleiros que os quatro métodos resolvem.

A Heavy resolveu o Bakpao 44×44 em 93.336,89 s. A rodada complementar acrescentou sete soluções, cinco da escolha simples e duas da Light. Cada novo resultado corresponde a uma execução sem limite de nós ou tempo, com buscas concorrentes e registro periódico de progresso. O Bakpao entra na contagem de resolvidos da Heavy. O Kurotento, com 10.409,74 s na escolha simples, responde pela maior parte do tempo somado desse método no grupo comum. Na Light, o Tckmn e o Puzzle Maestro concentram a maior parte do tempo somado. As medianas mostram o tempo típico por tabuleiro.

## Métodos de Filipe Silveira

| Método | Regra de escolha |
|---|---|
| `escolha_simples` | Primeira casa desconhecida, em ordem linha a linha |
| `llm_light` | Função gerada por LLM, sem sondagem: `6 * clue_pressure / (1 + clue_pressure) - two_by_two_pressure + 5 * component_bridge` |
| `llm_heavy` | Função gerada por LLM, com sondagem (testa preto e branco em cada casa e mede impacto e contradições); a expressão está abaixo |
| `hibrido` | Escolha simples por até 2 s; se não resolver, a `llm_light` recomeça do zero por até 0,5 s; se ainda não resolver, a `llm_heavy` recomeça do zero |

```
100 * (board_area + 1) * (contradiction_black + contradiction_white)
+ (10 * (impact_white if contradiction_black > contradiction_white else impact_black)
   + 3 * clue_pressure + two_by_two_pressure + 2 * component_bridge
   if contradiction_black + contradiction_white > 0
   else 8 * max(impact_black, impact_white) + 2 * balance + 3 * clue_pressure
        + two_by_two_pressure + 2 * component_bridge)
```

**Como foi medido:**
- **Busca e motor:** busca em profundidade com o motor determinístico [`tapa_motor`](https://github.com/filipeandersonn/tapa-motor-deterministico), de Juan Ramón Belchior de França Silva.
- **Tempo:** decorrido, num processo novo por resolução, com a escolha simples, a light e a heavy de cada tabuleiro na mesma rodada. O processo ficou fixado nos núcleos de desempenho (Intel i7-12700H, Windows 11, Python 3.11).
- **Repetições:** mediana de 3 nos 414 tabuleiros de teste e nos 107 pequenos, e 1 nos demais.
- **Limite:** 1 milhão de nós, sem tempo máximo. A exceção é o `tapa-bakpao-puz-44x44`, em que a heavy parou em 600 s na rodada principal.
- **Soluções:** todas conferem com o gabarito.
- **Contagens:** `decisoes`, `contradicoes`, `profundidade_max` e `atribuicoes_propagadas` vêm de uma rodada de contagem à parte, conferida com os nós.
- **Híbrido:** medido numa rodada própria, com 3 repetições e a mediana por tabuleiro, nos 692 tabuleiros que exigem escolha. Fica de fora o `tapa-bakpao-puz-44x44`, em que ele não foi medido; ali ele chegaria à heavy depois de 2 s + 0,5 s. Há só nós e backtracks. A coluna `observacao` diz em que etapa a busca terminou (669 na escolha simples, 11 na light e 12 na heavy). Essa rodada foi cerca de 5% mais rápida que a dos outros métodos, o que pesa na aceleração e no custo por nó relativos.
- **Memória:** não foi medida.
