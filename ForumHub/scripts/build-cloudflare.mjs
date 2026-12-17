import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
fs.mkdirSync('dist/server',{recursive:true});
const build=spawnSync(process.execPath,['scripts/bundle.mjs'],{stdio:'inherit'});
if(build.status!==0)process.exit(build.status||1);
fs.mkdirSync('dist/.openai',{recursive:true});
fs.writeFileSync('dist/.openai/hosting.json','{"d1":"DB"}');
