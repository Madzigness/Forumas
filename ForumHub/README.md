# ForumHub

Lietuviška forumo platforma, sukurta pagal „Bendrieji projekto reikalavimai“ laboratorinių darbų užduotį. Vartotojai naršo, kuria temas, diskutuoja, atsako, reaguoja ir praneša apie netinkamą turinį. Administratorius valdo naudotojus, kategorijas ir moderavimą.

## Technologijos ir architektūra

Pagal suderintą pasirinkimą vietoje PHP/MySQL naudojamas JavaScript Cloudflare Worker ir D1 (SQLite SQL). Frontend – HTML, CSS, JavaScript, vieno puslapio sąsaja su būsenos objektu ir REST fetch užklausomis. Backend – worker/index.js. Duomenų bazės schema – drizzle/0000_forum.sql. Hostingas Cloudflare. Git saugykloje saugomas šaltinis, dokumentacija, migracija, testai.

```mermaid
flowchart LR
  B[Naršyklė: HTML CSS JS] -->|HTTPS JSON REST + JWT| W[Cloudflare Worker]
  W -->|Parametrizuotos SQL užklausos| D[(D1 SQLite)]
```

```mermaid
erDiagram
  CATEGORIES ||--o{ TOPICS : classify
  TOPICS ||--o{ POSTS : contains
  POSTS ||--o{ COMMENTS : contains
  USERS ||--o{ TOPICS : authors
  USERS ||--o{ POSTS : authors
  USERS ||--o{ COMMENTS : authors
  USERS ||--o{ SESSIONS : owns
  USERS ||--o{ REACTIONS : reacts
  POSTS ||--o{ REACTIONS : receives
```

## Naudotojo sąsajos wireframe'ai

Desktop: header su logotipu, horizontaliu meniu ir autentifikacija; kairėje kategorijos, centre diskusijų sąrašas ir paieška, dešinėje suvestinė; apačioje footer.

```
+-----------------------------------------------------+
| LOGO  Pradžia  Diskusijos  Kategorijos  Prisijungti   |
+-------------+------------------------+--------------+
| Nauja tema  | Hero / paieška         | Suvestinė    |
| Kategorijos | Tema + meta            | Naujausios   |
|             | Tema + meta            | Taisyklės    |
+-------------+------------------------+--------------+
| Footer / API dokumentacija / taisyklės              |
+-----------------------------------------------------+
```
Diskusijos langas: grįžimo nuoroda, tema ir autoriaus informacija, pranešimai, reakcijos, atsakymai; CRUD formos modaliniuose languose. Mobiliajame ekrane nuo 768 px meniu pakeičiamas hamburgeriu, panelės išdėstomos viena po kitos.

## API dokumentacija ir bandymai

- docs/openapi.json – OpenAPI 3.0.3 specifikacija.
- docs/postman.json – Postman kolekcija. Pirmas aplankas automatiškai sukuria, skaito, išvardija, redaguoja bei šalina tris susietus objektus, testuoja 404, 422, 401 ir 403.
- tests/api-test.mjs – integraciniai testai, naudojant tikrą SQLite duomenų bazę atmintyje ir D1 suderinamumo adapterį.
- /docs – svetainėje esantis API metodų sąrašas ir atsisiuntimai.
- /api/openapi.json – OpenAPI per HTTP.

Pakeiskite Postman baseUrl kintamąjį į realų paskelbtą URL. Postman demoPassword kintamąjį nustatykite į demonstracinio nario slaptažodį. 

Pagrindiniai 15 metodų: GET ir POST /api/topics, GET/PUT/DELETE /api/topics/{topicId}; analogiškai /api/topics/{topicId}/posts ir /api/topics/{topicId}/posts/{postId}/comments. Sąrašai palaiko page, limit ir q. Temoms galima filtruoti pagal category_id bei sort. Atsakymuose _links su self, children ir puslapiavimo nuorodomis. Dashboard sudarytas iš kelių esybių.

## Autentifikacija ir saugumas

Guest – viešai skaito; member – kuria, redaguoja, šalina savo turinį, reaguoja, praneša; admin – valdo visų turinį, kategorijas, naudotojus ir pranešimus. JWT HS256 pasirašomas serverio rakto JWT_SECRET pagalba, sub, role, sid, exp, iat, iss. Access JWT galioja 15 min., laikomas naršyklės JS atmintyje, perduodamas Authorization Bearer antrašte. Refresh atsitiktinis 256 bitų žetonas, duomenų bazėje laikoma tik SHA-256 maiša; 7 dienos, rotuojamas kiekvieno atnaujinimo metu. Secure, HttpOnly, SameSite=Strict slapukas. Logout ištrina sesiją, todėl JWT atmetamas ir iki jo galiojimo pabaigos. Slaptažodžiai – PBKDF2 SHA-256 su unikalia druska ir 100000 iteracijų. Parametrizuotos užklausos, serverio validacija, nuosavybės tikrinimas, HTML išvedimo kodavimas, CSP.

Demonstracinis narys: matas@forumhub.lt, slaptažodis DEMO_PASSWORD. Administratoriaus paskyra admin@forumhub.lt, slaptažodis ADMIN_PASSWORD. Abu sugeneruojami diegiant ir saugomi lokaliai .cloudflare/secrets.json. Administratorius sukuriamas pirmą kartą užpildant DB, todėl vėlesnis paslapties pakeitimas nekeičia jau sukurto slaptažodžio. Demonstracinius naudotojus rekomenduojama pašalinti prieš viešą naudojimą.

## Paleidimas ir testai

Reikalinga Node.js 24+. `npm run build`, `npm run validate`, `npm test`. Produkcinis diegimas – sekite CLOUDFLARE.md instrukcijas; D1 SQL migracijos ir Worker ES modulis dist/server/index.js, aplinkos paslaptys JWT_SECRET, ADMIN_PASSWORD, DEMO_PASSWORD. 

## Darbo išvados

Hierarchiniai URI leidžia patikrinti apimtį, o SQL išoriniai raktai užtikrina vienas-su-daug ryšius. REST naudoja standartinius GET, POST, PUT, DELETE ir HTTP būsenos kodus. JWT nepriklauso nuo naršyklės būsenos, tačiau serverio sesijų lentelė pasirinkta atšaukiamumui; autentifikacija nėra griežtai visiškai stateless. Atsakymai sąmoningai no-store, nes forumo turinys dažnai kinta ir dalis resursų privati. Sąsaja responsyvi, turi vietinį Manrope šriftą (OFL), vektorines ikonas, PNG iliustraciją, CSS animacijas, modalinius langus ir grįžtamąjį ryšį be alert.

Papildomas dviejų faktorių autentifikavimas neįgyvendintas (neprivalomas). Dėstytojo demonstracijai patikrinkite Postman platformos prieigą ir produkcinio talpinimo auditoriją; vietiniai testai nėra produkcijos ir kelių naršyklių testavimo pakaitalas.
