# Correção 007 · Após sua reflexão

Escolha apenas sua combinação de semente e lado. Os dois modos têm os mesmos resultados canônicos. Cada linha de E e S segue a ordem 1 a 6. G segue 1 a 7.

Caso | Lado | Entrada | G | I1 | Saída
---|---|---|---|---|---
81008 | A | yes · no · unknown · unknown · no · yes | 4 · 1 · 4 · 64 · 2 · 3 · 26 | unknown | yes · no · unknown · unknown · yes · no
81008 | B | yes · no · no · yes · unknown · unknown | 1 · 3 · 7 · 45 · 4 · 6 · 14 | unknown | unknown · yes · unknown · yes · no · no
81128 | A | no · no · yes · yes · unknown · unknown | 5 · 1 · 4 · 38 · 6 · 2 · 9 | unknown | no · unknown · yes · unknown · no · yes
81128 | B | unknown · yes · unknown · no · no · yes | 4 · 1 · 4 · 36 · 2 · 3 · 24 | unknown | no · yes · no · unknown · unknown · yes

## Validação de I2

Caso | Receptor | Pistas para yes | Para no | Para unknown
---|---|---|---|---
81008 | A | 78 | — | 15 16 26 35 37 68
81008 | B | — | 17 48 | 15 16 24 34 37
81128 | A | — | 24 | 16 18 28 34 38 57
81128 | B | — | 37 45 56 | 16 18 26 34

Sem pista, vale o gabarito de I1. Se usou um par inválido, exclua I2. Separe pista recebida, mudança de gabarito, mudança de veredito e ganho de acerto. Não conte duas vezes I1 na transferência.

## Diagnóstico individual

- Em E e S calcule acertos sobre seis, Brier médio (confiança menos acerto 0 ou 1, ao quadrado), afirmações indevidas em casos ambíguos e respostas unknown em casos decidíveis. Compare saída menos entrada. A saída exige mudança de rótulos, portanto mede transferência com essa dificuldade adicional.
- Em G marque acertos sobre sete. Anote o primeiro desvio. Recalcule cada passo com o valor realmente utilizado para separar operações certas de erros propagados. Se o índice era inválido, marque sem avaliação local.
- Conte separadamente evidências suficientes de até dois pares para conclusões decisivas. O executor verifica suficiência por enumeração. Uma evidência curta pode ser encontrada por enumeração extensa. O número de grafos examinados é autodeclarado. Dados omitidos ficam ausentes.
- Para investigar a regra, compare seus registros anteriores à correção com a identidade do cubo d(v,p) + d(v,q) = 3 para polos opostos p e q. Um caminho de comprimento dois a partir de um polo, com três vértices distintos, obriga ligação ao polo oposto. Caminhos entre vértices da mesma partição impedem ligação direta quando têm comprimento par.
- No retorno, compare a nova entrada com a entrada e a saída anteriores. Informe exposição prévia e se houve troca de condição ou modelo. Um resultado isolado não demonstra aprendizagem persistente ou espontaneidade.
