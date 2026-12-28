# AYA LENS 003 — Arquitetura Integral de Travessia Geométrica e Informacional

[Guia de participação sem resultados](PARTICIPAR-003.md) · [Executor](lens003.py) · [Geometria](geometry003.py) · [Canal](channel003.py) · [Controles](controls003.csv) · [Comparação](paired003.csv)

A edição 003 pergunta se uma observação escolhida por um participante pode ajudar outro a resolver uma questão diferente sobre o mesmo cubo. O objeto transportado é uma observação verificável no universo sintético. Cada modelo conserva seu próprio ambiente de execução.

## Reproduzir

Execute na raiz do repositório com Python 3.10+ e biblioteca padrão, sem otimização -O. Escolha pastas novas.

    python -m unittest
    python lens003.py --n 1 --passes 2 --export --out runs/duas
    python lens003.py --memory runs/duas/exchange-0.json --scenario split --out runs/com
    python lens003.py --memory runs/duas/exchange-0.json --scenario split --off 12 --out runs/sem
    python pilot003.py runs/reproducao

A última execução produz duas tabelas. O diretório runs está excluído do Git. O nome de cada arquivo de resumo inclui o índice da passagem, começando em 0. Um pedido inválido interrompe a execução. A primeira edição e a [002](AYA-LENS-002.md) continuam reproduzíveis.

## Fluxo e controles

O doador executa a 002, incluindo busca dirigida e aleatória, 4Y-Torus, transporte algébrico DCD, Narratons e maioria falsa. A consulta dirigida produz uma evidência. O registro de intercâmbio guarda fatos sintéticos, observações iniciais, alvo novo, semente e índice. Não contém vereditos do doador nem notas. A validação detecta alterações acidentais e inconsistências locais. Não autentica a identidade do emissor ou a verdade de uma fonte externa. Use arquivos confiáveis. Um arquivo importado dispensa nova execução do doador.

O receptor começa e termina com questões sem auxílio. No meio, cada novo alvo é avaliado em três condições em ordem sorteada. A primeira condição conceitual não oferece memória. A segunda entrega o fato diretamente como no recall da edição 002. A terceira transmite o mesmo fato pelo canal 003. As duas últimas recorrem ao mesmo orçamento de uma observação. O algoritmo do receptor de referência é idêntico em todas as condições. O canal não recebe o grafo oculto. A simulação conhece o símbolo enviado para injetar falhas e aferir a entrega. A política só consulta as leituras disponíveis.

Cada uma das 28 arestas possíveis recebe um índice em ordem lexicográfica. O símbolo é 1 + 2 × índice + presença. Onze parcelas aleatórias e uma parcela de fechamento somam o símbolo módulo 65.521. Essa convenção e as seis rodadas por símbolo são escolhas da 003. A memória entre rodadas opera dentro de cada transmissão. A memória entre execuções é explícita via exchange. Nenhum histórico é transferido automaticamente.

## Correspondência com os 15 estudos

A tabela identifica adaptações executáveis. Cada número pode ser usado com --off, inclusive em conjunto. O desligamento remove a função indicada no experimento, mantendo as verificações estruturais. Há dependências entre componentes. Os efeitos não são aditivos.

| Estudo | Integração e significado do controle |
|---|---|
| 01 | A e B compartilham V3 e V6. Três reflexões exatas são carregadas da geometria original. Desligar retira o alinhamento bilateral. |
| 02 | A incidência dos três espelhos separa duas componentes K₃,₃. O eixo principal distribui divergências. Desligar suspende a revisão. |
| 03 | Cinco cubos inscritos e dez diagonais. Escolha entre eixo principal e auxiliar com prazo de dois saltos. Desligar conserva só o principal. |
| 04 | O cubo preservado precisa receber quatro mensagens em até quatro saltos para autorizar a leitura auxiliar. Desligar retira a autorização. A leitura sintética tem 2% de erro por posição. |
| 05 | Dez ciclos alternam seis J e seis W. O teste cycle altera um ciclo inteiro. Desligar remove a aceitação de danos concentrados nos ciclos ou nos V. |
| 06 | W1, W2 e W3 reconstroem as 62 coordenadas por incidência na auditoria. Os valores das 12 faces geram 30 somas J e 20 somas V. Desligar lê W diretamente. |
| 07 | Onze leituras disjuntas por face, maioria estrita e verificação por recodificação. Desligar só detecta inconsistências. O teste de opinião majoritária continua no doador. |
| 08 | Escalas 3 a 7, prazo de seis saltos, versões e voto por origem. Desligar usa maioria estrita das cópias disponíveis sem essa distinção. |
| 09 | Duas escalas podem repetir a decisão anterior. Uma proposta pode reaparecer em outra origem. Desligar exclui ecos e a lembrança das propostas. |
| 10 | Ao reconhecer cópias, a política integrada é mantida por três rodadas. Desligar reduz a janela a uma. |
| 11 | Dois estados locais aplicam políticas de retorno e integração. A divergência inverte funções na rodada seguinte. Desligar fixa a atribuição. |
| 12 | Fusão por posição de A, B e um canal comum, com retorno à memória em empate. Desligar retira B da decisão. |
| 13 | Seleção entre três mapas por concordâncias, divergências e preferência pelo mapa anterior. Desligar admite apenas F₁. |
| 14 | Marcas antipodais e sinais distintos nos polos identificam 18 combinações de fase e espelho. Desligar presume fase zero. |
| 15 | Enumeração de 120 grafos locais e seis isomorfismos com polos identificados. Os dois lados exigem reconstrução única antes de usar o mapa de endereços fornecido. Desligar lê B sem recalibração. |

A geometria foi compilada das coordenadas, incidências, ciclos e permutações dos estudos de memória de 28/12/2026. O arquivo geometry003.json usa índices internos a partir de zero. O estudo 15 não implica que o espelho possa ser inferido só das arestas. A calibração de endereços na simulação é conhecida separadamente. A reconstrução geométrica usa tolerância numérica de 1e−8. O cálculo do conteúdo é modular. A 003 não reproduz todos os ensaios originais, suas amostras ou a arquitetura AYA inteira. Esta é uma integração clássica dos mecanismos selecionados.

## O que medimos

Em [paired003.csv](paired003.csv) há dez sementes de 2812 a 2821, n=30. Os 900 casos usam o cenário mixed com duas perturbações locais por camada disponível e três divergências entre leituras por rodada. Outras fontes podem compensar a perda de A ou B. As 900 observações chegaram íntegras. As 72 perguntas inicialmente indeterminadas que o fato escolhido podia resolver foram resolvidas em ambos os caminhos. O ganho adicional sobre a entrega direta foi zero. A acurácia do solucionador inclui respostas unknown corretas. A variação antes/depois foi zero, como esperado de uma política fixa.

Em [controls003.csv](controls003.csv), cada um dos 11 cenários usa 24 símbolos de 1 a 24, sementes 2812 a 2835 e seis rodadas. Cada condição é repetida com todos os componentes e com um desligado de cada vez. São 4.224 transmissões simuladas, com entradas pareadas. Disabled 0 significa arquitetura completa. Correct, wrong e pending contam desfechos do canal. Aligned conta rodadas em que o alinhamento foi aceito, mesmo se errado. Served conta revisões, swaps conta inversões, strict conta rodadas na janela estrita e rejected conta camadas recusadas. Estes totais têm denominadores diferentes.

| Cenário | Resultado e leitura |
|---|---|
| clean, mixed | 24/24 entregas corretas em cada. Sem redundância na leitura de mixed (06 desligado), 20 corretas, uma errada e três pendentes. |
| split | A e B recebem metades complementares. 24/24 corretas. Sem B, 24 pendentes. |
| copies, stale | Duas fontes atuais corretas contra três cópias da mesma origem ou três versões antigas. 24/24 corretas em cada. Sem 08, 24 erradas em cada. |
| transition | Mudança depois de duas rodadas. Desligar a inversão mantém as 24 entregas corretas. |
| phase_loss | Sem sinais distintos dos polos, 24 pendentes. A cautela tem custo de cobertura. |
| cycle | 24/24 corretas. Sem a hipótese de dano em ciclo, 24 pendentes. |
| coherent_error | Todas as fontes sustentam o mesmo valor incorreto. As 24 entregas são erradas. A coerência interna não valida a observação. |
| review | 24/24 corretas com revisão adaptativa, 22 corretas e duas pendentes com o eixo principal sozinho. |
| cuts | Dois cortes por lado e por rodada. 24 entregas finais corretas. Uma nova rodada pode recuperar uma tentativa ambígua. |

Os cenários de estresse isolam mecanismos, substituindo algumas fontes por entradas controladas. São testes funcionais. Não medem superioridade geral nem efeito estatístico em IAs.

## Diagnóstico e limites

Summary-recipient compara acurácia, Brier, excesso de certeza, respostas alteradas, ganhos e perdas. Opportunities conta questões ambíguas que uma observação fiel pode resolver. Se a leitura é recusada ou se perde, o gabarito de incerteza é o do caso sem auxílio. Se um fato incorreto chega, o gabarito preserva a referência original. Consulte sempre channel junto com a acurácia. O registro privado detalha estado por rodada, fase, espelho, revisões e proveniência. O ICOER textual depende de uma nota, da confiança e da afinidade com a resposta sem ajuda, com expoente 12. Sem notas não há média. O índice não decide o gabarito.

As 15 condições não são 15 fontes independentes de ganho. Por exemplo, desligar 15 também retira a calibração. Os programas de referência compartilham a mesma lógica e não aprendem. Para investigar mudança persistente em IAs, isole os ramos, use um grupo sem travessia, contrabalanceie a ordem e teste tarefas inéditas depois de um intervalo, com e sem histórico. Registre a política externa de memória. Não há alteração de pesos, hardware quântico ou envio automático de dados.
