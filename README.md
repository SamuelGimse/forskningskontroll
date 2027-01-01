# Forskningskontroll

[Vurder en studie](https://samuelgimse.github.io/forskningskontroll/) med egne kilder og spørsmål tilpasset studiedesignet. Du kan også åpne `index.html` lokalt. Siden bruker ingen eksterne skript eller modellkall.

1. Skriv inn studietittel, kilde og utgave. Alle studier har sju felles spørsmål. Velg eventuelt fem tilleggsspørsmål for eksperimenter, observasjon, kvalitative studier, systematiske oversikter, modeller eller teoretisk arbeid.
2. Noter kildested, begrunnelse og hva som gjenstår å avklare. Fremdriften teller svar. Den gir ingen poengsum for kvalitet eller redelighet.
3. Lagre en JSON-fil før du lukker siden. Filen inneholder notatene i klartekst. Under «Vis rapport» kan du skrive ut eller sammenligne med en annen lesers fil for samme studieversjon og design.

[Verktøyene](https://samuelgimse.github.io/forskningskontroll/#verktoy) etterregner ujusterte p-verdier og finner felles ordrekker i to tekster du velger. Inndata til verktøyene blir i nettleseren og følger ikke med i filen. Les [metode og begrensninger](https://samuelgimse.github.io/forskningskontroll/#grunnlag) før du tolker resultatene.

## Eksempelarkiv

[Tidligere eksempler](https://samuelgimse.github.io/forskningskontroll/arkiv.html) er bevart for etterprøving. Det historiske utvalget representerer enkelte temaer.

<details>
<summary>Gjenta den historiske verdensanalysen</summary>

Den opprinnelige piloten finnes i data.json. Tillegget global.json viser aggregerte kontroller, kildefingeravtrykk og alle utslag. Hentet 1. januar 2027.

Fra roten av en lokal kopi med Python 3 og Node 24. Bruk de opprinnelige versjonene. Nyere data kan ha andre kontrollsummer. Manglende verdier telles separat i rules som tredje element etter antall kontroller og utslag. nor inneholder år, SSB og OWID i TWh.

```powershell
foreach ($f in 'owid_energy.csv','owid_energy.codebook.csv','readme.md') {
  curl.exe -fLsS "https://catalog.ourworldindata.org/energy/owid_energy/$f" -o "stor/$f"
}
curl.exe -fLsS 'https://data.ssb.no/api/pxwebapi/v2/tables/08307/data?lang=no&outputFormat=json-stat2&valueCodes%5BTid%5D=*&valueCodes%5BContentsCode%5D=*' -o stor/ssb.json
node --input-type=module -e "import {globalPanel} from './stor/panel.mjs';globalPanel()"
```

Resultatet skrives til pages/global.json. Python leser datakildene. JavaScript bruker samme uttrekk med separat aritmetikk. Dette kontrollerer regning og terskler, ikke riktigheten av kildedata. Ingen årsakstolkning av forskjellen før og etter 2000. Alle 203 utslag gjelder produksjonsidentiteten, av totalt 6102 forsøk på denne identiteten. Interne avvik er atskilt fra forskjeller mellom utgivere.

Kilder er [OWID Energy](https://ourworldindata.org/datasets/energy/owid-energy) med blant annet Ember, Energy Institute og historiske dataserier, og [SSB 08307](https://www.ssb.no/statbank/table/08307/). Se kodeboken for opphav per felt. De opprinnelige kildefilene er arkivert lokalt.

</details>
