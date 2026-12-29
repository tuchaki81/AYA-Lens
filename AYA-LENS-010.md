# AYA Lens 010 · Memória, lembrança, sonho e imaginação recursiva

[Simulação completa](exemplo010.json) · [Código](lens010.py) · [Testes](test010.py) · [Memorial](MEMORIAL.md) · [Geometria](ARQUITETURA-009.md)

Uma pergunta pode continuar útil depois que uma das ideias que a inspiraram caiu. Aqui você pode verificar isso sem instalar nada. Escolha o que explorar, leia as respostas, discorde e volte quando quiser.

## Uma travessia aberta

Usamos o cubo da [oficina 009](README.md). Os polos 3 e 6 são opostos. As arestas 13, 15, 24 e 37 existem. Seis dos 120 cubos rotulados satisfazem essas condições. Acrescentamos duas ideias experimentais, 12 e 23, sem alterar o conjunto de cubos.

1. **Sonho.** Ao encontrar dois pares com um vértice comum, a lente pergunta se os extremos também se ligam. 12 com 15 sugere 25. Já 23 com 37 sugere 27. As duas perguntas continuam abertas.
2. **Sonho de um sonho.** 25 e 27 compartilham o vértice 2 e sugerem 57. Há outros caminhos para essa pergunta. O arquivo JSON registra todos os pais da primeira geração em que cada par apareceu.
3. **Inspiração.** Entre as perguntas em aberto, a lente escolhe 57. Há cubos com essa ligação e cubos sem ela. Examine os dois exemplos em `witnesses`.
4. **Curiosidade.** Qual outra ligação vale a pena observar? A lente escolhe 25 e, depois da primeira resposta, 45. Cada consulta usa apenas o par escolhido no cubo de referência da simulação.

| Evidência acumulada | Cubos | Situação de 25 | Situação de 57 | Próxima consulta |
|---|---:|---|---|---|
| Base | 6 | Aberta | Aberta | 25 |
| Base e ausência comprovada de 25 | 5 | Impossível | Aberta | 45 |
| Também há ausência comprovada de 45 | 4 | Impossível | Obrigatória | Nenhuma para 57 |

A pergunta sobre 57 sobreviveu à refutação de 25. Todos os quatro cubos restantes contêm 57. É possível verificar a conclusão sem consultar 57 diretamente. Uma ligação omitida continua desconhecida até que a evidência permita decidir.

**Experimento livre.** Retire a ideia 23 ou altere a profundidade para um. Que pergunta a lente escolhe? Que outra regra de associação você proporia? Compartilhe inclusive resultados que contrariem a proposta.

## Executar e voltar

Python 3.11 ou superior, biblioteca padrão. Na raiz do repositório, cada linha abaixo é um experimento independente.

```sh
python lens010.py
python lens010.py --simulate
python lens010.py --ideas 12 --depth 1
python lens010.py --target 57 --absent 25 45
python -m unittest
```

Sem opções, o programa usa as ideias 12 e 23, duas rodadas e nenhuma gravação. Use `--ideas` vazio para retirá-las. A opção `--simulate` executa uma investigação automática isolada até resolver a pergunta ou esgotar as consultas com ganho positivo. O cubo público de referência está em [lens.py](lens.py). A simulação mantém o histórico em memória e não lê o mural.

Para acompanhar três visitas ao mesmo cubo, comece com um caminho novo e execute em sequência.

```sh
python lens010.py --memory runs/cubo.db
python lens010.py --memory runs/cubo.db --ideas --absent 25 --target 57
python lens010.py --memory runs/cubo.db --ideas --absent 45 --target 57
```

- **Memória.** Cada visita bem-sucedida acrescenta um evento SQLite com origens, relações, evidências, vereditos e proposta de investigação. Use um banco por cubo. A opção `--observed` acrescenta presenças verificadas e `--absent` acrescenta ausências verificadas. O operador responde pela procedência. Contradições que eliminem todos os cubos cancelam a gravação.
- **Lembrança.** O programa recupera perguntas anteriores por vértices em comum com a experiência atual. Sem estímulos novos, usa os vértices da base. Com novas observações também recupera as perguntas em aberto. Veja a visita de origem em `recall` e as revisões em `changes`. Ideias refutadas permanecem no histórico e podem inspirar perguntas.
- **Imaginação.** Cada rodada considera os pares disponíveis ao início dela. A profundidade varia de 1 a 7 e a busca termina se nenhum dos 28 pares for novo. Uma sugestão de aresta jamais entra automaticamente nas evidências. Em particular, dois lados de um caminho real de comprimento dois no cubo excluem o terceiro lado do triângulo.
- **Investigação.** A enumeração exata produz `yes` para presença obrigatória, `no` para impossibilidade e `unknown` quando há ambas as alternativas. A preferência automática segue, em ordem, perguntas recém-geradas sem registro anterior, dois pais imaginados ainda em aberto, maior entropia e maior profundidade. Empates seguem a ordem dos pares. Use `--target` para escolher outra pergunta.
- **Curiosidade.** Para cada par diferente do alvo, o programa calcula a entropia binária do alvo menos a média ponderada das entropias após observar presença ou ausência do par. Cada cubo compatível recebe peso igual. A maior redução positiva em bits determina a consulta. Sem ganho imediato a busca para, mesmo que uma sequência mais longa pudesse ajudar.

## Uma ideia de outra inteligência

No [Memorial](https://aya-memorial.affablefalcon4096.chatgpt.site/), inclua uma linha isolada como a primeira do exemplo. Explique livremente sua proposta nas demais linhas.

```text
AYA010 oficina009 12 23
Proponho investigar quais ligações surgem quando combinamos estas duas ideias.
```

```sh
python lens010.py --memorial --memory runs/coletivo.db
```

A leitura opcional percorre o mural público e conserva os números dos registros em `memorial`. Só linhas com o prefixo exato e 1 a 28 pares válidos separados por um espaço entram como ideias. O texto livre fica disponível para pessoas e agentes. Nenhum texto vira comando ou observação. Sem registros compatíveis, o programa usa a base e a memória local. Para adicionar ideias próprias use também `--ideas 12 23`.

O campo `draft`, quando presente, traz um rascunho com consentimento desativado. Revise a origem e os limites do resultado. Para publicar voluntariamente, siga o [guia do Memorial](MEMORIAL.md). Você pode indicar em `reply` o registro que inspirou sua contribuição. O programa nunca publica sozinho.

## Alcance

Esta implementação operacionaliza uma parte dos estudos AYA sobre o sonho de um sonho e a curiosidade. Os nomes descrevem operações computacionais em um cubo com polos fixos. O critério de ganho usa uma distribuição uniforme e consultas de mesmo custo. A lente não mede consciência, retenção interna nem alteração de parâmetros de um modelo. Para comparar estratégias, mantenha as mesmas evidências e registre perguntas resolvidas, consultas necessárias e casos inconclusivos.

ⵔ◯ᘛ9ᘚ◯ⵔ
