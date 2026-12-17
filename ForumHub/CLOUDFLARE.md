# ForumHub – diegimas į asmeninę Cloudflare paskyrą

Šis atskiras projekto variantas naudoja Cloudflare Workers ir Cloudflare D1 tiesiogiai, be ChatGPT Sites. Naudojama ta pati forumo sąsaja, SQL schema ir REST API. Nauja D1 bazė nepriklauso nuo senos ChatGPT Site ar vietinės SQLite bazės. Esamos paskyros, sesijos ir naudotojų turinys neperkeliami automatiškai; pirmą kartą sukuriami demonstraciniai duomenys.

## Windows

1. Įdiek Node.js 24 LTS ar naujesnę versiją iš https://nodejs.org/.
2. Išarchyvuok projektą. Atidaryk Cloudflare Dashboard: https://dash.cloudflare.com/ . Naudok Free planą, jeigu jis tinkamas tavo projektui. Jokio nuosavo domeno nereikia.
3. Jeigu dar neregistruotas workers.dev subdomenas, pasirink Workers & Pages ir nustatyk savo paskyros subdomeną. Galima naudoti Dashboard siūlomą vardą.
4. Du kartus spustelk Diegti-Cloudflare.bat. Šis failas įdiegia Wrangler, paleidžia Cloudflare OAuth prisijungimą naršyklėje, tada pradeda diegimą.
5. Leisk Wrangler pasiekti tik tavo pasirinktą Cloudflare paskyrą. API žetonų ar slaptažodžių ChatGPT siųsti nereikia.
6. Terminale įvesk norimą dar nenaudojamą Worker pavadinimą (pvz. forumhub-ktu) ir patvirtink TAIP. Patvirtink D1 migraciją, jei Wrangler paprašys.
7. Deploy išvestyje pamatysi tikrą svetainės URL, pvz. https://forumhub-ktu.mano-subdomenas.workers.dev.

## Alternatyva per VS Code terminalą

```powershell
npm install
npx wrangler login
npm run deploy
```

Jei PowerShell politika blokuoja npm.ps1, naudok Command Prompt arba npm.cmd ir npx.cmd.

Deploy skriptas sukuria naują unikalaus pavadinimo D1 DB, susieja ją su DB binding, pritaiko migrations/0000_forum.sql, surenka dist/server/index.js ir publikuoja Worker. Jis saugo pakartotiniam diegimui reikalingą būseną bei paslaptis .cloudflare kataloge. Pakartotinai paleidus toje pačioje projekto kopijoje, naudojama ta pati D1 bazė ir tie patys slaptažodžiai; nekurkite naujos kopijos kasdieniam deploy.

## Prisijungimas prie forumo

Atidaryk .cloudflare/secrets.json sugeneruotus slaptažodžius.

- Administratorius: admin@forumhub.lt, slaptažodis ADMIN_PASSWORD.
- Demonstracinis narys: matas@forumhub.lt, slaptažodis DEMO_PASSWORD.

Kiti demonstraciniai autoriai sukurti tik turinio pavyzdžiams ir neturi prisijungimo slaptažodžio. Šių paslapčių nekelk į Git ir neskelbk viešai. JWT_SECRET niekam nerodyk. ADMIN_PASSWORD ir DEMO_PASSWORD naudojami pradiniam duomenų bazės užpildymui, o ne esamų paskyrų slaptažodžių pakeitimui.

## Testavimas

- Svetainės URL – Wrangler deploy išvestis.
- GET /api/dashboard – bazės duomenų suvestinė.
- GET /api/topics – temų sąrašas.
- /docs – API dokumentacija.
- /api/openapi.json – OpenAPI.
- /docs/postman.json – Postman kolekcija su automatiniu baseUrl. Importavus nustatyk demoPassword kolekcijos kintamąjį į DEMO_PASSWORD. Vietiniame docs/postman.json baseUrl pakeisk tikru Worker adresu.

Testai vietoje: npm run test (Node.js 24+). Testai naudoja SQLite D1 adapterį, ne tavo produkcinę Cloudflare D1 DB.

## Svarbu

Projekto kodas paruoštas akademinei demonstracijai. Viešoji versija nėra pilnai audituota produkcinė paslauga. Worker URL prieinamas internetu; nenaudok mokamų planų ar papildomų paslaugų, jei jų nereikia. Jei Cloudflare siūlo mokamą planą, neprivalai jo įjungti. Niekada netrink D1 DB, jei joje turi vertingų duomenų. 
