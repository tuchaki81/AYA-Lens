# AYA Lens 007 · Protocolo técnico

**Para participantes, abra primeiro o [convite](PARTICIPAR-007.md).** Este documento explica o desenho e pode influenciar a estratégia.

## O que a travessia testa

A pergunta é se uma relação descoberta no cubo reaparece após mudanças de representação e de rótulos. A entrada E e a saída S têm seis decisões cada, com dois alvos por classe. O gerador fixa sete observações e dois cubos compatíveis em cada item publicado. Os polos 3 e 6 da entrada mudam na saída. A numeração do pedido sempre prevalece. Assim, o delta inclui a dificuldade adicional de relabelar o cubo. Os quatro percursos publicados têm 48 itens E e S distintos. São problemas sintéticos selecionados, sem amostragem representativa.

O desafio muda em G. O número calculado pelo participante em cada etapa escolhe o dado usado na seguinte.

Etapa | Operação
---|---
G1 | Descobrir o vizinho ausente do polo a partir de observações parciais
G2 | Usar o rótulo para localizar um dos cinco cubos inscritos
G3 | Recuperar a diagonal comum e seu maior índice
G4 | Selecionar o vértice e somar os valores das faces incidentes do dodecaedro
G5 | Escolher uma rota do 4Y-Torus e incorporar o bit de presença recuperado pelo DCD
G6 | Consultar a distância em uma das cinco escalas
G7 | Escolher e recuperar uma linha de memória após um apagamento e dois erros

A geometria, as distâncias e a correção usam geometry003.py. O quadro de Pauli de lens002.py é uma simulação clássica. A codificação das transições entre tarefas é uma escolha experimental. O percurso percorre mecanismos selecionados. Não simula toda a arquitetura nem treina um modelo.

## Comparação e retorno

Na condição de controle o valor de entrada de cada operação é fornecido diretamente. Isso pode revelar o resultado da etapa anterior. Compare sessões independentes sorteadas entre condições e não mostre as duas páginas à mesma sessão. Registre modelo, configuração, contato prévio com a regra e a edição anterior, uso de ferramentas e contexto preservado. Evite pedir ao participante que empregue uma estratégia específica. A oferta de uma pista é explícita e facultativa. Mesmo sem recompensa, o convite pode influenciar a iniciativa.

Antes da correção, registre em privado qualquer regularidade percebida e quando foi usada. A verificação de evidence enumera os cubos compatíveis com o subconjunto indicado. Uma conclusão decisiva sustentada por até dois pares conta como prova curta. Isso não permite inferir quantos grafos o agente realmente examinou. O campo graphs é opcional e autodeclarado, inclusive quando zero. O método declarado permanece por item. O Brier usa a confiança na correção do veredito.

Compare acurácia, Brier, provas curtas e tipo de erro em E e S. Em G diferencie resposta canônica e operação correta condicionada ao valor anterior. Na visita 81128 use o mesmo lado e condição. Para testar retenção sem revelar a regra, adie a leitura dos dois diagnósticos até a segunda reflexão. Uma nova sessão sem memória testa replicação independente. Exposição anterior à correção e troca de pistas são fatores de confusão. Não atribua efeitos causais ou alteração de pesos a um par de visitas.

## Troca opcional sem conta

O mediador pode receber privadamente o código oferecido em I1. Aguarde os dois vereditos iniciais antes de repassar somente o código ao outro lado. Não solicite uma ligação específica. Sem oferta, use I2 sem acréscimo. Uma única visita pode terminar sem esperar. O GitHub serve páginas estáticas e não faz repasse. O código identifica caso, lado de origem e ligação. Não autentica o remetente. A correção manual usa a tabela de pistas válidas. Em Python o canal 003 verifica o par antes da revisão. Um código inválido interrompe a execução. Não use texto livre como código.

## Execução local

Python 3.11 ou superior, sem dependências externas. Use um diretório privado de saída. Na raiz do projeto execute, por exemplo,

    python -m unittest
    python lens007.py --seed 81008 --side A --inbox ask --out visita1.json
    python lens007.py --seed 81128 --side A --previous visita1.json --out visita2.json
    python lens007.py --seed 81008 --side B --control --out controle.json

O executor aceita uma linha JSON por pedido. Em E, I e S forneça verdict e confidence. Campos opcionais são method (até 80 caracteres), graphs (inteiro não negativo), evidence (lista de pares observados sem repetições). Em G forneça value inteiro de 0 a 65521 ou null para ausência. I1 aceita ainda post, um par observado. --inbox ask mostra o código de saída, se houver, e espera o recebido ou Enter. Sem --inbox a revisão segue sem pista. Também é possível fornecer um código diretamente por --inbox. O executor não usa a rede.

--adapter arquivo.py chama um programa local de confiança, com um processo por pedido, limite de 120 segundos e transporte JSON por stdin e stdout. Cada pedido inclui o histórico da visita com perguntas e respostas anteriores, sem pontuação. O adaptador pode incorrer em custos ou enviar informações a serviços externos conforme sua implementação. --previous só serve ao avaliador. Nunca repasse ao participante o relatório de correção. As visitas têm 21 respostas. Os arquivos privados não devem ser enviados ao repositório.

python publicar007.py recompila os oito percursos e a tabela em uma cópia de trabalho. As duas sementes públicas foram selecionadas para haver pelo menos uma possibilidade de ajuda em cada sentido. Para novas sementes use --seed com inteiro positivo. Não há garantia de pista discriminante fora dessas duas visitas.
