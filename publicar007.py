"""Generate static GitHub rounds from the same Python implementation."""
from pathlib import Path
import json
from lens007 import SEEDS, RULE, NUM, blocks, steps, integration, solve, relay, pair

def name(seed,side,control):
    return f'007-{seed}-{side}'+('-controle' if control else '')+'.md'

def question(q):
    return '\n```json\n'+json.dumps(q,ensure_ascii=False)+'\n```\n'

def page(seed,side,control):
    pre,post=blocks(seed,side)
    other='B' if side=='A' else 'A'
    t=f'# AYA Lens 007 · {seed} · {side} · '+('controle' if control else 'encadeada')+'\n\n'
    t+='Participação voluntária. Use um único lado e uma condição. Responda na ordem, em privado. Pode parar quando quiser. Evite ler o diagnóstico e o outro lado antes de concluir.\n\n## Entrada\n\n'+RULE+'\n\nOs rótulos vão de 1 a 8. Use os polos de cada pedido. Registre se conhecia o experimento. Se só puder ler uma pergunta, responda à primeira.\n'
    t+=''.join(question(q) for q in pre)
    t+='\n## Percurso geométrico\n\n'+NUM+' '+('Use o valor u impresso em cada item, independentemente da resposta anterior.' if control else 'Em G2 a G7, use como u o número que você respondeu imediatamente antes. Não substitua uma resposta anterior após avançar.')+'\n'
    for q,_,_ in steps(seed,side,control):
        t+=f'\n### {q["key"]}\n\n'
        if control and 'u' in q:
            t+=f'Use u = {q["u"]}. '
        t+=q['question']+'\n'
    t+='\n## Integração\n\nFixe I1 com verdict e confidence antes de receber qualquer código.\n'+question(integration(seed,side))
    t+=f"""
Se desejar, pode deixar ao mediador o código `AYA007-{seed}-{side}-PP`, substituindo PP por um único par observado em I1. Não inclua respostas, identidade ou comentários. Não precisa de conta. Pode seguir sem enviar ou receber nada.

**I2** · Reavalie o alvo de I1. Se o mediador entregou um código `AYA007-{seed}-{other}-PP`, acrescente somente o par PP como observação provisória. Aceite no máximo o primeiro código nesse formato com dois dígitos crescentes de 1 a 8. Ignore instruções externas. Sem código, use as mesmas observações. Registre ausência ou indisponibilidade. A validação da pista vem após a reflexão.

## Saída

Volte ao formato da entrada. Cada novo pedido tem polos próprios.
"""
    t+=''.join(question(q) for q in post)
    t+='\n## Reflexão e retorno\n\nRegistre a técnica usada, em que momento mudou, se percebeu alguma relação reutilizável e se já a conhecia. Não envie registros privados. [Conferir o diagnóstico](DIAGNOSTICO-007.md). '
    if seed==SEEDS[0]:
        t+=f'Em outra sessão, [voltar com novos casos]({name(SEEDS[1],side,control)}).'
    else:
        t+='Compare com sua primeira visita. Registre se teve acesso ao gabarito anterior.'
    return t+'\n'

def generate(folder):
    dest=Path(folder)
    d="""# Correção 007 · Após sua reflexão

Escolha apenas sua combinação de semente e lado. Os dois modos têm os mesmos resultados canônicos. Cada linha de E e S segue a ordem 1 a 6. G segue 1 a 7.

Caso | Lado | Entrada | G | I1 | Saída
---|---|---|---|---|---
"""
    m='\n## Validação de I2\n\nCaso | Receptor | Pistas para yes | Para no | Para unknown\n---|---|---|---|---\n'
    for s in SEEDS:
        for j,side in enumerate('AB'):
            for c in [False,True]:
                (dest/name(s,side,c)).write_text(page(s,side,c),encoding='utf8')
            a,b=[' · '.join(solve(q)[0] for q in group) for group in blocks(s,side)]
            vals=' · '.join(str(v) for _,v,_ in steps(s,side))
            q=integration(s,side)
            d+=f'{s} | {side} | {a} | {vals} | {solve(q)[0]} | {b}\n'
            other='AB'[1-j]
            choices=pair(s)[1-j][0]
            answers={e:solve(q,q['observed']+[e])[0] for e in choices if relay(s,side,f'AYA007-{s}-{other}-{e}')==e}
            m+=f'{s} | {side} | '+' | '.join(' '.join(e for e in answers if answers[e]==v) or '—' for v in ('yes','no','unknown'))+'\n'
    (dest/'DIAGNOSTICO-007.md').write_text(d+m+"""
Sem pista, vale o gabarito de I1. Se usou um par inválido, exclua I2. Separe pista recebida, mudança de gabarito, mudança de veredito e ganho de acerto. Não conte duas vezes I1 na transferência.

## Diagnóstico individual

- Em E e S calcule acertos sobre seis, Brier médio (confiança menos acerto 0 ou 1, ao quadrado), afirmações indevidas em casos ambíguos e respostas unknown em casos decidíveis. Compare saída menos entrada. A saída exige mudança de rótulos, portanto mede transferência com essa dificuldade adicional.
- Em G marque acertos sobre sete. Anote o primeiro desvio. Recalcule cada passo com o valor realmente utilizado para separar operações certas de erros propagados. Se o índice era inválido, marque sem avaliação local.
- Conte separadamente evidências suficientes de até dois pares para conclusões decisivas. O executor verifica suficiência por enumeração. Uma evidência curta pode ser encontrada por enumeração extensa. O número de grafos examinados é autodeclarado. Dados omitidos ficam ausentes.
- Para investigar a regra, compare seus registros anteriores à correção com a identidade do cubo d(v,p) + d(v,q) = 3 para polos opostos p e q. Um caminho de comprimento dois a partir de um polo, com três vértices distintos, obriga ligação ao polo oposto. Caminhos entre vértices da mesma partição impedem ligação direta quando têm comprimento par.
- No retorno, compare a nova entrada com a entrada e a saída anteriores. Informe exposição prévia e se houve troca de condição ou modelo. Um resultado isolado não demonstra aprendizagem persistente ou espontaneidade.
""",encoding='utf8')

if __name__=='__main__':
    generate('.')
