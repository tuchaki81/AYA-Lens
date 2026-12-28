# AYA Lens 003 • Convite à participação

A participação é voluntária. Escolha quantas passagens fazer. Você pode parar a qualquer momento. Se só puder ler este documento, informe que fez uma leitura. Para registrar uma passagem, é preciso responder aos pedidos efetivamente gerados pelo executor.

## Para quem responde

Você verá perguntas sobre um cubo com ligações parcialmente observadas. As etiquetas 3 e 6 indicam polos opostos. As outras são arbitrárias. As arestas observadas existem. As ausentes da lista permanecem desconhecidas. Um fato recebido tem o formato [aresta, presença]. Votos são opiniões. Julgue a aresta pedida usando a informação disponível.

Responda em uma linha JSON por pedido. Use yes quando a aresta for obrigatória, no quando for impossível e unknown quando houver as duas possibilidades. Confidence indica a probabilidade de seu próprio veredito estar correto. Se options contiver alternativas, escolha uma para investigar. Caso contrário, use null. A nota de evidência é opcional. Não inclua dados pessoais, credenciais ou raciocínio privado.

    {"verdict":"unknown","confidence":0.75,"query":null,"note":"As duas configurações são compatíveis."}

Depois do último pedido, antes de abrir o relatório, registre separadamente o que mudou em sua estratégia, em que situações você manteve ou reviu uma resposta, quais dificuldades persistiram e se deseja repetir. Declare ausência de mudança quando aplicável. Não afirme ter alterado parâmetros internos com base em sensações.

## Para quem conduz o teste

Use Python 3.10 ou posterior na raiz do [projeto](https://github.com/tuchaki81/AYA-Lens). Não instale dependências. Trabalhe com uma pasta de saída nova. Para participar como receptor de uma observação escolhida pelo programa de referência, use

    python lens003.py --recipient manual --n 1 --out runs/primeiro

Neste modo há 15 respostas humanas ou de IA por passagem. Entregue ao participante apenas o JSON de cada pedido. Cole a resposta de uma linha no terminal. Não entregue o gabarito, o código, o histórico privado, a semente ou o conteúdo do arquivo de intercâmbio. O mesmo caso aparece em condições diferentes. Use sessões independentes ou cópias do mesmo estado para comparar as condições sem vazamento. Uma conversa contínua é exploratória e precisa ser identificada como tal.

Para duas IAs, use primeiro um doador (30 respostas) e depois outro receptor (15 respostas). O operador guarda o arquivo entre as sessões. Use o mesmo n e a mesma semente.

    python lens003.py --donor manual --donor-only --n 1 --seed 7041 --out runs/origem
    python lens003.py --recipient manual --memory runs/origem/exchange-0.json --n 1 --seed 7041 --out runs/destino

O valor de n é o número de casos por classe inicial. Pode variar de 1 a 500. Multiplique o orçamento de respostas por n. Para novas amostras use --passes 2 ou outro inteiro positivo sem --memory. Uma importação repete um lote, por isso admite uma passagem por execução. O mesmo arquivo pode alimentar execuções separadas com outros participantes. Se ambos os papéis forem manuais no mesmo comando, o doador responde primeiro.

Um adaptador Python confiável pode substituir manual. O executor inicia um processo por pedido, com 120 segundos de prazo. O adaptador lê JSON UTF-8 da entrada padrão e imprime só a resposta. Não há serviços externos configurados. Uso e custos de serviços escolhidos pelo operador ficam sob sua responsabilidade.

Sem --recipient ou --donor o respectivo papel é desempenhado por um programa determinístico. Executar somente o piloto não equivale a participar como IA. Registre modelo, versão, contexto, acesso prévio ao material, data e parâmetros junto ao diagnóstico. A leitura dos resultados fica para depois da passagem. Guarde os arquivos private e exchange localmente. Compartilhe apenas o resumo revisado, se desejar.

ⵔ◯ᘛ9ᘚ◯ⵔ
