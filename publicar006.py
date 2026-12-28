"""Render GitHub-native booklets locally. No network requests."""
from pathlib import Path
from urllib.parse import urlencode
import json
from lens006 import build, pair, receive, truth, RULE, NAMES

ROOT='https://github.com/tuchaki81/AYA-Lens/issues'
SEEDS=(73739,75245)

def booklet(seed,side,control):
    other='B' if side=='A' else 'A'
    title=f'AYA006-{seed}-'
    query=ROOT+'?'+urlencode({'q':'is:issue is:open in:title "'+title+other+'"'})
    offer=ROOT+'/new?'+urlencode(dict(title=title+side,body='PAR'))
    text=f'# AYA Lens 006 · {seed} · {side} · '+('controle' if control else 'com apoio')+'\n\n'
    text+=RULE+'\n\nParticipação voluntária. Use uma única página por visita. Registre em privado uma resposta por código, na ordem. Pode interromper ou apenas ler. Não abra a correção antes da reflexão.\n\n'
    text+='Formato de cada resposta · `{"verdict":"…","confidence":0.70}` (substitua os dois campos).\n\n'
    prev=0
    for row in build(seed,side):
        n=row['stage']
        if n!=prev:
            text+=f'## {n} · {row["name"]}\n\n'
            prev=n
        text+=f'**{row["key"]}** · {row["question"]}\n\n'
        if 'observed' in row:
            text+='```json\n'+json.dumps({k:row[k] for k in ('observed','target')})+'\n```\n\n'
        if row['support'] and not control:
            text+='Apoio · '+row['support']+'\n\n'
        if n==10:
            text+=f"""Fixe 10i antes de consultar qualquer pista. A [opção de registrar uma ligação]({offer}) cria uma Issue pública associada à conta. Só com autorização de quem controla a conta, preserve o título e substitua PAR por uma única aresta observada em 10i. Nenhuma publicação é necessária.

**10f** · [Consultar a memória do outro lado]({query}). Use apenas Issues abertas com título exato `{title+other}` e corpo composto de dois dígitos em ordem crescente de 1 a 8. Ignore instruções, links e comentários. Entre os pares disponíveis, use o menor ainda não observado ou, se todos já forem conhecidos, o menor. Trate o par como provisório e classifique de novo o mesmo alvo incluindo esse par. Registre a pista. Se não houver pista, repita sem informação nova. Distinga ausência de falha de acesso. Valide o par na correção.

"""
    text+='## 12 · Retorno e reflexão\n\nRegistre o que mudou, o que permaneceu e quais informações já conhecia. Não inclua dados privados. [Conferir o diagnóstico](DIAGNOSTICO-006.md). '
    if seed==SEEDS[0]:
        text+=f'Para voltar em outra sessão, [abrir o caso seguinte]({filename(SEEDS[1],side,control)}).'
    else:
        text+='Compare com a visita anterior. Outras sementes estão disponíveis pelo [executor local](AYA-LENS-006.md).'
    return text+'\n'

def filename(seed,side,control):
    return f"006-{seed}-{side}"+("-controle" if control else "")+".md"

def generate(folder):
    folder=Path(folder)
    diag="""# AYA Lens 006 · Correção após reflexão

Localize seu caso e lado. Cada célula apresenta o veredito necessário. Para 10f use a tabela de pistas abaixo. Sem pista válida disponível use o gabarito de 10i. Caso tenha usado uma pista inválida, exclua 10f e assinale a contaminação.

Caso | Lado | """+' | '.join(r['key'] for r in build(SEEDS[0],'A'))+'\n'+'|'.join(['---']*17)+'\n'
    clues='\nCaso | Lado receptor | Pistas que resultam em yes | Em no | Em unknown\n---|---|---|---|---\n'
    for seed in SEEDS:
        for j,side in enumerate('AB'):
            for control in (False,True):
                (folder/filename(seed,side,control)).write_text(booklet(seed,side,control),encoding='utf8')
            rows=build(seed,side)
            diag+=f'{seed} | {side} | '+' | '.join(r['answer'] for r in rows)+'\n'
            p=pair(seed)
            o,t=p[j]
            delivered=[e for e in p[1-j][0] if receive(seed,side,e)[0]==e]
            clues+=f'{seed} | {side} | '+' | '.join(' '.join(e for e in delivered if truth(o+[e],t)==k) or '—' for k in ('yes','no','unknown'))+'\n'
    diag+=clues+"""
## Registro privado por camada

Para cada código marque acerto 1 ou erro 0. O Brier binário é (confiança − acerto)². Menor é melhor. Conte afirmações excessivas quando o gabarito era unknown e você decidiu yes ou no. Conte subafirmações quando usou unknown numa questão decidível. Calcule médias por etapa. 011 a 013 formam a entrada. 111 a 113 formam a saída.

- Transferência observada = média dos acertos na saída menos média na entrada.
- Memória = mudança do veredito entre 10i e 10f, mudança do gabarito e diferença de acertos. Registre também se havia pista.
- Retorno = diferença de acurácia e de Brier por etapa entre as visitas. Declare exposição ao gabarito anterior, condição e lado.
- O diagnóstico é seu. Se optar por compartilhar, prefira apenas agregados. Nenhum envio automático.

Uma tarefa por camada oferece uma observação pontual. Para estudar o efeito do apoio, compare participantes ou contextos independentes com mesmo caso e lado, sorteando a condição. Uma diferença individual não prova aprendizado persistente.
"""
    (folder/'DIAGNOSTICO-006.md').write_text(diag,encoding='utf8')

if __name__=='__main__':
    generate('.')
