## Aprašymas / Description

<!-- Kas keičiama ir kodėl. Rašykite projekto dokumentacijos kalba. / What changes and why. Write in the project's documentation language. -->

<!--
AI agents: replace both comments in this section with a show-me style description. Fill in every other section as it stands.
Start with one sentence on what changes and why. Then add the smallest visual that makes the change clear, usually one or two:
- a `diff` of a call tree, component tree, file tree, data shape or pseudocode, when the surrounding shape already exists
- a Mermaid sequence diagram or flowchart, for data or control flow between parts
- a whole code block, when most of it is new
Keep only the calls, files, states and boundaries a reviewer needs to judge the change, and a sentence or two of prose beside each visual. Write in the language of the repository's documentation (CODE-VCS-R15) and keep the bilingual headings. Use the domain words from the repository's `GLOSSARY.md` when it has one. If the `pr` skill is installed, follow its Summary section for this.
-->

## Pakeitimo tipas / Change type

- [ ] `feat`: naujas funkcionalumas / new feature
- [ ] `fix`: klaidos taisymas / bug fix
- [ ] `refactor`: refaktoringas, elgesys nesikeičia / refactoring, no behaviour change
- [ ] `docs`: dokumentacijos pakeitimas / documentation change
- [ ] `ci`: CI/CD konfigūracijos pakeitimas / CI/CD configuration change
- [ ] `test`: testų pridėjimas ar keitimas / tests added or changed
- [ ] `chore`: kitas techninis pakeitimas / other technical change

## Susijusi užduotis / Related task

<!-- Nuoroda į užduočių valdymo sistemą, pvz., PROJ-123. Raktinis žodis „Closes“ lieka angliškas, kitaip GitHub užduoties neuždarys. / Link to the task tracker, e.g. PROJ-123. Keep the English "Closes" keyword so GitHub closes the issue. -->

Closes #

## Poveikio vertinimas / Impact assessment

- [ ] Nesuderinami pakeitimai / Breaking changes
- [ ] Reikia duomenų migracijos / Data migration needed
- [ ] Keičia API kontraktą / Changes the API contract
- [ ] Infrastruktūrinis poveikis (konfigūracija, aplinkos kintamieji, IaC) / Infrastructure impact (configuration, environment variables, IaC)
- [ ] Paveikia saugumą (autentifikacija, autorizacija, duomenų apsauga) / Affects security (authentication, authorisation, data protection)

## Kaip patikrinti / How to verify

<!-- Žingsniai, kuriais peržiūrėtojas patikrina pakeitimą. / Steps the reviewer follows to check the change. -->

1. ...
2. ...

## Kontrolinis sąrašas / Checklist

- [ ] Kodas atitinka projekto konvencijas / Code follows project conventions ([4.2](https://vilnius-vmsa.github.io/dev-standard/kodo-kurimo-gaires#42-kodo-struktūra-ir-konvencijos))
- [ ] Testai pridėti ar atnaujinti / Tests added or updated ([4.5](https://vilnius-vmsa.github.io/dev-standard/kodo-kurimo-gaires#45-testai))
- [ ] Dokumentacija atnaujinta, jei reikia / Documentation updated where needed ([10.5](https://vilnius-vmsa.github.io/dev-standard/dokumentacija#105-dokumentacijos-atnaujinimo-taisyklės))
- [ ] CI patikrinimai praeina / CI checks pass
- [ ] Jei naudotas DI, jo rezultatas peržiūrėtas ir patikrintas / AI output, if any, reviewed and checked ([4.8](https://vilnius-vmsa.github.io/dev-standard/kodo-kurimo-gaires#48-di-priemonių-naudojimas-ai-coding-assistants))

## Ekrano nuotraukos / Screenshots

<!-- Prieš ir po, jei taikoma. Nereikalingą skiltį ištrinkite. / Before and after, if relevant. Delete this section if not needed. -->
