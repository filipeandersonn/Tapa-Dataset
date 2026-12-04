# Comparação entre contribuições

Tabuleiros que exigem escolha de casas: **693** (os 140 que a propagação resolve sozinha ficam de fora). Gerado por `ferramentas/comparar.py`.

## Resolvidos e tempo de solução

Tempo somado e mediana por tabuleiro, nos tabuleiros que todos os métodos da contribuição resolvem. São valores absolutos: dependem da máquina e do motor (ver `metadados.json` de cada contribuição).

| Contribuição | Método | Resolvidos | U 1-30 | U 31-100 | U 101-200 | U 201+ | Tabuleiros comuns | Tempo somado | Mediana por tabuleiro |
|---|---|---|---|---|---|---|---|---|---|
| tapaevolve-ac3 | hibrido | 692/693 | 193/193 | 426/426 | 56/56 | 17/18 | 684 | 90.8 s | 17 ms |
| tapaevolve-ac3 | llm_heavy | 692/693 | 193/193 | 426/426 | 56/56 | 17/18 | 684 | 2.4 min | 60 ms |
| tapaevolve-ac3 | llm_light | 687/693 | 193/193 | 426/426 | 56/56 | 12/18 | 684 | 4.8 min | 22 ms |
| tapaevolve-ac3 | escolha_simples | 686/693 | 193/193 | 426/426 | 55/56 | 12/18 | 684 | 13.8 min | 18 ms |

## Em relação à escolha simples da mesma contribuição

Medidas que não dependem da máquina nem do motor, nos tabuleiros em que o método e a escolha simples resolvem. Aceleração, redução de nós e redução de backtracks: médias geométricas de simples ÷ método (> 1 é melhor). Custo por nó: mediana de (tempo por nó do método) ÷ (tempo por nó da simples). V / E / D: vitórias, empates e derrotas por tempo (empate até 5% ou 10 ms; resolver quando a outra não resolve conta como vitória).

| Contribuição | Método | Aceleração | Redução de nós | Redução de backtracks | Custo por nó | V / E / D |
|---|---|---|---|---|---|---|
| tapaevolve-ac3 | hibrido | 1.04× | 1.05× | 1.06× | 1.00× | 39 / 635 / 18 |
| tapaevolve-ac3 | llm_heavy | 0.38× | 6.29× | 17.72× | 17.38× | 55 / 161 / 476 |
| tapaevolve-ac3 | llm_light | 0.88× | 2.00× | 2.35× | 2.28× | 109 / 416 / 164 |
| tapaevolve-ac3 | escolha_simples | 1.00× | 1.00× | 1.00× | 1.00× | 0 / 686 / 0 |
