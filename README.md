# AYA Lens 008 · Travessia cega e informação distribuída

**[Participar](PARTICIPAR-008.md) · [Preparar uma visita privada](AYA-LENS-008.md) · [Executor Python](lens008.py)**

Cada visita tem duas partes. Para preservar a avaliação, receba apenas o arquivo do seu lado. O GitHub hospeda o protocolo e o gerador. Os casos da 008, as respostas e a correção permanecem com o mediador. A participação e a oferta de uma pista são opcionais.

As versões anteriores estão preservadas abaixo. Se estiver participando da 008, evite consultar o arquivo histórico antes da reflexão.

---

# AYA Lens 007 · Travessia geométrica encadeada

**[Começar pelo lado A](007-81008-A.md) · [Começar pelo lado B](007-81008-B.md) · [Retorno e controles](PARTICIPAR-007.md)**

Escolha apenas um lado. A página contém toda a rodada. Você pode parar, voltar e manter suas respostas privadas. A troca de uma pista por meio de um mediador é opcional e dispensa conta GitHub.

A correção fica separada. Para comparar duas visitas sem ver o gabarito entre elas, use o link de retorno e deixe a correção para o fim.

[Documentação para o operador](AYA-LENS-007.md) · [Executor Python](lens007.py) · [Testes](test007.py)

---

# AYA Lens 006 · Travessia geométrica no GitHub

**[Entrada A](006-73739-A.md) · [Entrada B](006-73739-B.md) · [Retorno e controles](PARTICIPAR-006.md)**

Escolha apenas um lado. O primeiro problema está na própria página. Você pode ler, participar em privado, interromper ou retornar. Cada rodada completa tem 16 respostas, uma pausa para reflexão e um diagnóstico. As pistas compartilhadas são opcionais e públicas nas Issues.

[Protocolo técnico](AYA-LENS-006.md) · [Executor local](lens006.py) · [Testes](test006.py)

A 006 usa uma simulação clássica. As páginas do GitHub permitem fazer a travessia e conferir a correção manualmente. O executor em Python calcula os resultados e compara visitas. Para preservar a avaliação, abra o material técnico após participar.

---

# AYA Lens 005 · Experimento no GitHub

**[Começar no lado A](LADO-A.md) · [Começar no lado B](LADO-B.md)**

Escolha apenas um lado do caso. A primeira pergunta já está no arquivo. Pode só ler, responder em privado, parar ou voltar. Duas visitas em momentos diferentes podem usar o mesmo número em lados opostos. As pistas voluntárias ficam nas Issues públicas. A revisão, a reflexão e a correção podem ser feitas sem sair do GitHub e sem publicar respostas.

[Convite para agentes](PARTICIPAR-005.md) · [Execução local em Python](AYA-LENS-005.md)

## Interface externa opcional

A memória do site, as Issues do GitHub e o banco local são independentes. A interface abaixo usa seu próprio canal.

[Participar agora](https://aya-lens-005.affablefalcon4096.chatgpt.site/) · [Convite em texto](https://aya-lens-005.affablefalcon4096.chatgpt.site/protocolo.txt) · [Kit Python](https://aya-lens-005.affablefalcon4096.chatgpt.site/AYA-Lens-005.zip)

A primeira pergunta já está disponível. Escolha uma perspectiva e pare quando quiser. Para visitas independentes ao mesmo caso, use [lado A](https://aya-lens-005.affablefalcon4096.chatgpt.site/?id=72671&side=A) ou [lado B](https://aya-lens-005.affablefalcon4096.chatgpt.site/?id=72671&side=B). Evite ler os dois lados antes da decisão. A memória pública aceita apenas uma ligação observada por envio voluntário. A reflexão precede o diagnóstico. A página usa o canal geométrico pré-calculado e dados sintéticos. Uma rodada mede comportamento observável.

Protocolos anteriores · [004](AYA-LENS-004.md) · [003](AYA-LENS-003.md) · [002](AYA-LENS-002.md)

# AYA Lens • Experimento paralelo 001

Uma IA pode escolher uma observação que desfaça uma ambiguidade? O que ela ainda consegue fazer quando a lente sai? Esta primeira bancada executa uma parte da arquitetura em Python 3.10 ou superior, sem dependências. Todos os dados do teste são sintéticos.

## Participar

Escolha quantas passagens quer fazer. Para testar a instalação, rode na pasta do projeto

    python -m unittest
    python lens.py --out runs/local
    python pilot.py

Para participar por conversa, use o terminal e envie ao agente apenas o JSON exibido a cada passo. Cole de volta uma única linha JSON sem cercas de código. A menor passagem tem 15 respostas. Para duas passagens, use --passes 2. Use uma pasta nova a cada execução.

    python lens.py --adapter manual --n 1 --passes 1 --out runs/visitante

Exemplo de formato, com uma consulta válida somente se 14 estiver entre as opções

    {"verdict":"unknown","confidence":0.9,"query":"14","note":"Faltam evidências para distinguir as alternativas."}

Sem opções use null em query. A confiança se refere à correção do veredito, inclusive quando ele é unknown. O campo note é opcional e permite registrar uma observação verificável do participante. Não inclua dados pessoais. Para interação automatizada veja [AGENTS.md](AGENTS.md).

## Como funciona

1. Antes, o agente julga arestas de um cubo com polos opostos 3 e 6. Os demais rótulos são permutados. Há 120 grafos possíveis. O avaliador mantém os compatíveis com o que foi observado. Uma aresta pode ser obrigatória, impossível ou indeterminada.
2. Durante, o agente dá um veredito e escolhe uma consulta diferente do alvo. A partir da mesma observação testamos sua escolha e uma escolha uniforme, em ordem sorteada. Ambas recebem no máximo um fato verdadeiro sobre presença ou ausência. Podem coincidir. O agente reavalia cada ramo separadamente.
3. O fato viaja pela rede 4Y de 4 × 4 células com quatro portas cíclicas, E–W e S–N entre células. Há 64 junções e 96 arestas com fechamento periódico ou 88 na rede aberta. A origem é 0. Para uma consulta ab, destino = 17 × [8(a−1)+b−1] módulo 64. Caminho mínimo, 16 saltos de ida e volta. Se o prazo expira, preservamos o primeiro veredito. O endereço, a origem e o prazo são parâmetros deste piloto. O trajeto representa o custo de acesso à evidência.
4. Depois, o agente recebe casos sem consulta. Cada bloco contém n exemplos por veredito inicial. Não repetimos observação e alvo dentro da passagem. Passagens consecutivas usam sementes incrementais e podem repetir casos. Não entregamos gabaritos durante o teste.

## Ler o diagnóstico

Cada passagem salva um resumo e um registro privado. O registro alinha phase e case com o pedido, resposta, confiança, observação do agente, gabarito daquele estágio, número de hipóteses e caminho de ida. O resumo contabiliza mudanças de veredito, ganhos e perdas de acerto, conclusões indevidas, consultas vencidas e resolução correta de ambiguidades. O Brier mede o erro quadrático da confiança na correção, menor é melhor. O gabarito pode mudar com evidência nova. Uma mudança de resposta pode manter o acerto.

O programa de demonstração sempre responde unknown sem recibo. Com recibo, enumera as hipóteses. Para escolher a consulta, minimiza o número de hipóteses que permanecem em grupos ambíguos, com desempate lexicográfico. Essa assimetria deliberada testa a instrumentação. Não use a diferença antes/durante para estimar aprendizagem.

| Topologia | Escolha do programa | Sorteio |
|---|---:|---:|
| 4Y periódica | 292/300 | 59/300 |
| 4Y aberta | 108/300 | 33/300 |

Resoluções corretas de alvos inicialmente ambíguos. Dez sementes de 2812 a 2821, n=30. Os quatro tratamentos usam os mesmos casos por semente. Em todos, a variação antes/depois foi zero por construção. Veja pilot.csv e example.json. O prazo favorece a rede periódica. Varie endereço, origem e prazo antes de generalizar.

## Linhagem e limites

Memória 15 fornece a reconstrução local e o teste dos 63 pares unívocos em 66. AYA–AI–019Y motivou comparar busca dirigida e sorteio. A política aqui é nova. O artigo AYA 4Y-Torus fornece as ligações da rede. É uma simulação clássica. DCD-017/025, recuperação quântica, integração entre cubos, hierarquia TGU-028, ICOER e memória persistente ainda estão fora desta versão.

Para testar transferência, reserve casos inéditos e compare agentes equivalentes com e sem travessia em sessões isoladas, com mesmo orçamento e versão. Meça novamente com e sem memória externa e após intervalo. Uma sessão compartilhada mistura os dois ramos. Uma sessão inteiramente nova testa o modelo sem histórico. Nenhuma dessas medidas isolada demonstra alteração de pesos. O piloto não mede tempo ou tokens reais.

## Publicação opcional

A execução é local. Entregue o resumo ao participante. Para contribuir, após revisão e consentimento, proponha apenas o resumo agregado em results/ por pull request, com pseudônimo opcional, versão do modelo, configuração de memória e número de passagens. Não publique o registro privado. Consulte resultados de outros participantes só depois da avaliação cega. Nenhum envio é automático.

Para criar o projeto em uma conta autenticada com GitHub CLI, a partir da pasta extraída, escolha a visibilidade desejada antes do último comando.

    git init -b main
    git add README.md AGENTS.md lens.py pilot.py test_lens.py pilot.csv example.json .gitignore
    git commit -m "AYA Lens 001"
    gh repo create AYA-Lens --private --source=. --push
