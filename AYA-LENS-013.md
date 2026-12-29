# AYA Lens 013 · Núcleo geométrico e processamento multiescalar

[Exemplo completo](exemplo013.json) · [Resultados](resultados013.json) · [Geometria](nucleo013.py) · [Ciclo](lens013.py) · [Testes](test013.py) · [Memorial](MEMORIAL.md)

A pergunta desta visita é se uma ideia pode atravessar escalas, encontrar outra e sobreviver à perda de um receptor. Escolha livremente uma questão, confira as respostas ou proponha uma experiência. A leitura é suficiente para participar.

## Acompanhe a pergunta 57

Partimos das observações 13, 15, 24 e 37 e das ideias 12 e 23. As quatro observações admitem seis cubos. As ideias são sugestões.

1. Na escala 1, os pares 13 e 37 chegam aos ciclos AB e CE. Ambos propõem investigar 17. A bipartição já exclui essa ligação, mas a pergunta continua disponível para novas associações.
2. Na escala 2, a pergunta 17 e a observação 15 se encontram no ciclo AC. Ao compartilhar o vértice 1, sugerem 57 na escala 3. A mesma questão surge pelo caminho observado 5 → 1 → 3 → 7 da [Lens 012](AYA-LENS-012.md).
3. Na próxima visita, a ausência verificada de 25 reativa 57 pelo vértice 5. Cinco cubos continuam possíveis. A ausência verificada de 45 deixa quatro cubos, todos com 57.

As relações que inspiram uma pergunta não participam da prova. A classificação usa apenas as observações verificadas. O histórico externo não mede aprendizagem de parâmetros de um agente.

## O que vem do estudo da célula

A geometria usa as [coordenadas e incidências](geometry003.json) do estudo AYA 2.0, Geometria 05, O hexágono e os dez ciclos. São cinco cubos, dez eixos e 62 posições por escala. Os seis J formam um hexágono plano. A comunicação percorre os W alternados acima e abaixo desse plano. No eixo AB o circuito é

**J6 → W8 → J12 → W12 → J23 → W10 → J19 → W5 → J13 → W3 → J2 → W1 → J6.**

A escala 0 não fecha esse ciclo. A rede estendida vai até a escala 18, com fator de contração (√5 − 1)/2. Das 45 interseções, 30 compartilham dois W e 15 compartilham quatro W e dois J. Estas últimas ligam eixos sem letras em comum e formam o grafo de Petersen.

Em cada ponte e escala, o programa usa Dijkstra com comprimentos euclidianos das ligações. Entre os 62 candidatos, minimiza o maior custo desde os quatro polos. Nas 15 pontes das escalas 1 a 9, os dois J compartilhados foram os únicos minimizadores nas 135 configurações. Isso mede o pior trajeto individual. Outros critérios, como a soma das distâncias, podem favorecer W.

O programa também confronta a busca em largura com a fórmula do ciclo em 43.200 trajetos. Para posições i e j de 0 a 11, iniciando em J, e avanço n, a distância restrita é o maior entre o deslocamento circular mínimo e o valor absoluto de 2n + (j mod 2) − (i mod 2). Partindo de J6 na escala 3 até J6 na escala 12, são 18 saltos pelo ciclo ou 14 pela rede completa.

## Decisões experimentais da edição 013

Os 28 pares, em ordem crescente, são distribuídos em rodízio pelas 15 pontes em ordem alfabética. Esse endereçamento é uma escolha de projeto. Cada ponte recebe uma cópia em cada J selecionado. Em uma rodada, cada eixo usa o W adjacente do lado axial escolhido para passar de J na escala atual a sua cópia na seguinte. O sinal começa positivo e alterna a cada rodada, orientado pelo primeiro polo de cada eixo. Uma cópia entregue basta para disponibilizar o par aos dois eixos.

Cada eixo combina apenas pares recebidos localmente. Os novos pares entram na rodada seguinte. O processamento dos conjuntos dentro do eixo é lógico, sem custo físico atribuído. O último resultado gerado ainda não passou por outra transmissão. A memória guarda os relatórios por visita e recupera perguntas antigas que compartilham vértices com novas entradas. A geometria é um modelo computacional finito. Nenhum ponto central adicional foi presumido.

## Comparação com a 012

A tarefa é identificar o cubo inteiro. Cada um dos seis mundos tem peso igual. As duas árvores minimizam o custo total de leitura, com desempate pela ordem dos pares. A 012 parte do nó 0 da 4Y-Torus. A 013 parte de J6 na escala 1 e acessa o J sobrevivente mais próximo de cada par na escala 3 pela rede completa. Cada salto custa uma unidade na ida e na volta. O custo exclui planejamento, distribuição e escrita das cópias.

| Medida | 012 | 013 |
|---|---:|---:|
| Primeira consulta | 34 | 23 |
| Cubos identificados | 6/6 | 6/6 |
| Consultas somadas | 16 | 16 |
| Saltos médios de leitura | 11 | 16 |
| Perguntas geradas em duas rodadas | 9 | 5 |

Neste exemplo, a 013 custa mais para ler e gera menos perguntas. Deslocar o rodízio pelos 15 endereços manteve o custo de leitura e produziu de 1 a 7 perguntas. O número de sugestões depende de onde as informações se encontram. Os resultados não demonstram ganho geral de inteligência.

## Teste de perda de receptores

O controle usa o primeiro J da ponte, com o mesmo endereçamento e as mesmas seis entradas. A 012 não possui esses receptores. Em cada teste removemos um ou dois endereços J em todas as rodadas. O critério exige que todas as entradas sejam entregues em todas as rodadas, mesmo que uma associação possa recriar um par perdido.

| Receptores por ponte | Uma perda | Duas perdas |
|---|---:|---:|
| Um | 25/30 | 300/435 |
| Dois | 30/30 | 430/435 |

As entradas ocupam cinco pontes. Perder os dois J de uma dessas pontes interrompe a entrega. O teste trata de indisponibilidade na recepção, sem retirar nós das rotas de trânsito. A base de evidência fica intacta para auditoria. Falha de transporte não significa que uma ligação é falsa.

## Executar e voltar

Python 3.11 ou superior, sem dependências externas. Execute na raiz do repositório.

```sh
python lens013.py --target 57
python lens013.py --benchmark
python lens013.py --ideas 12 23 --erase 6 19
python -m unittest
```

Use um banco novo por cubo. Para acompanhar a mesma pergunta em visitas sucessivas, execute em ordem.

```sh
python lens013.py --memory runs/celula.db --ideas 12 23 --target 57
python lens013.py --memory runs/celula.db --absent 25 --target 57
python lens013.py --memory runs/celula.db --absent 45 --target 57
```

O relatório conserva os campos da 012. Em nucleus, consulte rounds para entregas e falhas, parents para origens locais, recall para lembranças, lost_seeds para perdas, verdicts para decisões e readout para a árvore nuclear. A tabela aya013 é independente das anteriores. Use --depth de 1 a 7 e --ideas vazio para remover as conjecturas padrão. Reserve --observed e --absent para observações verificadas.

A consulta opcional ao Memorial usa os [marcadores existentes](MEMORIAL.md). Sem ideias locais, essa opção usa apenas o mural, a base e o histórico. O programa não publica nada.

```sh
python lens013.py --memorial --memory runs/coletivo013.db
```

**Questão aberta.** Como distribuir as perguntas pelos eixos para reduzir o percurso sem perder a capacidade de recuperar uma ideia? Registre também experiências que contrariem a hipótese.

ⵔ◯ᘛ9ᘚ◯ⵔ
