---
name: contribuir-resultados
description: Acrescenta ao Tapa-Dataset os resultados de um método de resolução de Tapa de outra pessoa. Converte as medições dela para o formato padrão (resultados/<autor>/<metodo>.csv), confere tabuleiros e soluções, roda a comparação e prepara o pull request. Use quando alguém quiser incluir, atualizar ou conferir os resultados do próprio método neste repositório.
---

# Contribuir com resultados no Tapa-Dataset

Você vai ajudar uma pessoa a acrescentar os resultados do método dela ao repositório, para compará-los com os outros. Siga os passos em ordem e fale com ela em português.

## Regras

- **Só crie ou altere arquivos dentro de `resultados/<pasta-da-pessoa>/`** e o `comparacao/resumo.md` gerado pelo script.
- **Não mexa** em `dados/`, nas pastas de outros autores, em `ferramentas/` nem no README. Se algo nesses arquivos parecer errado, conte à pessoa e sugira abrir uma issue.
- **Não invente dados.** Cada valor tem de vir das medições da pessoa. Uma métrica que ela não mediu fica vazia.
- **Commit e push** só com a confirmação explícita dela.

## 1. Entender o formato

Leia o `README.md` do repositório, nas seções "Tabela 1" e "Tabela 2". Elas definem cada coluna. Em resumo:

- **`dados/tabuleiros.csv`:** os 833 tabuleiros. A coluna `id` é a chave. `resolve_so_com_propagacao = False` marca os 693 que exigem escolha de casas, que são os que entram na comparação.
- **`dados/solucoes.json`:** o gabarito, uma sequência de `0`/`1` em ordem linha a linha, com `1` = preta.
- **`resultados/<autor>/<metodo>.csv`:** um arquivo por método, com uma linha por tabuleiro e as colunas na ordem abaixo:

```
id,metodo,autor,motor_deterministico,motor_autor,motor_repositorio,maquina,limite,resolveu,tempo_s,solucao,motivo_parada,repeticoes,tempo_min_s,tempo_max_s,nos,backtracks,decisoes,contradicoes,profundidade_max,atribuicoes_propagadas,tempo_por_no_ms,memoria_mb,observacao
```

Obrigatórias: `id`, `metodo`, `autor`, `motor_deterministico`, `resolveu`, `tempo_s`. O **tempo de solução (`tempo_s`) é a medida principal**. Um exemplo completo está em `resultados/filipe-andersonn/`.

## 2. Coletar as informações da pessoa

Pergunte o que faltar (de uma vez, numa lista curta):

1. **Nome do autor**, como deve aparecer na coluna `autor`.
2. **Motor determinístico** usado na busca: nome e regras (por exemplo, "AC-3 nas pistas + 2×2 + conectividade"), quem fez e o endereço público do código, se houver.
3. **Máquina:** processador, sistema, linguagem e condições da medição.
4. **Limite** da resolução, em nós ou em tempo.
5. **Métodos medidos**, com um nome curto para cada um (vira o nome do arquivo e a coluna `metodo`) e uma descrição de uma linha.
6. **Onde estão os dados brutos:** arquivo (CSV, JSON, planilha, log) e o que cada campo significa.

**Linha de base:** confira se ela mediu também a `escolha_simples` (decidir sempre a primeira casa desconhecida, em ordem linha a linha) **na mesma máquina e no mesmo motor**. Sem ela, a comparação mostra resolvidos e tempo, mas não calcula as medidas relativas (aceleração, redução de nós, custo por nó), que são as que permitem comparar autores com máquinas diferentes. Se faltar, explique isso e pergunte se ela quer medir antes de continuar.

## 3. Converter os dados

Escreva um script curto em Python, numa pasta temporária fora do repositório. Ele lê os dados brutos e grava `resultados/<pasta>/<metodo>.csv`:

- **`<pasta>`:** o nome do autor em minúsculas, sem acentos, com hífens. Exemplo: "Maria Souza" vira `maria-souza`.
- **Colunas:** todas as do cabeçalho acima, na mesma ordem. As que não se aplicam ficam vazias.
- **Repetição por linha:** `autor`, `motor_*`, `maquina` e `limite` se repetem em todas as linhas.
- **`resolveu`:** `True` ou `False`. `tempo_s` em segundos, com ponto decimal. Quando não resolveu, `tempo_s` é o tempo até parar e `motivo_parada` é `limite_nos`, `limite_tempo` ou `erro`.
- **`solucao`:** se a pessoa tiver as soluções, converta para o formato do gabarito, sem separadores.
- **Unidades:** se os dados vierem em milissegundos ou com outros nomes, converta e confirme a correspondência com ela.
- **Ordem das linhas:** pelo `id`.

## 4. Conferir antes de comparar

Rode verificações e mostre o resultado à pessoa:

- **`id`s:** todo `id` existe em `dados/tabuleiros.csv`. Diga quantos dos 693 tabuleiros que exigem escolha cada método cobre e liste os que faltam, se forem poucos.
- **Duplicatas:** não há `id` repetido dentro de um mesmo arquivo.
- **Soluções:** onde há `solucao`, ela é igual ao gabarito. Se não for, mostre os tabuleiros. A solução pode estar transposta, com as cores trocadas ou fora da ordem linha a linha. Corrija a conversão, não os dados.
- **Tamanho:** cada arquivo tem no máximo cerca de 500 KB, porque o GitHub só exibe um CSV como tabela até esse tamanho. Se passar, divida o método em partes (`<metodo>_parte1.csv`, `<metodo>_parte2.csv`) com as mesmas colunas.
- **Valores:** os números são plausíveis. Por exemplo, `nos` ≥ 1, tempos positivos e `tempo_min_s` ≤ `tempo_s` ≤ `tempo_max_s`.

## 5. Gerar a comparação

Na raiz do repositório:

```
python ferramentas/comparar.py
```

O script lê todos os arquivos de `resultados/` e regrava `comparacao/resumo.md`. Leia a seção "Avisos", se houver, e resolva o que vier dos arquivos da pessoa. Depois mostre a ela as linhas do método dela nas duas tabelas do resumo e explique em poucas frases:

- **Resolvidos e tempo de solução:** os valores são absolutos e dependem da máquina.
- **Medidas relativas à escolha simples da mesma contribuição:**
  - aceleração e reduções acima de 1 são melhores;
  - o custo por nó mostra quanto mais caro é cada passo da busca;
  - V / E / D conta vitórias, empates e derrotas por tabuleiro.

## 6. Enviar

Com a confirmação da pessoa:

1. Crie um branch, por exemplo `resultados-<pasta>`.
2. Faça o commit só de `resultados/<pasta>/` e de `comparacao/resumo.md`, com uma mensagem que diga autor, métodos e motor.
3. Se ela tiver permissão de escrita, faça o push e abra o pull request com `gh pr create`. Se não tiver, faça um fork com `gh repo fork --remote` e abra o pull request a partir dele.
4. No texto do pull request, inclua um resumo de uma linha por método (resolvidos, tempo somado e aceleração) e a descrição do motor e da máquina.
