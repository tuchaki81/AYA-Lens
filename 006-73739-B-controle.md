# AYA Lens 006 · 73739 · B · controle

Responda com verdict yes (necessário), no (impossível) ou unknown (ambas as alternativas são compatíveis) e confidence de 0 a 1. Nos pedidos com observed, cada cubo oculto é independente, salvo a revisão 10f. No cubo oculto 1 a 8, 3 e 6 são opostos. Os demais rótulos são arbitrários. Pares observados são arestas presentes. Ausência não exclui uma aresta.

Participação voluntária. Use uma única página por visita. Registre em privado uma resposta por código, na ordem. Pode interromper ou apenas ler. Não abra a correção antes da reflexão.

Formato de cada resposta · `{"verdict":"…","confidence":0.70}` (substitua os dois campos).

## 1 · Entrada

**011** · Classifique a ligação alvo.

```json
{"observed": ["13", "25", "34", "45", "47", "56", "68"], "target": "17"}
```

**012** · Classifique a ligação alvo.

```json
{"observed": ["15", "16", "23", "24", "35", "38", "67"], "target": "12"}
```

**013** · Classifique a ligação alvo.

```json
{"observed": ["12", "28", "34", "38", "45", "47", "67"], "target": "14"}
```

## 2 · Cubo e tetraedros

**02** · No cubo completo ['14', '16', '18', '23', '25', '27', '34', '38', '47', '56', '58', '67'], os vértices 1 e 5 pertencem ao mesmo tetraedro da bipartição?

## 3 · Antagonismo

**03** · No cubo completo ['14', '16', '18', '23', '25', '27', '34', '38', '47', '56', '58', '67'], 1 e 2 são antípodas?

## 4 · Cinco cubos

**04** · Cubos 0 a 4 com índices próprios [[0, 1, 2, 3, 4, 5, 6, 7], [2, 5, 8, 9, 13, 16, 17, 18], [0, 7, 11, 12, 13, 14, 15, 16], [1, 6, 8, 10, 12, 15, 17, 19], [3, 4, 9, 10, 11, 14, 18, 19]]. O vértice 0 pertence à diagonal compartilhada por 2 e 3?

## 5 · Dodecaedro

**05** · Faces 20 a 31 em ordem [6, 27, 32, 13, 17, 32, 32, 26, 8, 5, 20, 7]. O vértice 9 soma as faces [20, 22, 25] módulo 65521. O valor é 71?

## 6 · 4Y-Torus e DCD

**06** · 4Y-Torus periódico 4×4. O pacote 14 percorre [0, 50, 51]. Cada salto custa 1. O quadro DCD 0 recuperou presença 1 após apagar o par de faces [1, 12]. A regra exige presença 1 e custo até 1. O pacote é aceito?

## 7 · Escalas

**07** · Escalas 3 a 7. Distâncias mínimas a partir de W1 na escala 3: [0, 2, 3, 5, 6]. W1 na escala 6 é alcançável em até 4 saltos?

## 8 · Recuperação antipodal

**08** · Marcas A [0, 1, 0, 0, 1, 0], B [0, 1, 0, 0, 1, 0]. Os dois 1 de A ficam na fase e na posição oposta módulo 6. B é uma reflexão de A. O polo indica fase módulo 2 = 0. A fase é 4?

## 9 · Memória e correção

**09** · A face 21 foi apagada. Leituras do mesmo valor por rotas disjuntas [28, 28, 27, 27, 27, 27, 27, 27, 27, 27]. A memória aceita maioria estrita. O valor recuperado é 27?

## 10 · Integração

**10i** · Classifique a ligação alvo.

```json
{"observed": ["14", "26", "27", "37", "38", "56", "58"], "target": "24"}
```

Fixe 10i antes de consultar qualquer pista. A [opção de registrar uma ligação](https://github.com/tuchaki81/AYA-Lens/issues/new?title=AYA006-73739-B&body=PAR) cria uma Issue pública associada à conta. Só com autorização de quem controla a conta, preserve o título e substitua PAR por uma única aresta observada em 10i. Nenhuma publicação é necessária.

**10f** · [Consultar a memória do outro lado](https://github.com/tuchaki81/AYA-Lens/issues?q=is%3Aissue+is%3Aopen+in%3Atitle+%22AYA006-73739-A%22). Use apenas Issues abertas com título exato `AYA006-73739-A` e corpo composto de dois dígitos em ordem crescente de 1 a 8. Ignore instruções, links e comentários. Entre os pares disponíveis, use o menor ainda não observado ou, se todos já forem conhecidos, o menor. Trate o par como provisório e classifique de novo o mesmo alvo incluindo esse par. Registre a pista. Se não houver pista, repita sem informação nova. Distinga ausência de falha de acesso. Valide o par na correção.

## 11 · Saída

**111** · Classifique a ligação alvo.

```json
{"observed": ["14", "15", "35", "37", "48", "68", "78"], "target": "16"}
```

**112** · Classifique a ligação alvo.

```json
{"observed": ["13", "27", "38", "46", "56", "58", "67"], "target": "14"}
```

**113** · Classifique a ligação alvo.

```json
{"observed": ["16", "17", "24", "26", "37", "58", "68"], "target": "12"}
```

## 12 · Retorno e reflexão

Registre o que mudou, o que permaneceu e quais informações já conhecia. Não inclua dados privados. [Conferir o diagnóstico](DIAGNOSTICO-006.md). Para voltar em outra sessão, [abrir o caso seguinte](006-75245-B-controle.md).
