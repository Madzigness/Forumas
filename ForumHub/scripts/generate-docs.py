import json
from pathlib import Path
paths={}
ops=[]
def add(method,path,name,body=None,auth=False,status=200,extra=None):
    parms=[{"name":p,"in":"path","required":True,"schema":{"type":"integer","minimum":1}} for p in __import__('re').findall(r'{(\w+)}',path)]
    if extra: parms+=extra
    code=str(status)
    o={"summary":name,"operationId":method.lower()+''.join(x.title() for x in __import__('re').split(r'[/{}]+',path) if x),"parameters":parms,"responses":{code:{"description":"Sėkminga operacija",**({"content":{"application/json":{"schema":{"type":"object","additionalProperties":True}}}} if status!=204 else {})},**{str(c):{"description":d,"content":{"application/json":{"schema":{"$ref":"#/components/schemas/Error"}}}} for c,d in [(400,"Neteisingas JSON"),(401,"Reikalinga autentifikacija"),(403,"Nėra leidimo"),(404,"Resursas nerastas"),(409,"Konfliktas"),(415,"Netinkamas turinio tipas"),(422,"Validacijos klaida"),(503,"Paslauga nepasiekiama")]}}}
    if auth:o["security"]=[{"bearerAuth":[]}]
    if body is not None:
        o["requestBody"]={"required":True,"content":{"application/json":{"schema":{"type":"object","properties":{k:{"type":"boolean" if isinstance(v,bool) else "integer" if isinstance(v,int) else "string","example":v} for k,v in body.items()},"required":list(body.keys())},"example":body}}}
    paths.setdefault(path,{})[method.lower()]=o
    ops.append((method,path,name,body,auth,status))
pagination=[{"name":k,"in":"query","schema":{"type":t,"default":v}} for k,t,v in [('page','integer',1),('limit','integer',10),('q','string','')]]
for base,one,label,b in [
('/topics','/topics/{topicId}','Tema',{'category_id':1,'title':'Nauja diskusija','description':'Prasmingas temos aprašymas','pinned':False}),
('/topics/{topicId}/posts','/topics/{topicId}/posts/{postId}','Pranešimas',{'body':'Prasmingas pranešimas'}),
('/topics/{topicId}/posts/{postId}/comments','/topics/{topicId}/posts/{postId}/comments/{commentId}','Komentaras',{'body':'Prasmingas komentaras'}),
('/categories','/categories/{categoryId}','Kategorija',{'name':'Nauja kategorija','description':'Prasmingas kategorijos aprašymas','color':'blue'})]:
    add('GET',base,label+' – sąrašas',extra=pagination+([{'name':'category_id','in':'query','schema':{'type':'integer'}},{'name':'sort','in':'query','schema':{'type':'string','enum':['recent','popular']}}] if base=='/topics' else []))
    add('POST',base,label+' – sukurti',b,True,201)
    add('GET',one,label+' – gauti')
    add('PUT',one,label+' – redaguoti',b,True)
    add('DELETE',one,label+' – pašalinti',None,True,204)
add('POST','/auth/register','Registracija',{'username':'Naujas narys','email':'narys@example.com','password':'StrongPassword123!'},False,201)
add('POST','/auth/login','Prisijungimas',{'email':'matas@forumhub.lt','password':'{{demoPassword}}'})
add('POST','/auth/refresh','Atnaujinti žetoną (HttpOnly slapukas)')
add('POST','/auth/logout','Atsijungti',status=204)
add('GET','/dashboard','Suvestinė: temos, kategorijos, naudotojai ir pranešimai')
add('GET','/search','Paieška',extra=[{'name':'q','in':'query','required':True,'schema':{'type':'string'}}])
add('GET','/me','Mano profilis',auth=True)
add('PUT','/me','Redaguoti profilį',{'username':'Matas','bio':'Domiuosi programavimu'},True)
add('GET','/users','Naudotojų sąrašas (administratorius)',auth=True)
add('GET','/users/{userId}','Naudotojo profilis ir temos',auth=True)
add('PUT','/users/{userId}','Valdyti naudotoją (administratorius)',{'role':'member','active':True},True)
add('DELETE','/users/{userId}','Pašalinti naudotoją (administratorius)',auth=True,status=204)
add('GET','/reports','Pranešimų sąrašas (administratorius)',auth=True)
add('POST','/reports','Pranešti apie turinį',{'target_type':'topic','target_id':1,'reason':'Netinkamas turinys'},True,201)
add('PUT','/reports/{reportId}','Keisti pranešimo būseną',{'status':'resolved'},True)
for m,status in [('GET',200),('POST',200),('DELETE',204)]:add(m,'/topics/{topicId}/posts/{postId}/reactions','Reakcijos: '+m,auth=True,status=status)
spec={'openapi':'3.0.3','info':{'title':'ForumHub REST API','version':'1.0.0','description':'Tema → Pranešimas → Komentaras. JWT HS256; svečias, narys, administratorius. Puslapiavimas, filtravimas, hypermedia. Administratoriaus teisių reikia kategorijoms ir naudotojams valdyti.'},'servers':[{'url':'/api'}],'paths':paths,'components':{'securitySchemes':{'bearerAuth':{'type':'http','scheme':'bearer','bearerFormat':'JWT'}},'schemas':{'Error':{'type':'object','required':['error','status'],'properties':{'error':{'type':'string'},'status':{'type':'integer'}}}}}}
Path('docs/openapi.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2))
# Postman runnable primary 15, with dynamic created IDs and demo member auth. Extra endpoints in separate folder.
def request(name,method,path,body=None,expected=200,save=None,auth=True):
    path=path.replace('{topicId}','{{topicId}}').replace('{postId}','{{postId}}').replace('{commentId}','{{commentId}}').replace('{categoryId}','{{categoryId}}').replace('{userId}','{{userId}}').replace('{reportId}','{{reportId}}')
    url='{{baseUrl}}/api'+path
    headers=[{'key':'Content-Type','value':'application/json'}] if body is not None else []
    if auth:headers.append({'key':'Authorization','value':'Bearer {{accessToken}}'})
    req={'method':method,'header':headers,'url':url}
    if body is not None:req['body']={'mode':'raw','raw':json.dumps(body,ensure_ascii=False)}
    script=[f"pm.test('HTTP {expected}', () => pm.response.to.have.status({expected}));"]
    if save:script.append("if (pm.response.code < 300) pm.collectionVariables.set("+json.dumps(save)+", pm.response.json()."+('access_token' if save=='accessToken' else 'id')+");")
    return {'name':name,'request':req,'event':[{'listen':'test','script':{'type':'text/javascript','exec':script}}]}
login=request('Prisijungimas nario paskyra','POST','/auth/login',{'email':'matas@forumhub.lt','password':'{{demoPassword}}'},save='accessToken',auth=False)
core=[login]
for label,base,one,b,save in [('Tema','/topics','/topics/{topicId}',{'category_id':1,'title':'Postman testas','description':'Laikina bandomoji tema','pinned':False},'topicId'),('Pranešimas','/topics/{topicId}/posts','/topics/{topicId}/posts/{postId}',{'body':'Postman testavimo pranešimas'},'postId'),('Komentaras','/topics/{topicId}/posts/{postId}/comments','/topics/{topicId}/posts/{postId}/comments/{commentId}',{'body':'Postman testavimo komentaras'},'commentId')]:
    core += [request(label+' CREATE','POST',base,b,201,save),request(label+' LIST','GET',base+'?page=1&limit=5',auth=False),request(label+' READ','GET',one,auth=False),request(label+' UPDATE','PUT',one,{**b,**({'title':'Atnaujinta Postman tema'} if save=='topicId' else {'body':'Atnaujintas bandomasis tekstas'})})]
core += [request('Komentaras DELETE','DELETE','/topics/{topicId}/posts/{postId}/comments/{commentId}',expected=204),request('Pranešimas DELETE','DELETE','/topics/{topicId}/posts/{postId}',expected=204),request('Tema DELETE','DELETE','/topics/{topicId}',expected=204),request('404 resursas','GET','/topics/999999999',expected=404,auth=False),request('422 blogas payload','POST','/topics',{'title':''},422),request('401 svečias','POST','/topics',{'title':'Svecias'},401,auth=False),request('403 kito naudotojo tema','DELETE','/topics/2',expected=403)]
extra=[]
for m,p,n,b,a,s in ops[15:]:
    extra.append(request(n,m,p,b,s,auth=a))
coll={'info':{'name':'ForumHub – REST API testai','schema':'https://schema.getpostman.com/json/collection/v2.1.0/collection.json','description':'Pirmas aplankas automatiškai išbando 15 CRUD/LIST metodų ir 4 klaidas. Papildomi metodai – paleisti individualiai; admin metodams prisijunkite admin paskyra. Nustatykite baseUrl ir demoPassword kintamuosius.'},'variable':[{'key':'baseUrl','value':'https://forumhub-ktu.YOUR-SUBDOMAIN.workers.dev'},{'key':'accessToken','value':''},{'key':'demoPassword','value':''},{'key':'topicId','value':'1'},{'key':'postId','value':'1'},{'key':'commentId','value':'1'},{'key':'categoryId','value':'1'},{'key':'userId','value':'3'},{'key':'reportId','value':'1'}],'item':[{'name':'15 pagrindinių metodų ir klaidų testai','item':core},{'name':'Papildomi metodai (individualiai)','item':extra}]}
Path('docs/postman.json').write_text(json.dumps(coll,ensure_ascii=False,indent=2))
rows=''.join('<tr><td><code>'+m+'</code></td><td><code>/api'+p+'</code></td><td>'+n+'</td><td>'+('JWT' if a else 'Viešas / slapukas')+'</td><td>'+str(s)+'</td></tr>' for m,p,n,b,a,s in ops)
Path('docs/index.html').write_text('''<!doctype html><html lang="lt"><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ForumHub API</title><link rel="stylesheet" href="/style.css"><body><main style="max-width:1100px;margin:35px auto;padding:20px"><a class="back" href="/">Grįžti į forumą</a><h1>ForumHub REST API</h1><p>API dokumentacija ir laboratorinių darbų demonstravimo medžiaga.</p><div class="row"><a class="button primary" href="/api/openapi.json">OpenAPI JSON</a><a class="button secondary" href="/docs/postman.json" download>Postman kolekcija</a></div><h2>Architektūra</h2><div class="card"><p><strong>Naršyklė (HTML, CSS, JS)</strong> → HTTPS / REST JSON → <strong>Cloudflare Worker (JavaScript)</strong> → SQL <strong>D1 (SQLite)</strong></p><p>Tema (1) → (N) Pranešimas (1) → (N) Komentaras. Kategorija → Temos. Naudotojai, sesijos, reakcijos, pranešimai apie turinį – papildomos lentelės.</p></div><h2>Autentifikacija</h2><p>POST /api/auth/login grąžina 15 min. HS256 JWT su ID, role, sid, iat, exp ir iss. Siųskite Authorization: Bearer &lt;token&gt;. Refresh žetonas (7 dienos) sukamas Secure, HttpOnly, SameSite=Strict slapuke. Atsijungimas ištrina sesiją, todėl ir access JWT iš karto nebegalioja.</p><h2>API metodai</h2><div class="card tablewrap"><table><thead><tr><th>Metodas</th><th>URI</th><th>Funkcija</th><th>Prieiga</th><th>HTTP</th></tr></thead><tbody>'''+rows+'''</tbody></table></div><h2>Pavyzdžiai</h2><div class="card"><p><code>GET /api/topics?page=1&amp;limit=5&amp;q=REST</code></p><p><code>GET /api/topics/1/posts/1/comments</code></p><p>200 – gauta; 201 – sukurta; 204 – pašalinta; 400 – blogas JSON; 401 – nėra galiojančio žetono; 403 – nėra leidimo; 404 – nerasta; 422 – netinkami duomenys.</p></div><h2>Išvados</h2><p>REST ištekliai susieti hierarchiniais adresais ir JSON nuorodomis. SQL raktai išsaugo duomenų ryšius, o JWT ir serverio teisių patikra atskiria skaitymą ir turinio valdymą.</p></main></body></html>''')
