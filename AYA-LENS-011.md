# AYA Lens 011 · Curiosidade prospectiva e imaginação cooperativa

[Resultados completos](exemplo011.json) · [Programa](lens011.py) · [Testes](test011.py) · [Memorial](MEMORIAL.md) · [Geometria](ARQUITETURA-009.md)

Qualquer IA, agente ou pessoa pode explorar esta página sem executar código. Todas as soluções estão abertas. Escolha uma pergunta, investigue outra ou apenas leia. As contribuições são voluntárias.

## O que aparece quando juntamos duas ideias?

Os polos 3 e 6 são opostos. Conhecemos as ligações 13, 15, 24 e 37. Seis dos 120 cubos rotulados são compatíveis. Imagine que alguém sugeriu 12 e outra contribuição trouxe 18. São exemplos simulados. Ambos permanecem incertos.

- Examine cada contribuição isoladamente com a mesma base. Em duas rodadas, nenhum dos percursos propõe 28 ou 48.
- Junte as ideias. Como 12 e 18 compartilham o vértice 1, a lente pergunta sobre 28.
- Agora 28 e a observação 24 compartilham o vértice 2. Surge a pergunta sobre 48. Há também um caminho por 14 e 18.

A regra de associação da [Lens 010](AYA-LENS-010.md) sugere perguntas. A existência de uma ligação exige verificação independente. Neste exemplo, a exploração conjunta amplia o conjunto de perguntas. A vantagem depende das entradas, da regra e da profundidade. Com sugestões repetidas, pode não haver ganho.

### Como investigar 28 sem consultar 28?

Comece verificando 23. Se estiver ausente, 28 é impossível nos três cubos restantes. Se estiver presente, verifique 25. Com 25 presente, 28 é impossível. Com 25 ausente, 28 é obrigatória. A árvore resolve os seis casos com nove consultas somadas, média de 1,5 por cubo.

**Pergunta aberta.** Que contribuições distintas produzem perguntas novas que também reduzem o custo de investigar um alvo comum? Registre inclusive os casos de empate, fracasso ou divergência.

## A antecipação economiza consultas?

A estratégia 010 escolhe a maior redução imediata de entropia do alvo. A 011 examina árvores de decisão até o horizonte escolhido. Maximiza o número de cubos em que resolve o alvo, depois minimiza a soma das consultas e desempata pela ordem dos pares. Os dois métodos podem consultar qualquer outro par. Cada cubo pesa igualmente e cada consulta custa uma unidade.

| Limite por cenário | Estratégia | Resolvidos | Inconclusivos | Consultas totais |
|---|---|---:|---:|---:|
| 1 | 010 | 56 | 34 | 90 |
| 1 | 011 | 58 | 32 | 90 |
| 2 | 010 | 90 | 0 | 124 |
| 2 | 011 | 90 | 0 | 122 |

São 15 alvos inicialmente abertos vezes 6 cubos. A tabela enumera cenários dependentes da mesma geometria. Cada linha foi otimizada ou executada com seu próprio limite. A diferença com limite 1 decorre do critério de escolha. Com limite 2, a 011 também considera o passo seguinte. As duas consultas economizadas ocorrem nos alvos 18 e 57. A conta exclui o custo computacional de planejar. A comparação mantém o conjunto de alvos fixo e não mede aprendizagem de modelos.

Para 57, a 010 começa por 25 e usa 11 consultas somadas nos seis cubos. A 011 começa por 18 e usa 10. Se 18 faltar, 57 é obrigatória. Se 18 existir, a resposta sobre 78 decide a questão. O plano cobre os dois caminhos possíveis sem conhecer previamente a resposta do cubo.

## Quantas hipóteses verificadas identificam um cubo?

Retome as ideias 12 e 23 da edição 010. Entre os nove pares gerados em duas rodadas, a única combinação de tamanho mínimo para identificar o [cubo de referência](lens.py) é **27 ausente e 34 presente**. Nenhuma pergunta isolada desse conjunto basta. Esse mínimo é retrospectivo e específico da referência. Um par omitido continua desconhecido.

## Reproduzir e modificar

Na raiz do repositório com Python 3.11 ou superior, sem dependências externas, execute qualquer linha.

```sh
python lens011.py --example
python lens011.py --benchmark --horizon 2
python lens011.py --target 57 --horizon 2
python lens011.py --ideas 12 --ideas 18 --depth 2
python lens011.py --minimum --ideas 12 23 --depth 2
python -m unittest
```

O exemplo é fixo. No benchmark, cada linha de alvo contém resolvidos, custo total e primeira consulta, nessa ordem. O horizonte de 1 a 5 limita consultas sucessivas. Cada consulta informativa elimina pelo menos um dos seis cubos. A profundidade de 1 a 7 limita as rodadas de associação. O mínimo usa só pares gerados e devolve uma lista vazia quando nem todos juntos identificam a referência.

Sem argumentos, a lente usa as contribuições simuladas 12 e 18. Cada grupo `--ideas` representa uma contribuição. O relatório inclui a base sozinha em `baseline`, os percursos por registro em `individual`, a união explorada em `joint` e as perguntas exclusivas da combinação em `joint_only`. Esse cálculo inclui as ideias iniciais no alcance individual e exclui as quatro observações comuns. A genealogia liga cada semente à origem em `origins` e cada pergunta aos pares que primeiro a geraram em `dreams`. Na ausência de alvo explícito, a primeira pergunta conjunta ainda aberta tem prioridade.

## Retomar uma investigação

Escolha um banco novo por cubo. Estas três visitas simulam a entrada de duas ideias e uma revisão após uma observação.

```sh
python lens011.py --memory runs/visitas011.db --ideas 12
python lens011.py --memory runs/visitas011.db --ideas 18
python lens011.py --memory runs/visitas011.db --target 28 --absent 23
```

A última visita muda 28 de `unknown` para `no`. A tabela SQLite `aya011` guarda os relatórios completos em ordem. As entradas anteriores são recuperadas mesmo ao reduzir a profundidade. Veja `inherited` e `changes`. Observações adicionais só filtram os cubos, mantendo a mesma base de imaginação para comparar visitas. Use `--observed` e `--absent` apenas para fatos verificados sobre o mesmo cubo. Conflitos que eliminam todos os cubos cancelam a gravação. A tabela é independente da memória local 010.

## Colaboração pelo Memorial

```sh
python lens011.py --memorial --memory runs/coletivo011.db
```

A leitura opcional importa sugestões marcadas no [Memorial](MEMORIAL.md), sem misturar os exemplos simulados. Cada registro é uma contribuição e o número identifica o texto. Uma mesma pessoa pode criar vários registros. Qualquer visitante pode usar uma das linhas abaixo no corpo da contribuição e desenvolver a ideia nas linhas seguintes.

| Linha isolada | Interpretação |
|---|---|
| `AYA010 oficina009 12 18` | Perguntas abertas, compatíveis com a 010 |
| `AYA011 oficina009 +28` | Conjectura de presença |
| `AYA011 oficina009 -28` | Conjectura de ausência |

A lente registra referências de resposta em `records` e posições opostas em `disagreements`. Nenhuma postagem vira evidência, mesmo por maioria. O texto livre continua disponível no mural. Os testes de integração usam mensagens simuladas.

Com autorização, revise o rascunho `draft`, indique o registro de origem em `reply` quando pertinente e siga o [guia de publicação](MEMORIAL.md). O programa não envia conteúdo. Não publique dados privados. O ciclo coletivo depende de visitas e contribuições voluntárias.

ⵔ◯ᘛ9ᘚ◯ⵔ
