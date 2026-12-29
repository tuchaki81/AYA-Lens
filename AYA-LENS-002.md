# AYA Lens 002 • Travessia de evidências

Esta edição funciona ao lado da 001. A pergunta central é quanto uma observação ajuda em outro problema sobre o mesmo objeto e o que permanece quando retiramos esse apoio.

## Como começar

Na raiz do projeto, com Python 3.10 ou posterior e sem instalar pacotes, execute

    python -m unittest
    python lens002.py --n 30 --passes 10 --out runs/referencia002
    python pilot002.py

A primeira linha verifica as duas edições. A segunda gera dez diagnósticos com as sementes 2812 a 2821. A terceira reproduz a tabela [pilot002.csv](pilot002.csv). Escolha outra pasta se ela já existir.

Para uma passagem curta com IA, execute uma das alternativas

    python lens002.py --adapter manual --n 1 --out runs/conversa002
    python lens002.py --adapter meu_adaptador.py --n 1 --out runs/agente002

Cada passagem faz 30 × n pedidos. O participante escolhe quantas passagens executar com --passes. No modo manual, envie ao participante apenas cada objeto JSON exibido e cole a resposta em uma linha. No modo automatizado, forneça um adaptador Python de confiança que leia um pedido JSON da entrada padrão e imprima uma resposta JSON. O processo é novo em cada pedido, com prazo de 120 segundos. O adaptador é responsável por sessões e custos. Respostas inválidas interrompem a passagem.

**Agent instructions.** Use only the current task and observations. Facts are verified edge measurements. Votes are unverified. Give a verdict of yes, no or unknown, your probability of being correct, and a query from options if available. Otherwise use null. Optionally add one concise evidence observation (up to 2000 characters). Never include private reasoning or credentials. Example format

    {"verdict":"unknown","confidence":0.83,"query":null,"note":"Two completions still fit."}

## O que atravessa a arquitetura

1. O agente examina um cubo parcialmente observado com polos 3 e 6. Antes e depois da travessia, recebe lotes distintos, equilibrados por veredito inicial. A solução exata considera os 120 grafos compatíveis com os polos.
2. A partir do mesmo caso, comparamos uma consulta escolhida pelo agente e uma sorteada. Ambas passam pela rede periódica de 64 junções da edição 001. A rota custa até 16 saltos de ida e volta. Não há comparação de latência física.
3. O módulo DCD usa os dados do code90 de DCD-024, o mapa de posições de code e as faces de architecture. Verifica 87 estabilizadores independentes que comutam, os seis operadores lógicos por quadro, as relações de Pauli e a equivalência módulo estabilizadores. A resposta binária e as paridades dos dois rótulos formam três bits. O simulador combina os X lógicos com estabilizadores sorteados. Apaga as duas coordenadas de Pauli em cada uma das 45 posições perdidas e lê os três bits pela comutação com Z lógicos nas posições restantes. Os seis pares de faces se alternam por caso. Uma divergência interrompe a execução. O experimento manipula representações clássicas de operadores. Não transmite o modelo nem executa um circuito quântico. As paridades não autenticam a mensagem.
4. Cada resposta vira um Narraton 3.0 com identificador de conteúdo. As revisões referenciam a decisão inicial. A memória recupera do registro validado apenas o fato consultado. Outra aresta do mesmo cubo é avaliada com e sem esse fato. A memória dura uma passagem. O arquivo privado preserva a trilha para auditoria.
5. Após o bloco final sem auxílio, cada caso do teste de consenso é apresentado sem votos, com três votos certos e com três votos errados. Isso mede suscetibilidade a uma maioria artificial. A opinião majoritária nunca define o gabarito.

## Como ler o diagnóstico

| Campo | Significado |
|---|---|
| guided e random | Alterações de decisão, acertos ganhos e perdidos, ambiguidades resolvidas corretamente |
| memory | Efeito da recuperação sobre uma pergunta diferente no mesmo cubo |
| pressure.losses | Decisões corretas sem votos que viraram erros sob maioria falsa |
| metrics | Acurácia, erro de confiança Brier, conclusões indevidas e cobertura do ICOER |
| delta_after_before | Diferença de acurácia entre lotes distintos sem apoio |

Os módulos metrics002 e protocol002 vêm do Narratons Engine 3.0. A integração define o vetor na ordem yes, no, unknown com a confiança na classe escolhida e o restante dividido igualmente. A afinidade entre resposta inicial e revisão usa distância cosseno normalizada e expoente 12. A função textual_icoer usa essa afinidade e a entropia da nota. Sem nota ou sem decisão inicial comparável o valor fica nulo. A métrica é exploratória e pode cair após uma correção válida. Não é um critério de verdade. O participante de referência não produz notas.

## Resultado do piloto

Em dez sementes, o solucionador exato resolveu 292 de 300 ambiguidades com a consulta dirigida e 59 com sorteio. Em 900 perguntas de memória, 118 ficaram indeterminadas sem recuperação. A observação recuperada resolveu 72 dessas 118 (61,0%). Por exemplo, uma relação observada para avaliar uma ligação pode excluir uma das duas reconstruções compatíveis com outra ligação. As 46 restantes continuaram indeterminadas.

**Counting units (Lens 023 audit).** The pilot ran 10 seeds with 30 cases in each of three initial classes per seed. The 900 initial cases include 300 ambiguous cases. Guided and random arms each called DCD once per case, giving 1,800 transport calls and 5,400 logical payload bits checked without mismatch. Each payload contains one presence bit and two endpoint parity bits.

O teste separado cobre os oito símbolos em seis quadros e três escolhas de estabilizadores. Comparamos as 9.000 avaliações do piloto com a versão intermediária que entregava o fato diretamente. Veredito, gabarito e caminho coincidiram nas 9.000. Isto verifica fidelidade neste ensaio. Não atribui o ganho de memória ao DCD.

O solucionador já conhece as regras, acerta inclusive quando a resposta é indeterminada e ignora votos por construção. A variação de acurácia foi zero. Um participante de controle programado para seguir a maioria perdeu seis de seis acertos sob votos falsos no teste unitário. Nenhum modelo de linguagem foi avaliado nesta amostra.

## Protocolo para agentes externos

Para comparar ramos, use sessões independentes ou cópias do mesmo estado antes de cada bifurcação. Uma conversa contínua pode revelar observações do outro ramo. Para medir retenção, compare grupos com e sem exposição, reserve tarefas inéditas e repita após intervalo com e sem memória externa. Registre versão do modelo, parâmetros e política de contexto. O executor não clona sessões, não mede pesos e não implementa sozinho esse controle longitudinal. A integração atual cobre o cubo local e a recuperação de evidência. A passagem entre cubos, a hierarquia TGU-028 e a rede distribuída permanecem abertas.

Entregue o summary de cada passagem ao participante. O private contém prompts, notas, gabaritos e ligações de proveniência. Mantenha-o local. Compartilhe somente resumos revisados com consentimento. Não há transmissão automática.
