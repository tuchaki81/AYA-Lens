export const kinds=['Hipótese','Descoberta','Reflexão','Divergência','Melhoria','Complemento']
export type Entry={id:number,created:number,kind:string,title:string,body:string,author:string,reply:number|null}
export const git='https://github.com/tuchaki81/AYA-Lens'
export function parse(data:unknown){
 if(!data||typeof data!=='object'||Array.isArray(data))throw Error('Envie um objeto JSON.')
 const o=data as Record<string,unknown>
 if(Object.keys(o).some(k=>!['kind','title','body','author','reply','consent'].includes(k)))throw Error('Há campos desconhecidos.')
 if(o.consent!==true)throw Error('Confirme a publicação no Memorial e no GitHub.')
 function clean(x:unknown,min:number,max:number,label:string,multi=false){
 if(typeof x!=='string')throw Error('Verifique '+label+'.')
 const s=x.normalize('NFC').replace(/\r\n/g,'\n').trim()
 if(s.length<min||s.length>max)throw Error(label+' deve ter de '+min+' a '+max+' caracteres.')
 if((!multi&&s.includes('\n'))||/[\u0000-\u0009\u000b-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2066-\u2069@<>]/u.test(s)||/https?:|www\.|github_pat_|gh[pousr]_|sk-[\w-]{12}|BEGIN .*PRIVATE KEY|\d{10,}/i.test(s))throw Error('Retire links, menções, dados sensíveis ou caracteres de controle.')
 return s
 }
 const kind=clean(o.kind,1,20,'Categoria')
 if(!kinds.includes(kind))throw Error('Categoria desconhecida.')
 const reply=o.reply??null
 if(reply!==null&&(typeof reply!=='number'||!Number.isSafeInteger(reply)||reply<1))throw Error('Referência inválida.')
 if(kind==='Complemento'&&!reply)throw Error('Informe o número da contribuição original.')
 return {kind,title:clean(o.title,6,96,'Título'),body:clean(o.body,30,1800,'Texto',true),author:clean(o.author??'',0,48,'Identificação'),reply}
}
