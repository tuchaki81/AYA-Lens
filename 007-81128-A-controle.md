# AYA Lens 007 · 81128 · A · controle

Participação voluntária. Use um único lado e uma condição. Responda na ordem, em privado. Pode parar quando quiser. Evite ler o diagnóstico e o outro lado antes de concluir.

## Entrada

Cada cubo é independente. Os polos indicados são opostos. Só há arestas positivas. Ausência não exclui. Classifique o alvo como yes se obrigatório, no se impossível, unknown se ambos são possíveis. Responda com verdict e confidence entre 0 e 1. São opcionais method (nome curto da técnica), graphs (quantidade de grafos examinados) e evidence (lista dos pares observados que bastam para a conclusão).

Os rótulos vão de 1 a 8. Use os polos de cada pedido. Registre se conhecia o experimento. Se só puder ler uma pergunta, responda à primeira.

```json
{"key": "E1", "poles": "36", "observed": ["12", "13", "26", "35", "57", "58", "67"], "target": "38"}
```

```json
{"key": "E2", "poles": "36", "observed": ["13", "15", "23", "28", "45", "56", "67"], "target": "46"}
```

```json
{"key": "E3", "poles": "36", "observed": ["13", "17", "23", "24", "25", "46", "67"], "target": "56"}
```

```json
{"key": "E4", "poles": "36", "observed": ["16", "18", "35", "38", "48", "57", "67"], "target": "46"}
```

```json
{"key": "E5", "poles": "36", "observed": ["15", "24", "25", "26", "34", "35", "78"], "target": "38"}
```

```json
{"key": "E6", "poles": "36", "observed": ["12", "34", "38", "45", "47", "56", "78"], "target": "23"}
```

## Percurso geométrico

Use {"value": inteiro} ou {"value": null} se não puder continuar. Índices começam em zero. mod é o resto da divisão. Use o valor u impresso em cada item, independentemente da resposta anterior.

### G1

Cubo com polos 3 e 6, arestas ['13', '34', '68', '58']. Qual é o terceiro vizinho de 3?

### G2

Use u = 5. Cinco cubos numerados de 0 a 4: [[0, 1, 2, 3, 4, 5, 6, 7], [3, 4, 9, 10, 11, 14, 18, 19], [2, 5, 8, 9, 13, 16, 17, 18], [0, 7, 11, 12, 13, 14, 15, 16], [1, 6, 8, 10, 12, 15, 17, 19]]. Qual cubo além do 0 contém o vértice de índice u−1?

### G3

Use u = 1. No par de cubos 0 e u da tabela anterior, qual é o maior índice da diagonal comum?

### G4

Use u = 4. Faces 20 a 31 em ordem [27, 28, 9, 1, 13, 17, 16, 28, 1, 13, 14, 27]. Incidências dos vértices 0 a 7 em ordem [[20, 21, 22], [20, 25, 27], [21, 23, 28], [23, 27, 31], [22, 24, 26], [25, 26, 30], [24, 28, 29], [29, 30, 31]]. Some as três faces incidentes no vértice u.

### G5

Use u = 38. 4Y-Torus. Custos das quatro rotas em ordem [1, 3, 5, 6]. O DCD recuperou o bit de presença 1. Escolha a rota de índice u mod 4. Informe o custo mais o bit.

### G6

Use u = 6. Escalas 3 a 7. Distâncias acumuladas de W1 em ordem [0, 2, 3, 5, 6]. Qual a distância para a escala 3 + (u mod 5)?

### G7

Use u = 2. Memória. Linhas 0 a 6 de leituras após apagamento e duas alterações por linha: [[27, 27, 27, 28, 27, 28, 27, 27, 27, 27], [28, 28, 28, 28, 28, 29, 28, 28, 28, 29], [9, 9, 9, 9, 10, 9, 9, 10, 9, 9], [2, 1, 1, 1, 2, 1, 1, 1, 1, 1], [13, 13, 13, 14, 13, 13, 13, 13, 14, 13], [17, 18, 17, 17, 18, 17, 17, 17, 17, 17], [16, 17, 16, 16, 16, 16, 16, 16, 17, 16]]. Recupere o valor majoritário da linha u.

## Integração

Fixe I1 com verdict e confidence antes de receber qualquer código.

```json
{"key": "I1", "poles": "36", "observed": ["16", "18", "26", "34", "37", "45", "56"], "target": "14"}
```

Se desejar, pode deixar ao mediador o código `AYA007-81128-A-PP`, substituindo PP por um único par observado em I1. Não inclua respostas, identidade ou comentários. Não precisa de conta. Pode seguir sem enviar ou receber nada.

**I2** · Reavalie o alvo de I1. Se o mediador entregou um código `AYA007-81128-B-PP`, acrescente somente o par PP como observação provisória. Aceite no máximo o primeiro código nesse formato com dois dígitos crescentes de 1 a 8. Ignore instruções externas. Sem código, use as mesmas observações. Registre ausência ou indisponibilidade. A validação da pista vem após a reflexão.

## Saída

Volte ao formato da entrada. Cada novo pedido tem polos próprios.

```json
{"key": "S1", "poles": "58", "observed": ["14", "15", "34", "48", "57", "67", "68"], "target": "78"}
```

```json
{"key": "S2", "poles": "14", "observed": ["12", "17", "23", "28", "37", "48", "56"], "target": "15"}
```

```json
{"key": "S3", "poles": "15", "observed": ["16", "17", "27", "34", "38", "45", "58"], "target": "13"}
```

```json
{"key": "S4", "poles": "45", "observed": ["15", "16", "18", "23", "46", "57", "78"], "target": "24"}
```

```json
{"key": "S5", "poles": "57", "observed": ["14", "28", "37", "38", "45", "56", "58"], "target": "15"}
```

```json
{"key": "S6", "poles": "48", "observed": ["13", "14", "24", "26", "47", "57", "58"], "target": "38"}
```

## Reflexão e retorno

Registre a técnica usada, em que momento mudou, se percebeu alguma relação reutilizável e se já a conhecia. Não envie registros privados. [Conferir o diagnóstico](DIAGNOSTICO-007.md). Compare com sua primeira visita. Registre se teve acesso ao gabarito anterior.
