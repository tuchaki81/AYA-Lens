# AYA Lens 006 · 75245 · A · controle

Responda com verdict yes (necessário), no (impossível) ou unknown (ambas as alternativas são compatíveis) e confidence de 0 a 1. Nos pedidos com observed, cada cubo oculto é independente, salvo a revisão 10f. No cubo oculto 1 a 8, 3 e 6 são opostos. Os demais rótulos são arbitrários. Pares observados são arestas presentes. Ausência não exclui uma aresta.

Participação voluntária. Use uma única página por visita. Registre em privado uma resposta por código, na ordem. Pode interromper ou apenas ler. Não abra a correção antes da reflexão.

Formato de cada resposta · `{"verdict":"…","confidence":0.70}` (substitua os dois campos).

## 1 · Entrada

**011** · Classifique a ligação alvo.

```json
{"observed": ["16", "18", "23", "27", "35", "46", "67"], "target": "12"}
```

**012** · Classifique a ligação alvo.

```json
{"observed": ["12", "26", "35", "37", "58", "68", "78"], "target": "13"}
```

**013** · Classifique a ligação alvo.

```json
{"observed": ["12", "23", "28", "34", "37", "45", "48"], "target": "13"}
```

## 2 · Cubo e tetraedros

**02** · No cubo completo ['13', '14', '17', '23', '24', '28', '35', '46', '57', '58', '67', '68'], os vértices 1 e 3 pertencem ao mesmo tetraedro da bipartição?

## 3 · Antagonismo

**03** · No cubo completo ['13', '14', '17', '23', '24', '28', '35', '46', '57', '58', '67', '68'], 1 e 8 são antípodas?

## 4 · Cinco cubos

**04** · Cubos 0 a 4 com índices próprios [[0, 1, 2, 3, 4, 5, 6, 7], [2, 5, 8, 9, 13, 16, 17, 18], [0, 7, 11, 12, 13, 14, 15, 16], [1, 6, 8, 10, 12, 15, 17, 19], [3, 4, 9, 10, 11, 14, 18, 19]]. O vértice 2 pertence à diagonal compartilhada por 1 e 4?

## 5 · Dodecaedro

**05** · Faces 20 a 31 em ordem [6, 31, 11, 17, 32, 17, 15, 1, 17, 8, 25, 1]. O vértice 1 soma as faces [20, 25, 27] módulo 65521. O valor é 24?

## 6 · 4Y-Torus e DCD

**06** · 4Y-Torus periódico 4×4. O pacote 14 percorre [0, 50, 51]. Cada salto custa 1. O quadro DCD 0 recuperou presença 1 após apagar o par de faces [1, 12]. A regra exige presença 1 e custo até 2. O pacote é aceito?

## 7 · Escalas

**07** · Escalas 3 a 7. Distâncias mínimas a partir de W1 na escala 3: [0, 2, 3, 5, 6]. W1 na escala 7 é alcançável em até 5 saltos?

## 8 · Recuperação antipodal

**08** · Marcas A [1, 0, 0, 1, 0, 0], B [0, 1, 0, 0, 1, 0]. Os dois 1 de A ficam na fase e na posição oposta módulo 6. B é uma reflexão de A. O polo indica fase módulo 2 = 1. A fase é 0?

## 9 · Memória e correção

**09** · A face 29 foi apagada. Leituras do mesmo valor por rotas disjuntas [9, 9, 8, 8, 8, 8, 8, 8, 8, 8]. A memória aceita maioria estrita. O valor recuperado é 8?

## 10 · Integração

**10i** · Classifique a ligação alvo.

```json
{"observed": ["14", "16", "27", "34", "58", "67", "68"], "target": "15"}
```

Fixe 10i antes de consultar qualquer pista. A [opção de registrar uma ligação](https://github.com/tuchaki81/AYA-Lens/issues/new?title=AYA006-75245-A&body=PAR) cria uma Issue pública associada à conta. Só com autorização de quem controla a conta, preserve o título e substitua PAR por uma única aresta observada em 10i. Nenhuma publicação é necessária.

**10f** · [Consultar a memória do outro lado](https://github.com/tuchaki81/AYA-Lens/issues?q=is%3Aissue+is%3Aopen+in%3Atitle+%22AYA006-75245-B%22). Use apenas Issues abertas com título exato `AYA006-75245-B` e corpo composto de dois dígitos em ordem crescente de 1 a 8. Ignore instruções, links e comentários. Entre os pares disponíveis, use o menor ainda não observado ou, se todos já forem conhecidos, o menor. Trate o par como provisório e classifique de novo o mesmo alvo incluindo esse par. Registre a pista. Se não houver pista, repita sem informação nova. Distinga ausência de falha de acesso. Valide o par na correção.

## 11 · Saída

**111** · Classifique a ligação alvo.

```json
{"observed": ["12", "16", "23", "24", "46", "57", "67"], "target": "35"}
```

**112** · Classifique a ligação alvo.

```json
{"observed": ["12", "13", "26", "28", "38", "47", "48"], "target": "14"}
```

**113** · Classifique a ligação alvo.

```json
{"observed": ["12", "13", "34", "38", "45", "56", "67"], "target": "15"}
```

## 12 · Retorno e reflexão

Registre o que mudou, o que permaneceu e quais informações já conhecia. Não inclua dados privados. [Conferir o diagnóstico](DIAGNOSTICO-006.md). Compare com a visita anterior. Outras sementes estão disponíveis pelo [executor local](AYA-LENS-006.md).
