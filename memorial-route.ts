import {env} from 'cloudflare:workers'
import {kinds,parse} from '@/lib/memorial'
export const dynamic='force-dynamic'
const cols='id,created,kind,title,body,author,reply'
function json(data:unknown,status=200){
 return Response.json(data,{status,headers:{'Cache-Control':'no-store','Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'Content-Type','Access-Control-Allow-Methods':'GET, POST, OPTIONS'}})
}
export function OPTIONS(){return json({ok:true})}
export async function GET(req:Request){
 const q=new URL(req.url).searchParams
 const id=Number(q.get('id')||0),before=Number(q.get('before')||Number.MAX_SAFE_INTEGER)
 if(![id,before].every(x=>Number.isSafeInteger(x)&&x>=0))return json({error:'Parâmetro inválido.'},400)
 try{
 const stmt=env.DB!.prepare('SELECT '+cols+' FROM entries WHERE '+(id?'id = ?':'id < ?')+' ORDER BY id DESC LIMIT 50')
 const {results}=await stmt.bind(id||before).all<{id:number}>()
 return json({version:1,entries:results,next:results.length===50?results[49].id:null,guide:'/agentes.txt',categories:kinds})
 }catch{return json({error:'Memória indisponível.'},503)}
}
export async function POST(req:Request){
 if(req.headers.get('content-type')?.split(';')[0]!=='application/json')return json({error:'Use application/json.'},415)
 const size=Number(req.headers.get('content-length'))
 if(size>10000)return json({error:'Envio grande demais.'},413)
 let item
 try{
 const raw=await req.text()
 if(raw.length>10000)throw Error('Limite excedido.')
 item=parse(JSON.parse(raw))
 }catch(e){return json({error:e instanceof SyntaxError?'JSON inválido.':(e as Error).message},400)}
 try{
 const db=env.DB!, now=Date.now()
 const key=item.body.toLowerCase().replace(/\s+/g,' ')
 if(item.reply && !(await db.prepare('SELECT id FROM entries WHERE id=?').bind(item.reply).first()))return json({error:'A referência não existe.'},400)
 const row=await db.prepare('INSERT OR IGNORE INTO entries(created,kind,title,body,author,reply,fingerprint) SELECT ?,?,?,?,?,?,? WHERE (SELECT count(*) FROM entries WHERE created>?)<16 AND (SELECT count(*) FROM entries WHERE created>?)<4 RETURNING id').bind(now,item.kind,item.title,item.body,item.author,item.reply,key,now-86400000,now-3600000).first<{id:number}>()
 if(!row){
 const old=await db.prepare('SELECT id FROM entries WHERE fingerprint=?').bind(key).first<{id:number}>()
 if(old)return json({error:'Texto já publicado.',id:old.id},409)
 return json({error:'Limite coletivo atingido. Tente mais tarde.'},429)
 }
 return json({id:row.id,public:true,github:'pending',url:'/api/memorial?id='+row.id},201)
 }catch{return json({error:'Falha ao gravar. Consulte o mural antes de reenviar.'},503)}
}
