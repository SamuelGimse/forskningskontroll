import {execFileSync} from 'node:child_process'
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import assert from 'node:assert/strict'
const n=x=>x.toLocaleString('nb-NO',{maximumFractionDigits:3})
const safe=x=>x.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
export function globalPanel(){
 execFileSync('python',['-B','stor/kontroll.py'])
 const d=JSON.parse(readFileSync('stor/analyse.json'))
 const a=readFileSync('stor/spor.jsonl','utf8').trim().split('\n').map(x=>JSON.parse(x))
 const avvik=[],counts={},summary={}
 let funnet=0,normal=0
 for(const [iso,y,k,type,x,b,z,t,flag] of a){
  const value=type==='sum'?Number(x)+Number(b):Number(x)/Number(b)*100
  const rest=value-Number(z)
  assert(Number.isFinite(rest))
  const bad=Math.abs(rest)>Number(t)+1e-9
  assert.equal(bad,flag)
  const c=counts[k]??=[0,0]
  c[0]++;c[1]+=Number(bad)
  if(bad)avvik.push({iso,y,k,x,b,z,rest:+rest.toFixed(8)})
  if(k==='Produksjon'){
   const s=summary[+y<2000?'tidlig':'sen']??=[0,0]
   s[0]++;s[1]+=Number(bad)
  }
  if(!bad){
   normal++
   const endret=Number(z)+(normal%2?1:-1)*Number(t)*3
   if(Math.abs(value-endret)>Number(t))funnet++
  }
 }
 for(const [k,v] of Object.entries(d.rules))assert.deepEqual(counts[k],v.slice(0,2))
 assert.equal(funnet,normal)
 assert.deepEqual([a.length,avvik.length,summary.sen[1]],[92149,203,0])
 const countries=Object.entries(d.areas).sort((a,b)=>a[1][0].localeCompare(b[1][0]))
 const rows=d.nor.slice().reverse().map(([y,s,o])=>'<tr><td>'+y+'</td><td>'+n(s)+'</td><td>'+n(o)+'</td><td>'+n(s-o)+'</td></tr>').join('')
 mkdirSync('pages',{recursive:true})
 writeFileSync('pages/global.json',JSON.stringify({...d,summary,avvik,normal,funnet}))
 return `<section id="global"><small>NY ANALYSE / 1920–2025 · 1. JANUAR 2027</small><h2>Henger krafttallene sammen?</h2>
 <div class="grid">${[['92 149','dobbeltsjekkede regnestykker'],['214','land og territorier'],['203','utslag til videre vurdering']].map(([x,y])=>'<div><h2>'+x+'</h2>'+y+'</div>').join('')}</div>
 <p>Vi testet 6 642 land–år i den aktive energikatalogen til <a href="https://ourworldindata.org/datasets/energy/owid-energy">Our World in Data</a> og 66 norske årsbalanser fra <a href="https://www.ssb.no/statbank/table/08307/">SSB 08307</a>. Dette er to datasett i tillegg til forskningspiloten. Dekningen varierer over tid.</p>
 <div class="plot"><h3>Alle utslagene er fra før 2000</h3>
 <p>Vi sammenlignet total produksjon med summen av fossil og lavkarbon kraft. I perioden før 2000 ga 203 av ${n(summary.tidlig[0])} kontroller utslag. Fra 2000 ga ingen av ${n(summary.sen[0])} utslag. Ulik historisk dekning og klassifisering kan forklare forskjellene. Dette er ikke 203 påviste feil.</p>
 <label for="region">Utforsk alle regnereglene for et land</label><br><select id="region" onchange="document.getElementById('regionresult').textContent=this.value">${countries.map(([iso,[name,num,err]])=>'<option '+(iso==='NOR'?'selected':'')+' value="'+n(num)+' kontroller · '+err+' utslag">'+safe(name)+' ('+iso+')</option>').join('')}</select> <output id="regionresult">'+PLACE+'</output></div>
 <h3>Hvor mye strøm produserte Norge i 2025?</h3><p>SSB oppgir 161,793 TWh. OWID oppgir 160,810 TWh. Forskjellen er 0,983 TWh, omtrent 0,61 % av SSB-tallet. Begge kan oppfylle sine egne balanselikninger. Dataversjoner og definisjoner må avklares før en verdi kan kalles feil.</p>
 <details><summary>Sammenlign ${d.nor.length} norske år · TWh</summary><div style="overflow:auto"><table style="width:100%;text-align:right"><thead><tr><th>År</th><th>SSB</th><th>OWID</th><th>SSB − OWID</th></tr></thead><tbody>${rows}</tbody></table></div></details>
 <details><summary>Metode, kilder og kontroll av kontrolløren</summary><div class="body">
 <p>Tre summer kontrollerer produksjon, lavkarbon og etterspørsel med nettoimport. Tolv andeler beregnes som 100 × kildeproduksjon / totalproduksjon når totalen er positiv. Vi bruker faste varselgrenser på 0,015 TWh og 0,01 prosentpoeng. Norsk bruttoforbruk pluss eksport kontrolleres mot produksjon pluss import innen 2 GWh. Manglende tall utelates. Land er avgrenset til trebokstavkoder.</p>
 <p>Python med desimaltall og JavaScript med flyttall kontrollerte de samme uttrekkene. De var enige om alle signalene. På ${n(normal)} kopier endret vi svaret med tre ganger grensen og fanget alle endringene. Dette tester store regneavvik, ikke evnen til å finne skjulte metodefeil. Felles kildefeil kan passere begge kontrollene.</p>
 <p>OWID bygger blant annet på Ember og Energy Institute. Sammenfallende kilder er mulig. <a href="https://catalog.ourworldindata.org/energy/owid_energy/owid_energy.codebook.csv">Variabelbeskrivelser</a> · <a href="global.json">Alle utslag og summer i JSON</a></p></div></details></section>`.replace("'+PLACE+'",n(d.areas.NOR[1])+' kontroller · '+d.areas.NOR[2]+' utslag')
}
