# Comparação entre contribuições

Tabuleiros que exigem escolha de casas: **693** (os 140 que a propagação resolve sozinha ficam de fora). Gerado por `ferramentas/comparar.py` a partir dos arquivos em `resultados/`.

| Contribuição (autor) | Motor determinístico | Máquina |
|---|---|---|
| Filipe Silveira | tapa_motor: AC-3 nas pistas + regra 2×2 + conectividade por Tarjan, até o ponto fixo | Intel i7-12700H, Windows 11, Python 3.11, processo fixado nos núcleos de desempenho |

## Resolvidos e tempo de solução

Tempo somado e mediana por tabuleiro, nos tabuleiros que todos os métodos da contribuição resolvem. São valores absolutos: dependem da máquina e do motor de cada contribuição.

| Contribuição | Método | Resolvidos | U 1-30 | U 31-100 | U 101-200 | U 201+ | Tabuleiros comuns | Tempo somado | Mediana por tabuleiro |
|---|---|---|---|---|---|---|---|---|---|
| Filipe Silveira | llm_heavy | 693/693 | 193/193 | 426/426 | 56/56 | 18/18 | 689 | 3.3 min | 60 ms |
| Filipe Silveira | hibrido | 692/693 | 193/193 | 426/426 | 56/56 | 17/18 | 689 | 2.4 min | 17 ms |
| Filipe Silveira | escolha_simples | 691/693 | 193/193 | 426/426 | 56/56 | 16/18 | 689 | 224.6 min | 18 ms |
| Filipe Silveira | llm_light | 689/693 | 193/193 | 426/426 | 56/56 | 14/18 | 689 | 1066.9 min | 22 ms |

## Em relação à escolha simples da mesma contribuição

Medidas que não dependem da máquina nem do motor, nos tabuleiros em que o método e a escolha simples resolvem. Aceleração, redução de nós e redução de backtracks: médias geométricas de simples ÷ método (> 1 é melhor). Custo por nó: mediana de (tempo por nó do método) ÷ (tempo por nó da simples). V / E / D: vitórias, empates e derrotas por tempo (empate até 5% ou 10 ms; resolver quando a outra não resolve conta como vitória).

| Contribuição | Método | Aceleração | Redução de nós | Redução de backtracks | Custo por nó | V / E / D |
|---|---|---|---|---|---|---|
| Filipe Silveira | llm_heavy | 0.40× | 6.68× | 27.80× | 17.44× | 56 / 161 / 476 |
| Filipe Silveira | hibrido | 1.07× | 1.11× | 1.12× | 1.00× | 39 / 635 / 18 |
| Filipe Silveira | escolha_simples | 1.00× | 1.00× | 1.00× | 1.00× | 0 / 691 / 0 |
| Filipe Silveira | llm_light | 0.87× | 2.01× | 2.35× | 2.31× | 109 / 416 / 166 |
