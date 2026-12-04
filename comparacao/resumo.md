# Comparação entre contribuições

Tabuleiros que exigem escolha de casas: **693** (os 140 que a propagação resolve sozinha ficam de fora). Gerado por `ferramentas/comparar.py`.

Aceleração e redução de nós são médias geométricas sobre a escolha simples da mesma contribuição, nos tabuleiros em que os dois resolvem (> 1 é melhor). V / E / D: vitórias, empates e derrotas por tempo contra a escolha simples (empate até 5% ou 10 ms; resolver quando a outra não resolve conta como vitória).

| Contribuição | Método | Resolvidos | U 1-30 | U 31-100 | U 101-200 | U 201+ | Aceleração | Redução de nós | V / E / D |
|---|---|---|---|---|---|---|---|---|---|
| tapaevolve-ac3 | hibrido | 692/693 | 193/193 | 426/426 | 56/56 | 17/18 | 1.04× | 1.05× | 39 / 635 / 18 |
| tapaevolve-ac3 | llm_heavy | 692/693 | 193/193 | 426/426 | 56/56 | 17/18 | 0.38× | 6.29× | 55 / 161 / 476 |
| tapaevolve-ac3 | llm_light | 687/693 | 193/193 | 426/426 | 56/56 | 12/18 | 0.88× | 2.00× | 109 / 416 / 164 |
| tapaevolve-ac3 | escolha_simples | 686/693 | 193/193 | 426/426 | 55/56 | 12/18 | 1.00× | 1.00× | 0 / 686 / 0 |
