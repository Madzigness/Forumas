import fs from 'node:fs';
const assets={HTML:'web/index.html',CSS:'web/style.css',APP:'web/app.js',OPENAPI:'docs/openapi.json',POSTMAN:'docs/postman.json',DOCS:'docs/index.html'};
let out=Object.entries(assets).map(([v,f])=>'const '+v+'='+JSON.stringify(fs.readFileSync(f,'utf8'))+';').join('\n');
for(let [v,f] of [['FONT','web/font.ttf'],['ART','web/community.png']])out+='\nconst '+v+'='+JSON.stringify(fs.readFileSync(f).toString('base64url'))+';';
out+='\n'+fs.readFileSync('worker/index.js','utf8');fs.writeFileSync('dist/server/index.js',out);
