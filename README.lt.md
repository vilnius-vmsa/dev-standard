**Lietuvių** | [English](README.md)

# Programinės įrangos kūrimo standartas

Vilniaus miesto savivaldybės programinės įrangos kūrimo, keitimo,
diegimo ir priežiūros standartas.

[![Naujausia versija](https://img.shields.io/github/v/release/vilnius-vmsa/dev-standard?display_name=tag&sort=semver&label=versija)](https://github.com/vilnius-vmsa/dev-standard/releases/latest)
[![Testai](https://github.com/vilnius-vmsa/dev-standard/actions/workflows/ci.pipeline.yml/badge.svg)](https://github.com/vilnius-vmsa/dev-standard/actions/workflows/ci.pipeline.yml)
[![Diegimas](https://github.com/vilnius-vmsa/dev-standard/actions/workflows/cd.deploy.yml/badge.svg)](https://github.com/vilnius-vmsa/dev-standard/actions/workflows/cd.deploy.yml)
[![CodeQL](https://github.com/vilnius-vmsa/dev-standard/actions/workflows/codeql.yml/badge.svg)](https://github.com/vilnius-vmsa/dev-standard/actions/workflows/codeql.yml)
[![Node.js 20 | 22+](https://img.shields.io/badge/Node.js-20%20%7C%2022%2B-339933?logo=nodedotjs&logoColor=white)](https://nodejs.org/)
[![Licencija: CC BY 4.0](https://img.shields.io/badge/licencija-CC_BY_4.0-2b5797?logo=creativecommons&logoColor=white)](LICENSE)

## Navigacija

- [Publikuota standarto svetainė](https://vilnius-vmsa.github.io/dev-standard/)
- [Atsisiųsti naujausią PDF](https://github.com/vilnius-vmsa/dev-standard/releases/latest/download/dev-standard.pdf)
- **[→ Greitas startas](docs/00-greitas-startas.md)** – pradėkite čia
- [Turinys](docs/index.md) – pilnas standarto turinys
- [Pakeitimų žurnalas](changelog.md) – versijų istorija

## Kam taikomas

- Vidinėms savivaldybės komandoms
- Pavaldžioms įstaigoms
- Išoriniams tiekėjams (per viešuosius pirkimus)

Detaliau: [2 skyrius – Standarto paskirtis ir taikymo sritis](docs/02-paskirtis-ir-taikymo-sritis.md)

## Versija

[![Naujausia versija](https://img.shields.io/github/v/release/vilnius-vmsa/dev-standard?display_name=tag&sort=semver&label=versija)](https://github.com/vilnius-vmsa/dev-standard/releases/latest)
[![Išleidimo data](https://img.shields.io/github/release-date/vilnius-vmsa/dev-standard?label=i%C5%A1leista)](https://github.com/vilnius-vmsa/dev-standard/releases/latest)

## Vietinis paleidimas

Reikalinga Node.js 20 arba 22 ir naujesnė versija.

```bash
npm ci
npm run build
```

Priklausomybių saugumo patikra, naudojama ir CI procese:

```bash
npm audit --audit-level=high
```

Komanda grąžina klaidą, jei aptinkama aukšto (`high`) arba kritinio
(`critical`) lygio pažeidžiamumų.

Vietinis surinkimas apima tik `docs/`. Norėdami peržiūrėti versijų pasirinkimą,
pirmiausia nukopijuokite ankstesnes versijas iš versijų žymų; pašalinti galima
su `--clean`. Nukopijuojamos visos versijos, kurias galėtų rodyti kitas
diegimas, o `docs/` pasirinkime pažymima kaip `Neišleista`:

```bash
npm run versions:snapshot
npm run versions:snapshot -- --clean
```

## Reikalavimai DI agentams

Kiekvienas `ai-reviewable` reikalavimas `docs/` kataloge turi žymą, pvz.,
`<!-- CODE-SEC-P01 | ai-reviewable | stacks=all | enforced-by=ai -->`, ir angliškai suformuluotą sakinį faile
`standard/rules.en.yaml`. Privalomas yra lietuviškas tekstas; angliškas tekstas skirtas DI agentams ir Copilot kodo peržiūrai.

Kai pridedate ar keičiate `ai-reviewable` reikalavimą:

1. Pridėkite arba atnaujinkite žymą (`stacks` iš `standard/stacks.yaml`, `enforced-by` – `ai` arba `tool:<pavadinimas>`).
2. Įrašykite anglišką tekstą į `standard/rules.en.yaml` ir paleiskite `npm run rules:accept -- <REIKALAVIMO-ID>`.
   Kol angliško teksto nėra arba jis pasenęs, CI blokuoja pakeitimą.
3. Turi praeiti `npm run rules:validate -- --strict`.

Kaip DI peržiūros įrankiai turi atlikti peržiūrą (svarbos žymos, pastabų formatas, santrauka), aprašyta vieną kartą
faile `standard/skills/dev-standard/review-method.md`. Leidimo metu šis tekstas įdedamas į
`dev-standard-all.instructions.md` pradžią, o `dev-standard` skill jį pateikia kaip failą šalia `SKILL.md`, todėl Copilot PR peržiūra ir vietiniai DI agentai naudoja tą patį formatą. Peržiūros pastabos, svarbios tik
vieno stack'o failams (DevOps profilių patikros), yra `standard/review-notes/<stack>.md`; leidimo metu kiekviena
įdedama į to stack'o instrukcijų failo pradžią, todėl peržiūra jas skaito tik tada, kai pakeitimas paliečia tuos failus.
`rules:validate` nepraeina, jei kuriame nors iš jų nurodytas neegzistuojantis reikalavimo ID ar skyriaus numeris.

Prie kiekvieno leidimo pridedamas `dev-standard-agent-bundle.zip` (Copilot instrukcijų failai, `dev-standard`,
`dev-standard-docs` ir `dev-standard-adr` skill, `AGENTS.md` fragmentas, `rules.json`). Angliškas reikalavimų sąrašas svetainėje – `/rules`.

Skill laikomi `standard/skills/<pavadinimas>/` (`dev-standard`, `dev-standard-docs`, `dev-standard-adr`) ir į paketą patenka
nepakeisti; `rules:validate` tikrina jų antraštę (frontmatter), santykines nuorodas, reikalavimų ID, skyrių
numerius ir nuorodas į svetainę. `dev-standard-docs` DI agentams perteikia G priedo dokumentacijos rengimo metodiką
(`docs/priedai/dokumentacijos-rengimo-metodika.md`), kartu su šablonais ir nuorodų tikrintuvu `check-docs.py`.
`dev-standard-adr` nurodo, kaip turi būti parašytas ADR: pagal D priedo šabloną, toks pat trumpas kaip jo pavyzdys
(paketas pavyzdį prideda prie skill), kiekvienas punktas vienu ar dviem sakiniais, sprendimai ir jų priežastys vietoj
žurnalų, kiekvienas faktas vieną kartą, reikalavimų ID su jų prasme, paprasta kalba; jo `check_adr.py` praneša apie
ilgį, šablone nesančias ir trūkstamas dalis (ir lietuviškomis antraštėmis), ilgus sakinius ir punktus,
pasikartojimus ir nepaaiškintus reikalavimų ID.
Kodo blokas `docs/` kataloge, prieš kurį yra `<!-- skill-file: <skill>/templates/<failas> -->`, kuriant paketą
nukopijuojamas į tą skill, todėl D ir F priedų ADR ir runbook šablonai turi vieną šaltinį.

GitHub organizacijos Copilot nurodymai (custom instructions) nustatomi vieną kartą rankiniu būdu ir tik nukreipia į
reikalavimų failus (Copilot kodo peržiūra neatidaro nuorodų, o laukas leidžia 4 000 simbolių):

> Repositories follow the VMS dev standard. Its rules are in `.github/instructions/dev-standard-*.instructions.md`;
> apply them. If they are missing, say so in the review summary.

## CI/CD ir versijos išleidimas

Pull request į `main` šaką automatiškai patikrina priklausomybių saugumą
ir Docusaurus svetainės surinkimą.

Naujos versijos išleidimas:

1. Sujunkite planuojamus pakeitimus į `main` šaką.
2. GitHub skiltyje **Actions** paleiskite **CI: Create release tag** workflow.
3. Įveskite žymą, sudarytą iš `v` ir trijų skaičių, pavyzdžiui,
   `v1.2.3`, naujesnę už visas esamas versijas (workflow žymi `main`), ir
   trumpai aprašykite, kodėl versija išleidžiama.
4. Workflow patikrins žymą, sukurs GitHub Release ir automatiškai
   sugeneruos pakeitimų suvestinę iš Git commit bei sujungtų pull request.
5. Release workflow surinks ir prie GitHub Release pridės viešai
   atsisiunčiamą PDF failą.
6. **CD: Deploy to GitHub Pages** surinks būtent pažymėtą versiją ir
   publikuos svetainę į GitHub Pages. Pažymėta versija rodoma svetainės
   šaknyje, o versijų pasirinkime yra ir kiekvienos iš trijų ankstesnių minor
   versijų naujausias pataisymas (pvz., `1.3.5` adresu `/1.3/`), surinkimo metu
   nukopijuotas iš jo Git žymos. Versijos iki `1.3.0` nerodomos.

Release taip pat sukuriamas automatiškai, kai į GitHub įkeliama tinkamo
formato Git žyma, pavyzdžiui, `v1.2.3`. Žymos su raidėmis, papildomomis
dalimis ar išankstinės versijos priesagomis nepriimamos.

Pakartotiniam jau publikuotos versijos diegimui galima rankiniu būdu
paleisti **CD: Deploy to GitHub Pages** ir nurodyti jos žymą. Nurodyta versija
rodoma svetainės šaknyje, todėl ankstesnės minor versijos žyma grąžina svetainę
į tą versiją; jos versijų pasirinkime tada rodomos tik už ją senesnės versijos.

Ankstesnės minor versijos pataisymui (pvz., `v1.3.6` po `v1.4.0`) sukurkite
šaką iš naujausios tos versijos žymos, įtraukite pataisymą ir iš tos šakos
įkelkite naują žymą. GitHub paleidžia release workflow tokį, koks jis yra
pažymėtame commit, todėl pirmiau atnaujinkite jį iš `main`:

```bash
git checkout main -- .github/workflows/ci.create-tag.yml
git commit -m "Use the current release workflow"
```

Tada pataisymas nežymimas kaip naujausias GitHub Release, o iš naujo
diegiama naujausia versija; jos versijų pasirinkime pataisymas rodomas, jei ta
minor versija yra tarp trijų rodomų. Jei pataisymas buvo išleistas su pasenusiu
workflow ir tapo naujausiu, vėl pažymėkite naujausią versiją kaip naujausią ir
rankiniu būdu paleiskite **CD: Deploy to GitHub Pages** su jos žyma:

```bash
gh release edit v1.4.0 --latest
```

GitHub Release suvestinė generuojama pagal
[`.github/release.yml`](.github/release.yml). Failas
[`changelog.md`](changelog.md) lieka ilgalaikis, rankiniu būdu prižiūrimas
versijų žurnalas.

## Licencija

[![CC BY 4.0](https://licensebuttons.net/l/by/4.0/88x31.png)](https://creativecommons.org/licenses/by/4.0/)

Ši medžiaga platinama pagal
[Creative Commons Priskyrimas 4.0 Tarptautinė (CC BY 4.0)](LICENSE)
licenciją.

## Kontaktai

Vilniaus miesto savivaldybės administracijos [Inovacijų ir technologijų grupė](https://vilnius.lt/struktura-ir-kontaktai/inovaciju-ir-technologiju-grupe)
