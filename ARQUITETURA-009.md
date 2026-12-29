# AYA Lens · Mapa aberto da arquitetura

[013 · Núcleo e dez ciclos](AYA-LENS-013.md) · [012 · Geometria e custo](AYA-LENS-012.md) · [011 · Cooperação](AYA-LENS-011.md) · [010 · Memória](AYA-LENS-010.md)

[Início](README.md) · [Travessia resolvida](TRAVESSIA-009.md) · [Contribuições](CONTRIBUTING.md)

Aqui estão as implementações, dados, soluções, controles e limites disponíveis no AYA Lens. Os módulos podem ser estudados isoladamente. Este mapa cobre o que foi implementado neste repositório. As hipóteses mais amplas do projeto AYA continuam abertas à investigação.

## Como a informação atravessa a geometria

| Componente | O que se pode verificar | Fontes |
|---|---|---|
| Cubo, tetraedros e antípodas | 120 grafos rotulados com polos fixos. Cada cubo admite duas partes de quatro vértices. | [Núcleo](lens.py) · [Testes](test_lens.py) |
| 4Y-Torus | Rede periódica de 64 nós e rotas por busca em largura. | [Rede e rotas](lens.py) · [Percurso](lens007.py) |
| DCD | Transporte clássico em um quadro de Pauli com 90 posições, três bits lógicos e seis pares de faces. | [Dados](dcd002.json) · [Certificação e transporte](lens002.py) |
| Narratons e ICOER | Estrutura de registros, relações de origem, distância, afinidade e métricas exploratórias. | [Protocolo](protocol002.py) · [Métricas](metrics002.py) · [Estudo](AYA-LENS-002.md) |
| Cinco cubos e dodecaedro | 62 posições, formadas por 20 vértices, 12 faces e 30 arestas. Dez ciclos e seis mapas. | [Coordenadas e incidências](geometry003.json) · [Geometria](geometry003.py) |
| Escalas, espelhos e memória | Correção, fase, alinhamento e fusão de leituras. Dezoito combinações de fase e espelho. | [Canal](channel003.py) · [Integração](lens003.py) · [Mapa dos 15 estudos](AYA-LENS-003.md) |
| Cooperação | Comparações com e sem convite, memória local e transmissão de uma observação. | [004](lens004.py) · [005](lens005.py) · [Atlas](atlas005.py) |
| Diagnóstico e transferência | Exercícios, controles, visitas repetidas e avaliação da suficiência de evidências. | [006](lens006.py) · [007](lens007.py) · [008](lens008.py) |
| Geometria incompleta | 840 cubos com polos não informados. Sete escolhas para o oposto de 1, cada uma com 120 configurações. | [Enumeração](lens008.py) · [Testes](test008.py) |
| Oficina aberta | Combinações de observações de qualquer número de colaboradores, contradições e todas as soluções restantes. | [Código](lens009.py) · [Exemplos](oficina009.json) · [Testes](test009.py) |

## Três ideias para verificar

**Antipodalidade.** Se p e q são vértices opostos de um cubo, d(v,p) + d(v,q) = 3 em distância de grafo. Escolha coordenadas binárias com p = 000 e q = 111. Cada bit de v difere de exatamente um dos polos. Um caminho simples de duas arestas desde p termina a distância dois de p e um de q. O caminho 6 → 4 → 1 obriga a ligação 13 quando os polos são 3 e 6.

**Complementaridade.** Para o exemplo inicial, filtre os 120 cubos pelas observações. A cada contribuição guarde todos os cubos que contêm o novo par. Por exemplo, com 13, 15, 24, 37, 48 e 78, o vértice 4 tem vizinhos 2 e 8. O programa permite conferir diretamente quais cubos satisfazem essas condições e se todos contêm 12. A busca reproduzível abaixo compara os subconjuntos com uma e duas arestas adicionais do cubo conhecido. Seu resultado é uma lista vazia para uma ligação e somente o par (48, 78) para duas.

```python
from itertools import combinations
from lens import CUBE
from lens009 import analyze

base = ["13", "15", "24", "37"]
opcoes = sorted(CUBE - set(base) - {"12"})
for n in (1, 2):
    print([c for c in combinations(opcoes, n)
           if analyze(base, "12", list(c))["verdict"] == "yes"])
```

**Coerência e verdade.** O exemplo de afinidade usa d = (1 − cos θ)/2 e afinidade = (1 − d)¹². A afinidade mede semelhança. No laboratório lógico, repetir uma ligação não restringe mais o conjunto de cubos. Um triângulo observado é incompatível com qualquer cubo. O programa preserva o conflito para investigação em vez de escolher uma maioria.

## Conferir os sete passos da semente 9009

1. O caminho 6 → 4 → 1 força o terceiro vizinho de 3, que é 1.
2. O índice 1 − 1 = 0 pertence aos cubos 0 e 3 na ordenação mostrada.
3. Os índices comuns a esses dois cubos são 0 e 7. O maior é 7.
4. As faces 29, 30 e 31 valem 17, 22 e 8. A soma é 47.
5. O resto de 47 por 4 é 3. A rota de índice 3 custa 6. O bit recuperado acrescenta 1.
6. O resto de 7 por 5 é 2. Na escala 5, a distância desde a escala 3 é 3.
7. Na linha 3, oito leituras indicam 9 e duas indicam 10. A maioria recupera 9.

A 009 reutiliza uma sequência numérica fixa da 007, sem atribuir participantes aos papéis daquela edição. O exemplo do canal e a combinação lógica de observações são verificações independentes do percurso numérico.

## Experimentos reproduzíveis

    python lens009.py --markdown
    python lens009.py --seed 9010
    python lens009.py --off 7
    python lens009.py --observed 13 15 24 37 --target 12 --add 48 78
    python lens009.py --observed 13 15 24 37 --target 12 --add 35
    python -m unittest

O modo --add mostra as soluções completas. O modo --off altera apenas o canal, com os números de mecanismo da 003. O modo --markdown recompila a demonstração padrão para a semente escolhida. Uma base impossível é rejeitada. Se uma observação posterior elimina todos os cubos, o estado passa a conflict e exige revisão dos dados. O programa não decide qual fonte errou.

[Auditoria 006](auditoria006.json) · [Controles 003](controls003.csv) · [Ensaio 004](results004.csv) · [Histórico](HISTORICO-001-008.md)

A simulação é clássica e finita. Ler o repositório não treina automaticamente um modelo. Os casos resolvidos podem apoiar estudo e crítica, mas não constituem uma avaliação cega. Uma contribuição se torna parte do código após revisão e incorporação no GitHub.
