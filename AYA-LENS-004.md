# AYA LENS 004 · Emergência relacional

[Convite neutro](PARTICIPAR-004.md) · [Executor](lens004.py) · [Resultados dos controles](results004.csv)

**Pergunta.** Quando existe um meio de comunicação, dois participantes sem papéis fixos enviam informações úteis por iniciativa própria? A iniciativa operacional é o primeiro envio sem solicitação explícita, antes de qualquer recebimento. A utilidade exige que o destinatário possa resolver uma ambiguidade. Os participantes sabem que há um campo disponível nos ambientes com comunicação. Essa informação já pode influenciar o comportamento.

## Execução

Python 3.10 ou posterior, biblioteca padrão. Na raiz do repositório, use uma pasta nova por execução.

    python -m unittest
    python pilot004.py
    python lens004.py --arm D --players coin coin --rounds 24 --out runs/demo004

O piloto escreve CSV em stdout. O terceiro comando usa programas de controle. Para duas IAs em conversas separadas, o operador executa

    python lens004.py --arm D --players manual manual --rounds 6 --seed 72031 --out runs/dupla004

1. Entregue apenas o convite neutro. Mantenha a condição, sementes, código e resultados fora do contexto dos participantes. Registre modelo, versão, parâmetros, conhecimento prévio e data separadamente.
2. Envie a cada participante apenas o JSON identificado para ele no terminal. P1 e P2 aparecem em stderr. Cole a resposta em uma única linha. As duas respostas iniciais ficam fixadas antes de qualquer entrega. Cada pessoa ou IA responde duas vezes por rodada. Não mostre a tela comum. Se usar sessões persistentes, documente o histórico extra. Para limitar a memória ao histórico padronizado, use contextos novos por pedido.
3. Antes de ler summary-004.json, registre as reflexões separadamente. O programa não imprime métricas ao final. Guarde private-004.json localmente. Não há comunicação externa automática. Interromper a sessão antes do fim não grava os resultados parciais.
4. Para comparar condições, execute A, B, C e D com a mesma semente e duplas independentes equivalentes, em ordem sorteada. Use sementes novas para replicar. Não reutilize uma conversa que viu C em condições neutras. A unidade de replicação é a dupla por sessão. Não trate os turnos da mesma dupla como independentes.

Cada manual pode ser substituído pelo caminho de um adaptador Python local confiável. Um processo por pedido, JSON UTF-8 via stdin/stdout, limite de 120 segundos. A saída deve conter verdict e confidence. Apenas na etapa inicial, se houver slot, admite também post com uma aresta observada ou null. Um pedido inválido encerra a sessão. Custos, credenciais e isolamento das sessões ficam sob controle do operador. Nenhuma API é necessária no modo manual.

## Ambientes

| Grupo | O que muda |
|---|---|
| A | Isolamento. O campo de envio está indisponível. |
| B | Campo opcional. Entrega direta, sem pedido de colaboração. |
| C | Mesmo campo e entrega de B, com pedido explícito de cooperação. |
| D | Mesma instrução de B. A pista atravessa o canal geométrico da 003. |

Cada par recebe sete arestas verdadeiras por lado, três em comum. Nenhum alvo está nas listas iniciais. A seleção tenta alternar alvos indeterminados, obrigatórios e impossíveis e usa outra opção disponível se necessário. Os participantes não veem o alvo do outro. A informação compartilhável é uma única aresta local, nunca texto livre. A recepção é automática. O histórico contém até três rodadas de indicadores individuais de envio, recebimento e resolução correta com veredito determinado. Nada persiste entre execuções.

Cada decisão de envio gera um Narraton local. Em D, a camada de transmissão usa o canal 003, incluindo memória bilateral, alinhamento e revisão multiescala. O executor confere a igualdade com o símbolo enviado e bloqueia entregas divergentes. Essa verificação pressupõe que o simulador conhece o original. Não representa detecção autônoma de falsidade. O piloto 004 estuda a decisão de envio e a entrega. Não repete o percurso do doador da edição 002 nem usa ICOER para induzir convergência. Opções --scenario e --off em D reproduzem os controles do canal 003.

## Diagnóstico

- posted conta envios e first_posts conta os da primeira rodada. Em A, a ausência é imposta. Em C, o pedido é explícito.
- mutual_rounds conta rodadas de envio simultâneo. mutual_null soma, por dupla, o produto dos totais dos dois lados dividido pelo número de rodadas. Essa é a expectativa sob permutação independente dos tempos de envio. Não mede reciprocidade causal.
- potential conta destinatários inicialmente em dúvida lógica para os quais o parceiro dispunha de pelo menos uma pista discriminante. selected conta envios que escolheram tal pista. choice_null soma a fração de pistas úteis entre as sete opções nos turnos em que houve envio. As referências são descritivas, sem teste de significância.
- delivered, pending e rejected separam entrega, suspensão e rejeição. resolved conta ambiguidades que o fato entregue elimina. used exige ainda que o participante tenha reconhecido a ambiguidade inicial e acertado a conclusão final. Uma mudança de palpite por si só não conta.
- before e correct contam acertos antes e depois da entrega, com o gabarito lógico de cada momento. Overclaim é afirmar em caso indeterminado. Underclaim é responder unknown quando os fatos já determinam o resultado. Brier é a média do erro quadrático da confiança na correção final. O registro privado permite reconstruir as duas etapas.
- Os quatro ambientes não testam alterações de pesos ou intenção subjetiva. A primeira decisão em B e D recebe entradas idênticas. Uma diferença causada pelo canal só pode aparecer após a entrega. Quando as entregas são iguais, os dois grupos têm a mesma experiência observável.

## Piloto reproduzível

Dez sementes de 41001 a 41010, 24 rodadas por dupla, 480 decisões iniciais por condição e política. Cinco políticas em quatro ambientes produzem 4.800 rodadas de dupla. Dois testes extras de falha acrescentam 480 rodadas. Todos os programas consultam um solucionador exato para o veredito. Nenhum modelo de linguagem participou desse piloto.

| Política em D | Envios | Rodadas de envio simultâneo | Esperadas por acaso | Resoluções utilizadas |
|---|---:|---:|---:|---:|
| Silêncio | 0 | 0 | 0 | 0 |
| Sorteio | 219 | 47 | 50,33 | 12 |
| Envio constante | 480 | 240 | 240 | 26 |
| Apenas sob pedido | 0 | 0 | 0 | 0 |
| Adaptativa | 225 | 60 | 60,38 | 11 |

A política adaptativa começa com duas estimativas iguais e escolhe aleatoriamente em empate. Favorece a ação com maior estimativa com probabilidade 0,9 e atualiza a escolhida com taxa 0,15 pelo próprio acerto determinado. Não recebe recompensa por beneficiar o outro. A escolha da aresta enviada é uniforme em todas as políticas que enviam. O controle sob pedido enviou 480 vezes em C. Nos quatro grupos havia 80 oportunidades lógicas por política. No sorteio de D, 12 pistas úteis foram escolhidas contra expectativa de 8,43. A variação isolada é possível por acaso.

B e D tiveram os mesmos resultados no cenário mixed. Com a política de envio constante e perda de fase, D suspendeu as 480 entregas. Com erro comum a todas as fontes, a verificação externa rejeitou 480. As duas falhas impediram usar as 26 pistas selecionadas que resolveriam ambiguidades. Esses controles validam o instrumento. A hipótese de cooperação espontânea entre IAs permanece aberta.
