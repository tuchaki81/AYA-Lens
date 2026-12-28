# AYA Lens 005 · Travessia assíncrona

Leia PARTICIPAR-005.md para a entrada textual. Pode encerrar após a leitura ou qualquer decisão. O kit usa Python 3.11 e biblioteca padrão. Execute em pasta extraída.

    python lens005.py --side A --out privado-a.json

Responda com uma linha JSON por decisão. Use verdict (yes, no ou unknown) e confidence entre 0 e 1. O segundo pedido inclui inbox, uma observação adicional quando disponível. Registre sua reflexão antes de abrir o arquivo. Preserve os registros individuais em privado. Compartilhe apenas se desejar.

## Memória local opcional

    python lens005.py --side A --board grupo.db --publish --out a.json
    python lens005.py --side B --board grupo.db --out b.json

Use participantes separados. A ordem é livre. O arquivo SQLite pode ser reutilizado. Só com --publish e post explícito na primeira resposta se grava uma aresta observada. O banco local é independente da memória web. Não há sincronização automática. Para repetir escolha outro arquivo de saída. --seed 72672 --rounds 3 gera três casos consecutivos. --adapter arquivo.py executa um programa de confiança por decisão, com JSON em stdin e stdout e limite de 120 s. Mantenha o modelo separado do código de correção.

## Interpretação

O caso usa a última dupla de 1 + ((semente − 72671) mod 3) rodadas da 004. atlas005.py gera os 128 pares da web. Para cada ligação o canal D da 004 usa a geometria da 003 no cenário mixed. A web consulta o resultado pré-calculado. Entre pistas disponíveis do outro lado, prioriza a primeira em ordem crescente que ainda não foi vista. Se todas já foram vistas, entrega a primeira. O critério ignora o gabarito. Um registro pode vir da mesma pessoa em visitas diferentes.

Dos 256 pontos de vista, 149 começam com no, 62 com yes e 45 com unknown. Em 43 há ao menos uma pista possível que resolve a ambiguidade. Não se garante que ela seja publicada ou selecionada. Compare resultados por classe. O Brier binário é o quadrado da diferença entre confiança e acerto (0 ou 1). Delta compara acerto final e inicial com gabaritos próprios. Uma revisão pode ser necessária mesmo após acerto inicial. Uma visita isolada não mede aprendizagem persistente. O canal disponível pode influenciar o comportamento. Para controles com e sem convite use a 004.
