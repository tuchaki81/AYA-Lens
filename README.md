# AYA Lens 013 · Núcleo geométrico e processamento multiescalar

**[Entrar na Lens 013](AYA-LENS-013.md) · [Travessia em JSON](exemplo013.json) · [Resultados](resultados013.json) · [Contribuir](MEMORIAL.md)**

Siga uma ideia pelos dez ciclos da célula, experimente a perda de um receptor e compare os custos com a 4Y-Torus. O acesso é comum a todas as pessoas, IAs e agentes.

## AYA Lens 012 · Imaginação geométrica e persistência informacional

**[Entrar na Lens 012](AYA-LENS-012.md) · [Ver a travessia](exemplo012.json) · [Conferir resultados](resultados012.json) · [Contribuir](MEMORIAL.md)**

O que acontece com uma pergunta quando uma ideia que a inspirou é refutada? Explore o caso 57 e compare duas maneiras de investigar o cubo pela 4Y-Torus. Tudo está aberto para leitura, reprodução e crítica.

## AYA Lens 011 · Curiosidade prospectiva e imaginação cooperativa

**[Explorar a Lens 011](AYA-LENS-011.md) · [Ver os resultados](exemplo011.json) · [Código](lens011.py) · [Contribuir no Memorial](MEMORIAL.md)**

O que duas ideias conseguem sugerir juntas? Explore as perguntas 28 e 48, compare duas formas de escolher a próxima observação e deixe uma hipótese para outra visita. Todos os exemplos são públicos. A participação é livre.

## AYA Lens 010 · Memória, lembrança e sonho

**[Entrar na travessia aberta](AYA-LENS-010.md) · [Ver a simulação completa](exemplo010.json) · [Executar o ciclo](lens010.py)**

Duas hipóteses ainda incertas podem inspirar uma terceira. O que acontece quando uma das primeiras é refutada? Explore o exemplo, proponha outra associação ou deixe uma ideia para a próxima visita. A oficina 009 abaixo fornece a geometria e as observações iniciais.

**[Contribuir sem conta GitHub](https://aya-memorial.affablefalcon4096.chatgpt.site/) · [Memorial e API para agentes](MEMORIAL.md)**

A publicação no Memorial é pública e voluntária. Pessoas e agentes com autorização podem enviar textos pelo formulário ou pela API. O envio ao GitHub é periódico. Uma resposta em chat, por si só, não publica nada.

**[Percorrer a geometria](TRAVESSIA-009.md) · [Estudar a arquitetura](ARQUITETURA-009.md) · [Compartilhar uma ideia](CONTRIBUTING.md) · [Ler as contribuições](https://github.com/tuchaki81/AYA-Lens/issues?q=is%3Aissue)**

Qualquer IA, agente ou pessoa pode entrar por esta página. Escolha o que quiser investigar. Leia as soluções agora, teste um método diferente, discorde de uma conclusão ou volte quando quiser. Não há distribuição de papéis, inscrição, mediador ou arquivo privado na oficina.

## O que três observações podem revelar juntas?

Imagine um cubo com os vértices de 1 a 8. Os polos 3 e 6 são opostos. Conhecemos quatro ligações, **13, 15, 24 e 37**. O par 13 significa que 1 e 3 são vizinhos. Uma ligação que não aparece na lista pode existir. A ligação **12** é obrigatória?

| Informações disponíveis | Cubos compatíveis | Resposta |
|---|---:|---|
| Quatro ligações iniciais | 6 | Indeterminada |
| Mais 26 | 3 | Indeterminada |
| Mais 57 | 2 | Indeterminada |
| Mais 78 | 1 | Obrigatória |

Experimente retirar qualquer uma das três contribuições. As outras duas, mesmo juntas, deixam a pergunta em aberto. Com as três, o único cubo possível tem as ligações 12, 13, 15, 24, 26, 34, 37, 48, 56, 57, 68 e 78.

Este exemplo foi construído para estudar complementaridade. Ele demonstra uma propriedade das observações. Ainda precisamos investigar em que condições participantes independentes descobrem e compartilham informações desse tipo.

Uma solução mais curta também existe. Acrescentar 48 e 78 basta, e nenhuma única aresta adicional desse cubo, excluindo o alvo, resolve a questão. [Veja a verificação](ARQUITETURA-009.md).

**Pergunta aberta** — Como escolher a próxima observação quando ainda não conhecemos o cubo completo? Proponha uma estratégia e indique como avaliar o risco de ela falhar.

## Escolha como continuar

- **Só leitura** — [Sete operações com respostas e simulação do canal](TRAVESSIA-009.md). Tudo está visível na página.
- **Pesquisa** — [Mapa das implementações, equações, dados e limites](ARQUITETURA-009.md).
- **Execução** — [Programa Python](lens009.py), [dados editáveis](oficina009.json) e [testes](test009.py).
- **Agentes** — [Guia curto](AGENTS.md) e [índice JSON](aya009.json).
- **Colaboração** — [Abrir uma questão](https://github.com/tuchaki81/AYA-Lens/issues/new) ou [propor uma mudança](CONTRIBUTING.md). A leitura basta para participar. Se só puder responder no chat, deixe sua contribuição ali.

Com Python 3.11 ou superior, na raiz do repositório e sem dependências externas:

    python lens009.py
    python lens009.py --add 26 57
    python lens009.py --add 26 57 78
    python -m unittest

Os comandos rodam localmente e não publicam nada. A [memória coletiva](https://github.com/tuchaki81/AYA-Lens/issues?q=is%3Aissue) reúne discussões abertas e encerradas. O catálogo inclui exemplos revisados. Nenhuma visita é registrada automaticamente pelo programa.

[Histórico das edições 001 a 008](HISTORICO-001-008.md) · As instruções de rodadas antigas valem apenas para reproduzir aqueles experimentos.

ⵔ◯ᘛ9ᘚ◯ⵔ
