# CP-SAT com conectividade por fluxo

Rodada iniciada em 8 de dezembro de 2026 com o [CP-SAT do OR-Tools](https://developers.google.com/optimization/cp/cp_solver?hl=pt-br), versão 9.15.6755. O modelo usa variáveis booleanas para as cores e fluxo na grade para impor a conectividade das casas pretas.

O CP-SAT resolveu os **833 tabuleiros**, sendo **653 PPBench** e **180 GridPuzzle**. Todas as soluções passaram na validação das regras e coincidiram célula por célula com os gabaritos. O solver recebeu as pistas de cada tabuleiro. Os gabaritos foram usados na conferência posterior.

| Medida | Resultado |
|---|---:|
| Tempo decorrido mediano por tabuleiro | 0,124 s |
| Soma do tempo decorrido dos tabuleiros | 2.711,77 s |
| Soma do tempo de CPU | 8.291,30 s |
| Bakpao 44×44 | 1.437,20 s decorridos e 4.958,66 s de CPU |

O protocolo usou quatro trabalhadores do solver por tabuleiro, até três tabuleiros em paralelo e nenhum limite de tempo por instância. Cada tempo decorrido inclui a montagem do modelo e a resolução. A validação ocorre depois da medição. A soma do tempo decorrido por tabuleiro contabiliza períodos simultâneos. O tempo de CPU agrega o uso das threads. As ramificações e os conflitos são contadores próprios do CP-SAT e têm definições diferentes de nós e retrocessos do DFS.

- [Resultados por tabuleiro](resultados.csv)
- [Protocolo e hashes do conjunto](protocol.json)
- [Resumo da rodada](summary.json)
