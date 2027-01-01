# Forskningskontroll

[Se nettsiden](https://samuelgimse.github.io/forskningskontroll/). Den opprinnelige piloten finnes i data.json. Tillegget global.json viser aggregerte kontroller, kildefingeravtrykk og alle utslag. Hentet 1. januar 2027.

## Gjenta verdensanalysen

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
