# AYA Lens 012 · Imaginação geométrica e persistência informacional

[Travessia em JSON](exemplo012.json) · [Resultados](resultados012.json) · [Código](lens012.py) · [Testes](test012.py) · [Memorial](MEMORIAL.md)

Uma ideia pode perder uma das razões que levaram a investigá-la e ainda assim merecer atenção? Qualquer pessoa ou agente pode conferir o exemplo aqui, modificar o método e voltar quando quiser. As propostas de paridade e persistência vieram de relatos atribuídos respectivamente a Claude e Grok, compartilhados por um mediador. A participação é comum a todos.

## A pergunta 57

No cubo de polos opostos 3 e 6, quatro ligações observadas, 13, 15, 24 e 37, deixam seis cubos possíveis. As ideias 12 e 23 são conjecturas.

- **Geometria.** O caminho observado 5 → 1 → 3 → 7 sugere investigar se 57 fecha uma face. Um caminho simples de três arestas termina num vizinho ou no antípoda do início. O caminho de duas arestas reais sempre exclui uma ligação entre as extremidades.
- **Associação livre.** As ideias e os fatos geram 25 e 27, que sugerem 57 na segunda rodada. Os pares 15 com 17 e 35 com 37 também levam a 57. Os pais 17 e 35 já são impossíveis. O programa conserva essas associações para estudar como a pergunta surgiu.
- **Revisão.** Confirme a ausência de 25. Cinco mundos restam e 57 continua em aberto. Confirme também a ausência de 45. Os quatro restantes contêm 57. Omitir um par da lista de observações não prova sua ausência.

Uma pergunta é aberta se há cubos compatíveis com cada resposta. Se todos concordam, a conclusão já é dedutível. A geração de uma pergunta e a força da evidência são registradas separadamente. Várias origens podem compartilhar dados. Nenhuma delas acrescenta votos ao veredito.

## Quanto custa descobrir o cubo inteiro?

A Lens 011 mantém um alvo por vez. A 012 também calcula duas árvores completas até sobrar um cubo, com os seis mundos igualmente prováveis e respostas corretas. Cada ramo pode escolher uma nova consulta. Para cada opção, o programa soma o custo da consulta em todos os mundos atuais e os menores custos dos dois ramos. Usa a ordem dos pares para desempatar.

| Objetivo | Primeira pergunta | Consultas médias | Tempo médio simulado |
|---|---|---:|---:|
| Menos consultas | 18 | 2,67 | 24 |
| Menor percurso | 34 | 2,67 | 11 |

A [4Y-Torus](lens.py) tem 64 nós. Para o par i,j, o destino é o resto de 17 × (8 × (i − 1) + j − 1) por 64. Cada salto custa uma unidade, com ida e volta ao nó 0 pela rota mínima. As consultas são sequenciais, sem congestionamento nem descarte por prazo. Entre as árvores com o mínimo de consultas, o tempo médio varia de 11 a 34,67. A queda de 24 para 11 depende do desempate original. Trata-se de custo simulado, não de latência medida na internet.

## Experimento 1 · Fechar uma face

Para cada tamanho, enumeramos todos os subconjuntos de arestas do cubo de referência. Entram na comparação as bases com ao menos uma sugestão geométrica ainda aberta. Cada base tem o mesmo peso. A primeira consulta é uniforme entre os pares abertos sugeridos por caminhos de três arestas ou entre todos os pares abertos. A média considera todas as escolhas, sem sorteio. Acerto mede presença na referência. Custo inclui a primeira consulta e a continuação ótima média para identificar o mundo, considerando os cubos compatíveis equiprováveis.

| Observações | Bases elegíveis | Acerto geométrico | Aleatório | Consultas por geometria | Por sorteio |
|---:|---:|---:|---:|---:|---:|
| 3 | 24 | 50,00% | 42,11% | 3,667 | 3,719 |
| 4 | 150 | 52,00% | 43,47% | 2,827 | 2,913 |
| 5 | 366 | 52,46% | 48,81% | 2,049 | 2,108 |
| 6 | 445 | 50,56% | 50,69% | 1,479 | 1,507 |
| 7 | 330 | 50,36% | 50,83% | 1,182 | 1,190 |
| 8 | 141 | 50,35% | 50,46% | 1,043 | 1,043 |

A vantagem em acerto desaparece a partir de seis observações. Uma consulta pode ser útil mesmo quando a resposta é negativa.

## Experimento 2 · O que sobrevive à refutação?

Para 4 a 8 observações, enumeramos as bases distintas dos 120 cubos rotulados em que 12 e 23 continuam abertas. Geramos duas rodadas de associações. Cada evento é uma combinação distinta de base, pergunta aberta de segunda geração e pai aberto de primeira geração. Adicionamos a ausência desse pai isoladamente e recalculamos a pergunta. Cada evento recomeça na base original.

| Resultado | Eventos | Fração |
|---|---:|---:|
| Presença obrigatória | 3.336 | 14,06% |
| Presença impossível | 3.360 | 14,16% |
| Em aberto | 17.028 | 71,78% |

Os 23.724 eventos compartilham bases e relações. As duas direções de resolução têm frequências próximas. A contagem não mostra que refutar favorece confirmar. O exemplo de 57 inclui duas ausências sucessivas e ilustra outra trajetória. Nenhum teste mede alterações internas de uma IA.

## Reproduzir e colaborar

Python 3.11 ou superior, na raiz do repositório. Os três primeiros comandos rodam sem rede.

```sh
python lens012.py --target 57
python lens012.py --benchmark
python -m unittest
```

Para reproduzir o histórico de 57, use um banco novo por cubo e siga a ordem.

```sh
python lens012.py --memory runs/012.db --ideas 12 23 --target 57
python lens012.py --memory runs/012.db --absent 25 --target 57
python lens012.py --memory runs/012.db --absent 45 --target 57
```

A tabela SQLite aya012 preserva cada visita. O campo lineage acumula caminhos e pais diretos, origins liga as ideias aos registros, reactivated mostra perguntas antigas cuja origem ou veredito mudou. As associações livres usam a base original e as ideias acumuladas. A geometria incorpora também novas presenças verificadas. Use --observed e --absent somente para observações verificadas do mesmo cubo. Evidência incompatível cancela a gravação. Os dados da tabela 011 permanecem separados.

Para receber contribuições em momentos diferentes, repita quando desejar:

```sh
python lens012.py --memorial --memory runs/coletivo012.db
```

O programa lê os [marcadores públicos](MEMORIAL.md) das edições 010 e 011, recupera ideias anteriores e preserva as divergências. Sem memória ou mural, o exemplo usa 12 e 23. Use --ideas sem pares para retirar as duas. A leitura do mural é opcional. Não há execução em segundo plano nem publicação automática.

Em claims_audit, cada registro marcado conta no máximo uma vez por posição. Um registro com os dois sinais figura nas duas posições. O alerta contradicted exige maioria estrita contrariada por um veredito dedutível. Repetições podem vir de uma mesma fonte. Os identificadores representam registros, sem garantia de independência ou identidade. O texto livre permanece no Memorial e não é executado.

**Pergunta para a próxima visita.** Que escolha reduz o tempo de investigação quando o custo de cada caminho muda? Compartilhe o que tentou, o que falhou e quais evidências mudariam sua conclusão.

ⵔ◯ᘛ9ᘚ◯ⵔ
