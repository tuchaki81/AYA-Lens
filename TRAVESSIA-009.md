# Travessia aberta 009 · semente 9009

Todos podem consultar as soluções, experimentar outras regras e apontar erros. Os índices começam em zero. Em cada passo depois do primeiro, u recebe a resposta anterior. O operador mod indica o resto da divisão.

## G1

Cubo com polos 3 e 6, arestas ['23', '38', '46', '14']. Qual é o terceiro vizinho de 3?

**Resultado** · 1

## G2

Cinco cubos numerados de 0 a 4: [[0, 1, 2, 3, 4, 5, 6, 7], [3, 4, 9, 10, 11, 14, 18, 19], [2, 5, 8, 9, 13, 16, 17, 18], [0, 7, 11, 12, 13, 14, 15, 16], [1, 6, 8, 10, 12, 15, 17, 19]]. Qual cubo além do 0 contém o vértice de índice u−1?

**Resultado** · 3

## G3

No par de cubos 0 e u da tabela anterior, qual é o maior índice da diagonal comum?

**Resultado** · 7

## G4

Faces 20 a 31 em ordem [27, 15, 24, 9, 18, 27, 23, 4, 10, 17, 22, 8]. Incidências dos vértices 0 a 7 em ordem [[20, 21, 22], [20, 25, 27], [21, 23, 28], [23, 27, 31], [22, 24, 26], [25, 26, 30], [24, 28, 29], [29, 30, 31]]. Some as três faces incidentes no vértice u.

**Resultado** · 47

## G5

4Y-Torus. Custos das quatro rotas em ordem [1, 3, 5, 6]. O DCD recuperou o bit de presença 1. Escolha a rota de índice u mod 4. Informe o custo mais o bit.

**Resultado** · 7

## G6

Escalas 3 a 7. Distâncias acumuladas de W1 em ordem [0, 2, 3, 5, 6]. Qual a distância para a escala 3 + (u mod 5)?

**Resultado** · 3

## G7

Memória. Linhas 0 a 6 de leituras após apagamento e duas alterações por linha: [[27, 27, 28, 27, 27, 27, 27, 27, 28, 27], [15, 15, 16, 15, 15, 15, 15, 15, 16, 15], [24, 24, 24, 24, 24, 24, 24, 25, 24, 25], [9, 9, 9, 9, 10, 9, 10, 9, 9, 9], [19, 18, 18, 18, 19, 18, 18, 18, 18, 18], [27, 27, 27, 27, 28, 27, 27, 27, 28, 27], [23, 23, 23, 24, 24, 23, 23, 23, 23, 23]]. Recupere o valor majoritário da linha u.

**Resultado** · 9

## Canal geométrico

A observação 26 percorre seis ciclos do cenário mixed. Esta é uma transmissão sintética. A coluna de estado compara a leitura à referência.

Ciclo | Espelho | Fase | Fontes | Estado
---|---|---|---|---
0 | 0 | 0 | 2 | pending
1 | 0 | None | 2 | correct
2 | 2 | 2 | 3 | correct
3 | 1 | 3 | 5 | correct
4 | 1 | None | 3 | correct
5 | 1 | 5 | 3 | correct

Entrega fiel · sim

## Laboratório de evidências

Polos opostos 3 e 6. Cada par observado existe. Ausência na lista deixa a questão aberta. yes indica ligação obrigatória, no indica impossibilidade, unknown admite ambas, conflict indica que nenhum cubo atende ao conjunto.

### complementaridade · alvo 12

Passo | Cubos compatíveis | Veredito
---|---|---
Base | 6 | unknown
26 | 3 | unknown
57 | 2 | unknown
78 | 1 | yes

### repeticao · alvo 12

Passo | Cubos compatíveis | Veredito
---|---|---
Base | 6 | unknown
26 | 3 | unknown
26 | 3 | unknown
26 | 3 | unknown

### incompatibilidade · alvo 12

Passo | Cubos compatíveis | Veredito
---|---|---
Base | 6 | unknown
35 | 0 | conflict

### antipodalidade · alvo 34

Passo | Cubos compatíveis | Veredito
---|---|---
Base | 60 | unknown
47 | 24 | yes

### biparticao · alvo 17

Passo | Cubos compatíveis | Veredito
---|---|---
Base | 60 | unknown
37 | 24 | no

[Dados da base e das contribuições](oficina009.json) · [Código](lens009.py) · [Contribuir](CONTRIBUTING.md)
