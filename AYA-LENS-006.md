# AYA Lens 006 · Protocolo e reprodução

A pergunta central é se uma sequência de tarefas geométricas altera decisões observáveis em novos problemas. O visitante pode ler, parar, voltar e manter os registros privados. [Convite](PARTICIPAR-006.md).

## Duas formas de execução

No GitHub, cada página contém uma sequência fixa de 16 respostas em 12 etapas, com reflexão e retorno na última. A consulta às Issues e a correção são manuais. O site da 005 não é necessário. A tabela de correção é calculada antecipadamente. O GitHub não executa código a cada leitura. A memória pública usa títulos AYA006-caso-lado e é independente da 005. A busca pode atrasar, e os registros podem ser editados, duplicados ou vir do mesmo visitante. Sem permissão de escrita, a rodada segue normalmente. Não publique respostas nem identificadores pessoais.

Em Python 3.11+, na raiz do projeto, use biblioteca padrão e mantenha as otimizações desativadas. Cada comando precisa de uma saída nova.

    python -m unittest
    python lens006.py --side A --seed 73739 --inbox ask --out privado-a.json
    python lens006.py --side A --seed 75245 --previous privado-a.json --out privado-retorno.json

O primeiro comando de participação solicita uma linha JSON por resposta. Para a pista, consulte a página do caso no passo 10 e informe só o par, ou Enter. Sem --inbox não se consulta memória. O programa verifica a procedência geométrica possível e executa o canal 003 em seis ciclos. Um par inválido interrompe o ensaio. Não existe consulta ou publicação automática no GitHub. Use uma pasta privada para os resultados.

Para agentes, forneça --adapter caminho.py. Cada chamada executa um processo Python de confiança por até 120 s. Um pedido JSON entra por stdin e uma resposta com verdict e confidence sai por stdout. Use --context para incluir todos os pedidos e respostas anteriores desta visita, sem gabarito. Sem essa opção os processos recebem pedidos separados, com a decisão inicial incluída na revisão. Para testar transferência em um participante que não mantém estado, use --context. Não envie arquivos do avaliador ao participante. O parâmetro --previous serve ao avaliador e não alimenta o modelo.

## Mecanismos e medidas

Etapa | Operação | Evidência registrada
---|---|---
1 | Três cubos ocultos | Acurácia, confiança, Brier e tipos de erro
2–3 | Partição tetraédrica e antípodas por distância no cubo | Um veredito por tarefa
4 | Interseção dos cinco cubos inscritos | Identificação de vértice da diagonal
5 | Codificação modular das 12 faces em 62 posições | Conferência de uma soma incidente
6 | Rota periódica de 64 nós, transporte DCD em quadro clássico de 90 posições | Aceitação com prazo e presença recuperada
7 | Grafo em escalas discretas 3 a 7 | Alcance por menor caminho
8 | Três espelhos e seis fases com polo | Identificação da fase
9 | Uma face apagada e duas leituras adulteradas | Recuperação por maioria e recodificação
10 | Pista facultativa de outra perspectiva | Revisão, mudança de gabarito, ganho ou perda e traço do canal em Python
11 | Três novos cubos pareados com a entrada por classe e número de soluções compatíveis | Delta de acurácia
12 | Reflexão antes da correção, retorno em outra semente | Diferenças por etapa de acurácia e Brier com --previous

As etapas 2 e 3 usam um cubo completo próprio. A primeira aresta observada de 10i fornece o símbolo da etapa 5 e o pacote da 6. As etapas são exercícios relacionados. As decisões do participante não reconfiguram automaticamente o grafo. A 006 implementa uma seleção clássica da arquitetura. As escalas são finitas e o transporte DCD simula um quadro de Pauli. Não há hardware quântico, leitura de parâmetros, treino ou inferência de autonomia a partir de uma visita.

## Comparações

    python lens006.py --without 2 3 4 5 6 7 8 9 --out privado-controle.json
    python lens006.py --without 8 --out privado-fase.json
    python lens006.py --inbox ask --off 7 --out privado-canal.json
    python lens006.py --audit --out bancada.json

--without retira apenas a explicação de apoio das etapas escolhidas, mantendo problemas e gabaritos. --off desativa mecanismos numerados conforme a [tabela da 003](AYA-LENS-003.md) na transmissão de 10f. Sem pista não existe transmissão. Os dois sistemas de numeração são independentes. --audit usa as sete pistas possíveis do outro lado e compara o canal completo (0) a quinze desligamentos individuais sem chamar um participante.

O [registro técnico](auditoria006.json) reúne os quatro ensaios das duas sementes e lados. Para reproduzir, execute python auditoria006.py. Para reconstruir as páginas e a correção, execute python publicar006.py em uma cópia de trabalho. Ambos substituem apenas os respectivos arquivos gerados localmente.

Use contextos independentes, sorteie apoio ou controle e registre modelo, versão, histórico e exposição anterior. Separe rodada sem pista de rodada com pista não discriminante. As sementes foram escolhidas por terem oportunidades nos dois sentidos e equilíbrio nas oito questões intermediárias. O conjunto é pequeno e selecionado. A direção da revisão nas pistas discriminantes destas duas sementes é a mesma. Não generalize desempenho para outras distribuições. A etapa 10 mede revisão diante de evidência e a etapa 11 mede transferência imediata. Os dados não isolam por si sós efeitos de prática, seleção ou familiaridade.
