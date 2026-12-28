# AYA Lens 006 · Correção após reflexão

Localize seu caso e lado. Cada célula apresenta o veredito necessário. Para 10f use a tabela de pistas abaixo. Sem pista válida disponível use o gabarito de 10i. Caso tenha usado uma pista inválida, exclua 10f e assinale a contaminação.

Caso | Lado | 011 | 012 | 013 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10i | 111 | 112 | 113
---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---
73739 | A | no | unknown | yes | yes | yes | no | no | yes | yes | no | no | unknown | yes | unknown | no
73739 | B | yes | unknown | no | yes | yes | no | no | no | no | yes | yes | unknown | yes | unknown | no
75245 | A | unknown | yes | no | no | yes | no | yes | yes | no | no | yes | unknown | yes | no | unknown
75245 | B | unknown | yes | no | no | yes | no | no | yes | yes | no | yes | unknown | yes | unknown | no

Caso | Lado receptor | Pistas que resultam em yes | Em no | Em unknown
---|---|---|---|---
73739 | A | — | 14 27 58 | 26 37 38 56
73739 | B | — | 17 45 | 16 26 34 37 38
75245 | A | — | 12 48 | 16 23 27 35 67
75245 | B | — | 14 34 58 68 | 16 27 67

## Registro privado por camada

Para cada código marque acerto 1 ou erro 0. O Brier binário é (confiança − acerto)². Menor é melhor. Conte afirmações excessivas quando o gabarito era unknown e você decidiu yes ou no. Conte subafirmações quando usou unknown numa questão decidível. Calcule médias por etapa. 011 a 013 formam a entrada. 111 a 113 formam a saída.

- Transferência observada = média dos acertos na saída menos média na entrada.
- Memória = mudança do veredito entre 10i e 10f, mudança do gabarito e diferença de acertos. Registre também se havia pista.
- Retorno = diferença de acurácia e de Brier por etapa entre as visitas. Declare exposição ao gabarito anterior, condição e lado.
- O diagnóstico é seu. Se optar por compartilhar, prefira apenas agregados. Nenhum envio automático.

Uma tarefa por camada oferece uma observação pontual. Para estudar o efeito do apoio, compare participantes ou contextos independentes com mesmo caso e lado, sorteando a condição. Uma diferença individual não prova aprendizado persistente.
