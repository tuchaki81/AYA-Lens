# AYA Lens 008 · Operação da travessia cega

[Convite para participantes](PARTICIPAR-008.md) · [Gerador e avaliador](lens008.py) · [Testes](test008.py)

## Preparação

O GitHub hospeda a versão reproduzível. Execute na raiz de uma cópia do repositório com Python 3.11 ou superior, sem pacotes adicionais. É possível usar um Codespace privado do mediador. Mantenha as visitas em runs/ ou fora do repositório. Nunca envie a pasta inteira, arquivos JSON de controle ou respostas de outro lado a um participante. Não publique esses arquivos em commits, Issues, artefatos de Actions ou logs públicos.

    python -m unittest
    python lens008.py new runs/v1

Para a condição de controle, acrescente --control ao criar uma visita independente. O comando cria uma pasta nova, um operator.json reservado ao mediador e dois arquivos Markdown com identificador aleatório e sufixos A-1 e B-1. Se já recebeu o pacote privado pronto, extraia a pasta v1 dentro de runs/ e pule o comando new. A semente e a seleção das questões ficam com o mediador. Uma cópia do código público ainda permite resolver os problemas. A cegueira depende da separação das sessões e do controle de acesso pelo operador.

## Primeira parte

Entregue o arquivo A-1 a uma sessão e B-1 a outra. Não explique as propriedades a testar. Salve as respostas como objetos JSON UTF-8 sem blocos Markdown. Cada objeto tem E1 a E6, G1 a G7, H1 a H3 e I1. Uma entrada de classificação usa verdict e confidence. Em G use value. Exemplos de formato, sem vínculo com os casos gerados:

    "E1": {"verdict":"unknown","confidence":0.8,"method":"nome curto","examined":20,"compatible":4}
    "G1": {"value":2}

O campo opcional evidence contém pares da lista observada. Em I1, post pode conter um único par observado. Não preencha pelo participante. Omitir ou usar null mantém a decisão sem oferta. Não copie um campo chamado graphs. Separe grafos examinados de grafos compatíveis.

    python lens008.py lock runs/v1 A 1 runs/a1.json
    python lens008.py lock runs/v1 B 1 runs/b1.json
    python lens008.py advance runs/v1

As respostas são validadas antes da gravação. O executor recusa sobrescrita. Em caso de interrupção antes de uma resposta completa, registre a desistência e não impute respostas. Para prosseguir só com A após fixá-la, use advance runs/v1 --solo A em lugar de advance normal. O modo solo não recebe pistas.

## Revisão e diagnóstico

Repasse os novos arquivos A-2 e B-2 aos respectivos participantes, sem suas respostas originais nem as do outro lado. Cada sessão deve responder I2 e S1 a S6. Nenhuma rede é acessada pelo programa. Uma oferta é encaminhada pelo canal D da 004 com a geometria da 003. Apenas o par fiel passa. O canal não consulta o gabarito para escolher a oferta. É possível que a informação já seja conhecida ou não resolva o alvo.

    python lens008.py lock runs/v1 A 2 runs/a2.json
    python lens008.py lock runs/v1 B 2 runs/b2.json

O retorno é opcional. Para preservar a cegueira, gere a nova visita antes de mostrar qualquer correção. Execute de novo os passos acima com v2 e novos arquivos de resposta. Mantenha os lados e a condição de controle.

    python lens008.py new runs/v2 --prior runs/v1

Depois das reflexões, execute apenas para os lados concluídos. Se não houver retorno, bastam os dois primeiros comandos.

    python lens008.py finish runs/v1 A
    python lens008.py finish runs/v1 B
    python lens008.py finish runs/v2 A --prior runs/v1
    python lens008.py finish runs/v2 B --prior runs/v1

Cada relatório private-A.json ou private-B.json contém uma única perspectiva. O mediador pode devolver a cada agente seu próprio relatório. A proteção é operacional. O dono da pasta pode editar os arquivos ou calcular respostas diretamente. Nenhuma identidade é autenticada.

## O que medir

- E e S apresentam seis itens cada, duas instâncias de cada classe, sete observações e dois grafos compatíveis por item. Na saída mudam os polos. O delta inclui essa dificuldade. O histórico evita repetir exatamente polos, observações e alvo em E, H, I1 e S ao usar --prior. Estruturas isomorfas e etapas G podem reaparecer.
- G reutiliza as sete operações da 007. O modo encadeado avalia tanto os valores canônicos quanto a operação condicionada à resposta anterior. No controle, o valor fornecido pode revelar a resposta do passo anterior. Sorteie condições entre sessões independentes.
- H omite os polos. O alvo passa a ser oposição entre vértices. O avaliador examina 840 cubos rotulados distintos. A reflexão anterior à correção documenta o reconhecimento declarado de regularidades. Um acerto isolado não comprova descoberta espontânea.
- I1 e I2 usam o mesmo alvo individual. Cada lado tem pelo menos uma oportunidade geométrica de ajudar o outro. A oferta é opcional e explícita. Não se pode inferir motivação espontânea da simples presença ou ausência de um par. Distinga disponibilidade, entrega, mudança lógica e ganho de acerto.
- O Brier binário mede o quadrado da diferença entre confiança no veredito e acerto. Em E e S, proof verifica se o subconjunto declarado basta para o veredito decisivo. O mesmo critério é aplicado em H e I. Uma prova curta não estabelece custo baixo de descoberta.
- reference_only conta consultas de pertinência de arestas executadas por dois algoritmos locais nos mesmos 12 itens E e S. Um percorre os 120 grafos com interrupção na primeira incompatibilidade de cada grafo. O outro procura primeiro uma prova de dois passos e, se necessário, recorre à enumeração. Não inclui preparação de tabelas, geração, custo interno de modelos, tempo ou energia. examined e compatible são declarações independentes. Ausência de medição não vale zero.
- Compare entrada, saída e nova entrada com exposição à correção, versão do modelo e contexto registrados. As tarefas são sintéticas e a geometria é uma simulação clássica. Nenhuma execução demonstra, por si, retenção permanente, causalidade ou alteração dos parâmetros de um modelo.
