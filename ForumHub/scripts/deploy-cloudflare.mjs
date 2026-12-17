import fs from 'node:fs';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {randomBytes} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {createInterface} from 'node:readline/promises';
const root=fileURLToPath(new URL('../',import.meta.url));
process.chdir(root);
const wrangler=path.join(root,'node_modules','wrangler','bin','wrangler.js');
const question=createInterface({input:process.stdin,output:process.stdout});
function run(args){const r=spawnSync(process.execPath,[wrangler,...args],{stdio:'inherit'});if(r.status!==0)throw new Error('Wrangler komanda nepavyko: '+args.join(' '));}
function capture(args){const r=spawnSync(process.execPath,[wrangler,...args],{encoding:'utf8',stdio:['inherit','pipe','inherit']});if(r.status!==0)throw new Error('Wrangler komanda nepavyko: '+args.join(' '));return r.stdout;}
function build(){const r=spawnSync(process.execPath,['scripts/build-cloudflare.mjs'],{stdio:'inherit'});if(r.status!==0)throw new Error('Surinkimas nepavyko.');}
const loc='.cloudflare';
const secretFile=path.join(loc,'secrets.json');
const stateFile=path.join(loc,'deployment.json');
const random=()=>randomBytes(24).toString('base64url');
try{
 if(!fs.existsSync(wrangler))throw new Error('Pirma vykdykite npm install.');
 console.log('\nForumHub diegimas į JŪSŲ Cloudflare paskyrą. Esamas ChatGPT Site nebus keičiamas.\n');
 fs.mkdirSync(loc,{recursive:true});
 let config=JSON.parse(fs.readFileSync('wrangler.json','utf8'));
 if(!fs.existsSync(stateFile)){
   if(config.d1_databases?.length)throw new Error('Jau yra D1 konfigūracija, tačiau nerastas vietinis diegimo būsenos failas. Saugumo sumetimais automatiškai netęsiame.');
   const name=String((await question.question('Naujo Worker pavadinimas (Enter = forumhub-ktu): ')).trim()||'forumhub-ktu');
   if(!/^[a-z][a-z0-9-]{0,62}$/.test(name))throw new Error('Pavadinime gali būti mažosios raidės, skaitmenys ir brūkšneliai.');
   console.log('Pasirinkite dar nenaudojamą pavadinimą. Diegimas šiuo vardu gali pakeisti jau egzistuojantį Worker.');
   const confirm=await question.question('Patvirtinkite naujo Worker pavadinimą „'+name+'“ įvesdami TAIP: ');
   if(confirm.trim().toUpperCase()!=='TAIP')throw new Error('Diegimas atšauktas.');
   fs.writeFileSync(stateFile,JSON.stringify({name,dbName:name+'-db-'+randomBytes(4).toString('hex')},null,2));
 }
 question.close();
 const state=JSON.parse(fs.readFileSync(stateFile,'utf8'));
 config.name=state.name;
 fs.writeFileSync('wrangler.json',JSON.stringify(config,null,2)+'\n');
 // User must be logged in through wrangler login first.
 run(['whoami']);
 let list=JSON.parse(capture(['d1','list','--json']));
 if(!Array.isArray(list))throw new Error('Netikėtas D1 sąrašo formatas.');
 let db=list.find(x=>x.name===state.dbName);
 if(!db){
   console.log('Sukuriama nauja D1 duomenų bazė.');
   run(['d1','create',state.dbName,'--update-config','--binding','DB']);
   list=JSON.parse(capture(['d1','list','--json']));
   db=list.find(x=>x.name===state.dbName);
 }
 if(!db?.uuid&&!db?.id)throw new Error('Nepavyko nustatyti duomenų bazės UUID.');
 const dbid=db.uuid||db.id;
 config={name:state.name,main:'dist/server/index.js',compatibility_date:'2026-12-17',workers_dev:true,upload_source_maps:false,d1_databases:[{binding:'DB',database_name:state.dbName,database_id:dbid,migrations_dir:'migrations'}]};
 fs.writeFileSync('wrangler.json',JSON.stringify(config,null,2)+'\n');
 if(!fs.existsSync(secretFile)){
   fs.writeFileSync(secretFile,JSON.stringify({JWT_SECRET:randomBytes(48).toString('base64url'),ADMIN_PASSWORD:'FH-'+random(),DEMO_PASSWORD:'FH-'+random()},null,2),{mode:0o600});
 }
 console.log('\nTaikomos SQL migracijos į naują ForumHub D1 bazę.');
 run(['d1','migrations','apply','DB','--remote']);
 build();
 console.log('\nPublikuojamas Worker su saugiai sugeneruotomis paslaptimis.');
 run(['deploy','--secrets-file',secretFile]);
 console.log('\nDiegimas baigtas. Wrangler išvestyje aukščiau nurodytas svetainės workers.dev URL.');
 console.log('Paskyrų slaptažodžiai yra .cloudflare/secrets.json faile: ADMIN_PASSWORD ir DEMO_PASSWORD.');
 console.log('Administratorius: admin@forumhub.lt | Narys: matas@forumhub.lt');
 console.log('Niekam neskelbkite JWT_SECRET ar administratoriaus slaptažodžio. .cloudflare katalogo nekelkite į Git.');
}catch(e){console.error('\n'+e.message);process.exitCode=1;}
finally{question.close();}
