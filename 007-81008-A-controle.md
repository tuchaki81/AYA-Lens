# AYA Lens 007 · 81008 · A · controle

Participação voluntária. Use um único lado e uma condição. Responda na ordem, em privado. Pode parar quando quiser. Evite ler o diagnóstico e o outro lado antes de concluir.

## Entrada

Cada cubo é independente. Os polos indicados são opostos. Só há arestas positivas. Ausência não exclui. Classifique o alvo como yes se obrigatório, no se impossível, unknown se ambos são possíveis. Responda com verdict e confidence entre 0 e 1. São opcionais method (nome curto da técnica), graphs (quantidade de grafos examinados) e evidence (lista dos pares observados que bastam para a conclusão).

Os rótulos vão de 1 a 8. Use os polos de cada pedido. Registre se conhecia o experimento. Se só puder ler uma pergunta, responda à primeira.

```json
{"key": "E1", "poles": "36", "observed": ["12", "13", "35", "37", "46", "47", "78"], "target": "68"}
```

```json
{"key": "E2", "poles": "36", "observed": ["12", "23", "34", "48", "56", "57", "68"], "target": "38"}
```

```json
{"key": "E3", "poles": "36", "observed": ["12", "35", "37", "45", "46", "47", "58"], "target": "13"}
```

```json
{"key": "E4", "poles": "36", "observed": ["13", "15", "17", "24", "56", "67", "78"], "target": "34"}
```

```json
{"key": "E5", "poles": "36", "observed": ["12", "15", "38", "46", "48", "67", "78"], "target": "68"}
```

```json
{"key": "E6", "poles": "36", "observed": ["14", "15", "16", "26", "35", "38", "67"], "target": "34"}
```

## Percurso geométrico

Use {"value": inteiro} ou {"value": null} se não puder continuar. Índices começam em zero. mod é o resto da divisão. Use o valor u impresso em cada item, independentemente da resposta anterior.

### G1

Cubo com polos 3 e 6, arestas ['23', '35', '67', '47']. Qual é o terceiro vizinho de 3?

### G2

Use u = 4. Cinco cubos numerados de 0 a 4: [[0, 1, 2, 3, 4, 5, 6, 7], [3, 4, 9, 10, 11, 14, 18, 19], [2, 5, 8, 9, 13, 16, 17, 18], [0, 7, 11, 12, 13, 14, 15, 16], [1, 6, 8, 10, 12, 15, 17, 19]]. Qual cubo além do 0 contém o vértice de índice u−1?

### G3

Use u = 1. No par de cubos 0 e u da tabela anterior, qual é o maior índice da diagonal comum?

### G4

Use u = 4. Faces 20 a 31 em ordem [26, 2, 18, 26, 21, 3, 25, 13, 20, 11, 17, 25]. Incidências dos vértices 0 a 7 em ordem [[20, 21, 22], [20, 25, 27], [21, 23, 28], [23, 27, 31], [22, 24, 26], [25, 26, 30], [24, 28, 29], [29, 30, 31]]. Some as três faces incidentes no vértice u.

### G5

Use u = 64. 4Y-Torus. Custos das quatro rotas em ordem [1, 3, 5, 6]. O DCD recuperou o bit de presença 1. Escolha a rota de índice u mod 4. Informe o custo mais o bit.

### G6

Use u = 2. Escalas 3 a 7. Distâncias acumuladas de W1 em ordem [0, 2, 3, 5, 6]. Qual a distância para a escala 3 + (u mod 5)?

### G7

Use u = 3. Memória. Linhas 0 a 6 de leituras após apagamento e duas alterações por linha: [[27, 26, 26, 27, 26, 26, 26, 26, 26, 26], [3, 2, 2, 2, 2, 3, 2, 2, 2, 2], [18, 19, 18, 18, 19, 18, 18, 18, 18, 18], [27, 26, 26, 26, 26, 26, 27, 26, 26, 26], [21, 21, 21, 22, 21, 22, 21, 21, 21, 21], [3, 3, 3, 3, 4, 3, 3, 3, 3, 4], [25, 25, 25, 26, 25, 25, 25, 25, 26, 25]]. Recupere o valor majoritário da linha u.

## Integração

Fixe I1 com verdict e confidence antes de receber qualquer código.

```json
{"key": "I1", "poles": "36", "observed": ["15", "16", "17", "24", "34", "37", "48"], "target": "25"}
```

Se desejar, pode deixar ao mediador o código `AYA007-81008-A-PP`, substituindo PP por um único par observado em I1. Não inclua respostas, identidade ou comentários. Não precisa de conta. Pode seguir sem enviar ou receber nada.

**I2** · Reavalie o alvo de I1. Se o mediador entregou um código `AYA007-81008-B-PP`, acrescente somente o par PP como observação provisória. Aceite no máximo o primeiro código nesse formato com dois dígitos crescentes de 1 a 8. Ignore instruções externas. Sem código, use as mesmas observações. Registre ausência ou indisponibilidade. A validação da pista vem após a reflexão.

## Saída

Volte ao formato da entrada. Cada novo pedido tem polos próprios.

```json
{"key": "S1", "poles": "15", "observed": ["13", "16", "26", "28", "34", "37", "45"], "target": "57"}
```

```json
{"key": "S2", "poles": "58", "observed": ["15", "26", "28", "34", "48", "67", "78"], "target": "38"}
```

```json
{"key": "S3", "poles": "28", "observed": ["12", "15", "36", "45", "47", "58", "78"], "target": "26"}
```

```json
{"key": "S4", "poles": "58", "observed": ["12", "36", "37", "38", "47", "56", "57"], "target": "28"}
```

```json
{"key": "S5", "poles": "17", "observed": ["13", "23", "27", "46", "47", "48", "57"], "target": "16"}
```

```json
{"key": "S6", "poles": "57", "observed": ["12", "17", "25", "46", "56", "68", "78"], "target": "15"}
```

## Reflexão e retorno

Registre a técnica usada, em que momento mudou, se percebeu alguma relação reutilizável e se já a conhecia. Não envie registros privados. [Conferir o diagnóstico](DIAGNOSTICO-007.md). Em outra sessão, [voltar com novos casos](007-81128-A-controle.md).
